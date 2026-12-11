
  const generateForm = document.getElementById('generate-form');
  const wordInput = document.getElementById('word-input');
  const generateButton = document.getElementById('generate-button');
  const jishoButton = document.getElementById('jisho-button');
  const manualButton = document.getElementById('manual-button');
  const jishoExampleButton = document.getElementById('generate-jisho-example-button');
  const generateStatus = document.getElementById('generate-status');
  const jishoSection = document.getElementById('jisho-section');
  const jishoStatus = document.getElementById('jisho-status');
  const jishoResults = document.getElementById('jisho-results');
  const suggestSection = document.getElementById('suggest-section');
  const suggestStatus = document.getElementById('suggest-status');
  const suggestResults = document.getElementById('suggest-results');
  const previewSection = document.getElementById('preview-section');
  const rawSection = document.getElementById('raw-section');
  const saveForm = document.getElementById('save-form');
  const saveButton = document.getElementById('save-button');
  const saveStatus = document.getElementById('save-status');
  const fields = {
    word: document.getElementById('entry-word'),
    reading: document.getElementById('entry-reading'),
    meaning: document.getElementById('entry-meaning'),
    example: document.getElementById('entry-example'),
    translation: document.getElementById('entry-translation')
  };
  function setStatus(element, message = '', type = '') {
    element.textContent = message;
    element.className = 'status' + (type ? ` ${type}` : '');
  }
  // Ask the server whether the word is already in My vocabulary.
  // Returns the existing entry, or null. If the check itself fails we don't
  // block: saving checks again on the server.
  async function findExistingWord(word) {
    try {
      const response = await fetch(`/api/vocabulary/exists?word=${encodeURIComponent(word)}`, { cache: 'no-store' });
      if (!response.ok) return null;
      const data = await response.json();
      return data.exists ? data.entry : null;
    } catch (_) {
      return null;
    }
  }
  function existingWordMessage(entry) {
    const details = [entry.reading, entry.meaning].filter(Boolean).join('：');
    return `「${entry.word}」はすでに登録されています${details ? `（${details}）` : ''}。`;
  }
  // Stop before any AI or Jisho work if the word is already saved.
  async function stopIfAlreadySaved(word, statusElement) {
    setStatus(statusElement, '登録済みかどうか確認しています…');
    const existing = await findExistingWord(word);
    if (existing) {
      setStatus(statusElement, existingWordMessage(existing), 'error');
      return true;
    }
    setStatus(statusElement);
    return false;
  }
  async function readResponse(response) {
    const data = await response.json().catch(() => ({}));
    if (!response.ok) throw new Error(data.error || `Request failed (${response.status}).`);
    return data;
  }
  const aiProgress = document.getElementById('ai-progress');
  const aiProgressTitle = document.getElementById('ai-progress-title');
  const aiProgressSteps = document.getElementById('ai-progress-steps');
  const aiProgressDots = document.getElementById('ai-progress-dots');
  const stageOrder = ['request', 'accepted', 'inference', 'response_received', 'completed'];
  let lastAiJobElapsed = 0;
  const stageLabels = {
    request: 'ブラウザーからリクエストを送信',
    accepted: 'サーバーでリクエストを受付',
    inference: 'AI推論を実行中',
    response_received: 'AI応答を受信',
    completed: '結果を画面に反映'
  };
  function renderAiProgress(title, currentStage, elapsed, failed = false, failedAtStage = null) {
    aiProgress.classList.remove('hidden');
    aiProgressTitle.textContent = failed ? `${title} — 失敗` : `${title}の進捗`;
    aiProgressSteps.replaceChildren();
    const displayStage = failed ? (failedAtStage || 'request') : currentStage;
    const currentIndex = stageOrder.indexOf(displayStage);
    stageOrder.forEach((stage, index) => {
      const item = document.createElement('li');
      const icon = document.createElement('span');
      icon.className = 'stage-icon';
      const label = document.createElement('span');
      const isDone = failed ? index < currentIndex : currentIndex > index;
      const isFailed = failed && stage === displayStage;
      const isActive = !failed && currentIndex === index;
      icon.textContent = isDone ? '✓' : isFailed ? '✕' : isActive ? '●' : '○';
      label.textContent = stageLabels[stage];
      item.className = isDone ? 'stage-done' : isActive || isFailed ? 'stage-active' : 'stage-pending';
      item.append(icon, label);
      aiProgressSteps.appendChild(item);
    });
    // Deck-colour dots replace the elapsed-time counter while the AI works.
    aiProgressDots.classList.toggle('hidden', failed || currentStage === 'completed');
  }
  async function runTrackedAiJob(endpoint, payload, title) {
    aiProgress.classList.remove('hidden');
    const clientStartedAt = Date.now();
    let lastStage = 'request';
    renderAiProgress(title, lastStage, 0);
    try {
      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const started = await readResponse(response);
      if (!started.job_id || !started.status_url) {
        throw new Error('サーバーから進捗ジョブ情報が返されませんでした。');
      }
      lastStage = 'accepted';
      renderAiProgress(title, lastStage, (Date.now() - clientStartedAt) / 1000);
      while (true) {
        await new Promise(resolve => setTimeout(resolve, 700));
        const statusResponse = await fetch(started.status_url, { cache: 'no-store' });
        const status = await readResponse(statusResponse);
        const elapsed = status.elapsed_seconds ?? ((Date.now() - clientStartedAt) / 1000);
        if (status.status === 'failed') {
          renderAiProgress(title, 'failed', elapsed, true, status.failed_at_stage || 'inference');
          const error = new Error(status.error || 'AI処理に失敗しました。');
          error.suggestAvailable = Boolean(status.suggest_available);
          throw error;
        }
        lastStage = status.stage || 'accepted';
        if (status.status === 'completed') {
          lastAiJobElapsed = elapsed;
          return status.result || {};
        }
        renderAiProgress(title, lastStage, elapsed);
      }
    } catch (error) {
      if (!aiProgressTitle.textContent.endsWith('失敗')) {
        renderAiProgress(title, lastStage, (Date.now() - clientStartedAt) / 1000, true, lastStage);
      }
      throw error;
    }
  }
  function renderSuggestionResults(inputWord, alternatives) {
    suggestSection.classList.remove('hidden');
    suggestResults.replaceChildren();
    const safeAlternatives = Array.isArray(alternatives)
      ? alternatives.filter(item => item && typeof item.word === 'string' && item.word.trim()).slice(0, 3)
      : [];
    if (safeAlternatives.length === 0) {
      setStatus(suggestStatus, `「${inputWord}」に近い候補を確信をもって見つけられませんでした。入力を確認するか、Jishoで検索してください。`);
      suggestSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      return;
    }
    setStatus(suggestStatus, `「${inputWord}」の候補を${safeAlternatives.length}件表示しています。正しいと思うものを選んでください。`);
    safeAlternatives.forEach((item, index) => {
      const card = document.createElement('article');
      card.className = 'suggestion-card';
      const heading = document.createElement('div');
      heading.className = 'suggestion-title';
      heading.textContent = `${index + 1}. ${item.word}${item.reading ? `（${item.reading}）` : ''}`;
      const meaning = document.createElement('p');
      meaning.className = 'meaning-text';
      meaning.textContent = item.meaning || '意味の候補はありません。';
      const choose = document.createElement('button');
      choose.type = 'button';
      choose.className = 'primary';
      choose.textContent = 'この候補で下書きを作成';
      choose.addEventListener('click', () => {
        wordInput.value = item.word;
        generateForm.requestSubmit();
      });
      card.append(heading, meaning, choose);
      suggestResults.appendChild(card);
    });
    suggestSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }
  async function preferJishoReading(entry) {
    try {
      setStatus(generateStatus, 'Jishoで正確な読み方を確認しています…');
      const response = await fetch('/api/vocabulary/jisho', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ word: entry.word })
      });
      const data = await readResponse(response);
      const exact = Array.isArray(data.results)
        ? data.results.find(result => result.exact_match && result.exact_reading)
        : null;
      if (exact) {
        entry.reading = exact.exact_reading;
        return '読み方はJishoの情報を使用しました。';
      }
      return 'Jishoに完全一致する読み方がなかったため、AIの読み方を残しました。';
    } catch (error) {
      console.warn('Jisho reading lookup failed during draft generation:', error);
      return 'Jishoから読み方を取得できなかったため、AIの読み方を残しました。';
    }
  }
  async function requestAlternativeSuggestions(inputWord, reason) {
    suggestSection.classList.remove('hidden');
    suggestResults.replaceChildren();
    setStatus(suggestStatus, `${reason} AIに代替候補を確認しています…`);
    try {
      const data = await runTrackedAiJob(
        '/api/vocabulary/suggest/start',
        { word: inputWord },
        '代替候補の提案'
      );
      renderAiProgress('代替候補の提案', 'completed', lastAiJobElapsed);
      renderSuggestionResults(inputWord, data.alternatives || []);
    } catch (error) {
      setStatus(
        suggestStatus,
        `代替候補も取得できませんでした（${error.message || 'AI処理に失敗しました'}）。入力を確認するか、Jishoで検索してください。`,
        'error'
      );
    }
  }
  generateForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const word = wordInput.value.trim();
    if (!word) return;
    generateButton.disabled = true;
    if (await stopIfAlreadySaved(word, generateStatus)) {
      generateButton.disabled = false;
      previewSection.classList.add('hidden');
      return;
    }
    suggestSection.classList.add('hidden');
    suggestResults.replaceChildren();
    setStatus(generateStatus, '単語データを生成しています…');
    setStatus(saveStatus);
    previewSection.classList.add('hidden');
    rawSection.classList.add('hidden');
    try {
      const data = await runTrackedAiJob('/api/vocabulary/generate/start', { word }, '単語データの生成');
      document.getElementById('raw-output').value = data.raw_output || '';
      const entry = data.entry || null;
      const hasUsableEntry = entry && entry.word && entry.reading && entry.meaning;
      if (data.matched === false || !hasUsableEntry) {
        setStatus(generateStatus, `「${word}」に一致する単語を特定できませんでした。候補を確認してください。`);
        if (data.raw_output) rawSection.classList.remove('hidden');
        const alternatives = Array.isArray(data.alternatives) ? data.alternatives : [];
        if (alternatives.length) {
          renderSuggestionResults(word, alternatives);
        } else {
          await requestAlternativeSuggestions(word, '単語を特定できませんでした。');
        }
        return;
      }
      const readingNotice = await preferJishoReading(entry);
      for (const key of Object.keys(fields)) fields[key].value = entry[key] || '';
      rawSection.classList.toggle('hidden', !data.raw_output);
      previewSection.classList.remove('hidden');
      renderAiProgress('単語データの生成', 'completed', lastAiJobElapsed);
      setStatus(generateStatus, `下書きを作成しました。${readingNotice} 保存前に内容を確認してください。`, 'success');
      setStatus(saveStatus);
      previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    } catch (error) {
      setStatus(generateStatus, error.message || '下書きを作成できませんでした。', 'error');
      if (!aiProgress.classList.contains('hidden')) {
        aiProgressTitle.textContent = '単語データの生成 — 失敗';
      }
      // If the model returned an unusable response, try a separate candidate search.
      if (error.suggestAvailable) {
        await requestAlternativeSuggestions(word, 'AIが下書きを作成できませんでした。');
      }
    } finally {
      generateButton.disabled = false;
    }
  });
  async function tryGenerateJishoExample(result) {
    const word = fields.word.value.trim() || wordInput.value.trim();
    const reading = fields.reading.value.trim() || result.reading || '';
    const meaning = fields.meaning.value.trim() || result.meaning || '';
    setStatus(saveStatus, 'Jishoの情報を反映しました。AIに例文を依頼しています…');
    try {
      const data = await runTrackedAiJob('/api/vocabulary/enrich-example/start', { word, reading, meaning }, '例文・英訳の生成');
      fields.example.value = data.example || '';
      fields.translation.value = data.translation || '';
      renderAiProgress('例文・英訳の生成', 'completed', lastAiJobElapsed);
      setStatus(saveStatus, 'Jishoの情報とAI生成の例文を反映しました。保存前に内容を確認してください。', 'success');
    } catch (error) {
      // Keep the selected Jisho values; AI example generation is best-effort.
      setStatus(saveStatus, `Jishoの値は反映済みですが、AI例文を作成できませんでした（${error.message || 'リクエストに失敗しました'}）。例文と英訳を確認してください。`, 'error');
    }
  }
  jishoButton.addEventListener('click', async () => {
    const word = wordInput.value.trim();
    if (!word) {
      setStatus(jishoStatus, '先に日本語の単語を入力してください。', 'error');
      jishoSection.classList.remove('hidden');
      return;
    }
    jishoButton.disabled = true;
    if (await stopIfAlreadySaved(word, generateStatus)) {
      jishoButton.disabled = false;
      return;
    }
    jishoSection.classList.remove('hidden');
    jishoResults.replaceChildren();
    setStatus(jishoStatus, 'Jishoを検索しています…');
    try {
      const response = await fetch('/api/vocabulary/jisho', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ word })
      });
      const data = await readResponse(response);
      if (!data.results || data.results.length === 0) {
        setStatus(jishoStatus, `「${word}」の辞書候補が見つかりませんでした。手動入力でカードを作成できます。`);
        return;
      }
      setStatus(jishoStatus, `${data.results.length}件の候補が見つかりました。最も適切なものを選んでください。`);
      data.results.forEach((result, index) => {
        const card = document.createElement('article');
        card.className = 'jisho-result';
        const heading = document.createElement('div');
        heading.className = 'result-heading';
        const title = document.createElement('div');
        title.className = 'japanese';
        title.textContent = `${index + 1}. ${result.word || word}　${result.reading ? `【${result.reading}】` : ''}`;
        heading.appendChild(title);
        if (result.is_common) {
          const common = document.createElement('span');
          common.className = 'tag';
          common.textContent = 'よく使われる単語';
          heading.appendChild(common);
        }
        card.appendChild(heading);
        if (result.parts_of_speech && result.parts_of_speech.length) {
          const tags = document.createElement('div');
          result.parts_of_speech.forEach((part) => {
            const tag = document.createElement('span');
            tag.className = 'tag';
            tag.textContent = part;
            tags.appendChild(tag);
          });
          card.appendChild(tags);
        }
        const meaning = document.createElement('p');
        meaning.className = 'meaning-text';
        meaning.textContent = result.meaning || '英語の意味は登録されていません。';
        card.appendChild(meaning);
        const actions = document.createElement('div');
        actions.className = 'actions';
        const useReading = document.createElement('button');
        useReading.type = 'button';
        useReading.textContent = '読み方を使う';
        useReading.disabled = !result.reading;
        useReading.addEventListener('click', () => {
          fields.word.value = result.exact_word || result.word || word;
          fields.reading.value = result.exact_reading || result.reading || fields.reading.value;
          previewSection.classList.remove('hidden');
          setStatus(saveStatus, 'Jishoの読み方を反映しました。AIは呼び出していません。');
          previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
        const useMeaning = document.createElement('button');
        useMeaning.type = 'button';
        useMeaning.textContent = '意味を使う';
        useMeaning.disabled = !result.meaning;
        useMeaning.addEventListener('click', () => {
          fields.word.value = result.exact_word || result.word || word;
          fields.meaning.value = result.meaning || fields.meaning.value;
          previewSection.classList.remove('hidden');
          setStatus(saveStatus, 'Jishoの意味を反映しました。AIは呼び出していません。');
          previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
        const useBoth = document.createElement('button');
        useBoth.type = 'button';
        useBoth.className = 'primary';
        useBoth.textContent = '両方を使う';
        useBoth.disabled = !result.reading && !result.meaning;
        useBoth.addEventListener('click', () => {
          fields.word.value = result.exact_word || result.word || word;
          if (result.exact_reading || result.reading) fields.reading.value = result.exact_reading || result.reading;
          if (result.meaning) fields.meaning.value = result.meaning;
          previewSection.classList.remove('hidden');
          setStatus(saveStatus, 'Jishoの読み方と意味を反映しました。AIは呼び出していません。');
          previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        });
        const link = document.createElement('a');
        link.href = result.url || `https\://jisho.org/search/${encodeURIComponent(word)}`;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.textContent = 'Jishoで開く ↗';
        link.style.alignSelf = 'center';
        actions.append(useReading, useMeaning, useBoth, link);
        card.appendChild(actions);
        jishoResults.appendChild(card);
      });
    } catch (error) {
      setStatus(jishoStatus, error.message || 'Jishoの検索に失敗しました。', 'error');
    } finally {
      jishoButton.disabled = false;
    }
  });
  manualButton.addEventListener('click', async () => {
    for (const element of Object.values(fields)) element.value = '';
    fields.word.value = wordInput.value.trim();
    if (!fields.word.value) {
      setStatus(generateStatus, '先に日本語の単語を入力してください。', 'error');
      wordInput.focus();
      return;
    }
    if (await stopIfAlreadySaved(fields.word.value, generateStatus)) {
      previewSection.classList.add('hidden');
      return;
    }
    previewSection.classList.remove('hidden');
    rawSection.classList.add('hidden');
    setStatus(saveStatus, '手動入力モードです。読み方と意味を入力して保存してください。AIもJishoも呼び出していません。');
    previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
  jishoExampleButton.addEventListener('click', async () => {
    const word = fields.word.value.trim();
    if (!word) {
      setStatus(saveStatus, '先に単語を入力してください。', 'error');
      return;
    }
    jishoExampleButton.disabled = true;
    try {
      await tryGenerateJishoExample({
        reading: fields.reading.value.trim(),
        meaning: fields.meaning.value.trim()
      });
    } finally {
      jishoExampleButton.disabled = false;
    }
  });
  saveForm.addEventListener('submit', async (event) => {
    event.preventDefault();
    const entry = Object.fromEntries(
      Object.entries(fields).map(([key, element]) => [key, element.value.trim()])
    );
    saveButton.disabled = true;
    setStatus(saveStatus, '単語を保存しています…');
    try {
      const response = await fetch('/api/vocabulary/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(entry)
      });
      const data = await readResponse(response);
      const destination = data.destination === 'github' ? 'GitHub' : 'ローカルデータベース';
      const hasExample = Boolean(entry.example && entry.translation);
      setStatus(saveStatus, `${destination}に保存しました。${hasExample ? '' : ' 例文または英訳が入力されていません。'}`, 'success');
      if (new URLSearchParams(location.search).get('source') === 'reading') advanceReadingQueue(entry.word);
    } catch (error) {
      setStatus(saveStatus, error.message || '単語を保存できませんでした。', 'error');
    } finally {
      saveButton.disabled = false;
    }
  });
  document.getElementById('discard-button').addEventListener('click', () => {
    if (!confirm('この下書きを破棄しますか？')) return;
    for (const element of Object.values(fields)) element.value = '';
    document.getElementById('raw-output').value = '';
    previewSection.classList.add('hidden');
    rawSection.classList.add('hidden');
    suggestSection.classList.add('hidden');
    suggestResults.replaceChildren();
    setStatus(suggestStatus);
    setStatus(saveStatus);
    setStatus(generateStatus);
  });
  function applyJishoPrefill() {
    const params = new URLSearchParams(window.location.search);
    if (params.get('source') !== 'jisho') return;
    let entry;
    try {
      const stored = sessionStorage.getItem('tango-jisho-prefill-v1');
      if (!stored) return;
      entry = JSON.parse(stored);
      sessionStorage.removeItem('tango-jisho-prefill-v1');
    } catch (error) {
      setStatus(generateStatus, '検索ページからの単語データを読み込めませんでした。', 'error');
      return;
    }
    if (!entry || typeof entry !== 'object' || !entry.word) return;
    for (const key of Object.keys(fields)) {
      fields[key].value = typeof entry[key] === 'string' ? entry[key] : '';
    }
    wordInput.value = entry.word;
    previewSection.classList.remove('hidden');
    rawSection.classList.add('hidden');
    suggestSection.classList.add('hidden');
    jishoSection.classList.add('hidden');
    setStatus(generateStatus, '検索ページから単語情報を読み込みました。保存前に内容を確認してください。', 'success');
    setStatus(saveStatus, '必要に応じて内容を編集してから保存してください。');
    previewSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    findExistingWord(entry.word).then(existing => {
      if (existing) setStatus(generateStatus, existingWordMessage(existing), 'error');
    });
  }
  // Reading practice sends a queue of words; move past this one and offer the next.
  function advanceReadingQueue(word) {
    let queue;
    try { queue = JSON.parse(sessionStorage.getItem('tango-reading-queue-v1') || '[]'); } catch (_) { queue = []; }
    if (queue.length && queue[0].word === word) queue.shift();
    sessionStorage.setItem('tango-reading-queue-v1', JSON.stringify(queue));
    let next = document.getElementById('reading-next-button');
    if (!next) { next = document.createElement('button'); next.type = 'button'; next.id = 'reading-next-button'; next.className = 'primary'; saveForm.querySelector('.actions').append(next); }
    next.textContent = queue.length ? `次の単語を確認（残り${queue.length}語）` : '読解練習に戻る';
    next.onclick = () => { location.href = queue.length ? '/add-vocabulary?source=reading' : '/reading'; };
  }
  function applyReadingPrefill() {
    if (new URLSearchParams(location.search).get('source') !== 'reading') return;
    let queue;
    try { queue = JSON.parse(sessionStorage.getItem('tango-reading-queue-v1') || '[]'); } catch (_) { queue = []; }
    if (!queue.length) { location.href = '/reading'; return; }
    const item = queue[0];
    wordInput.value = item.word || '';
    for (const key of Object.keys(fields)) fields[key].value = typeof item[key] === 'string' ? item[key] : '';
    previewSection.classList.remove('hidden');
    setStatus(generateStatus, '読解練習で選んだ単語です。Jishoで読み方と意味を確認し、保存前に編集してください。', 'success');
    setStatus(saveStatus, '必要に応じてAIで下書きを作成するか、Jishoで検索してください。');
    findExistingWord(item.word || '').then(existing => {
      if (!existing) return;
      setStatus(generateStatus, `${existingWordMessage(existing)}保存せずに次の単語へ進めます。`, 'error');
      advanceReadingQueue(item.word);
    });
  }
  applyJishoPrefill();
  applyReadingPrefill();

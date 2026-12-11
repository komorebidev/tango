import sys; sys.path.insert(0,'/home/claude/i18nwork')
from kit import *
e=Ed('/home/claude/tango/tangoapp/templates/index.html')
r=e.r
r('''id="example-hint-button">
                            AIで例文ヒントを生成''','''id="example-hint-button">
                            '''+H('ai.hintButton','AIで例文ヒントを生成','AI example hint'))
r('<h2>例文ヒント</h2>','<h2>'+H('ai.hintTitle','例文ヒント','Example hint')+'</h2>')
r('''id="example-hint-translation-button">
                                英訳を見る''','''id="example-hint-translation-button">
                                '''+H('ai.showTranslation','英訳を見る','Show English'))
r('''id="tutor-help-button">
                            AIに解説してもらう''','''id="tutor-help-button">
                            '''+H('ai.explainButton','AIに解説してもらう','AI explanation'))
r('<h2>単語の解説</h2>','<h2>'+H('ai.explainTitle','単語の解説','About this word')+'</h2>')
r('''id="tutor-retry-button">
                            再試行''','''id="tutor-retry-button">
                            '''+H('common.retry','再試行','Try again'))
r('</svg>AIヒントはオンライン時のみ</p>','</svg>'+H('ai.offline','AIヒントはオンライン時のみ','AI hints need a connection')+'</p>')
r('id="kana-label">読みをひらがなで</label>','id="kana-label">'+H('field.label','読みをひらがなで','Type the reading in hiragana')+'</label>')
r('placeholder="タップして入力"','placeholder="'+H('field.placeholder','タップして入力','Tap to type')+'"')
r('aria-label="答え合わせ"','aria-label="'+H('field.check','答え合わせ','Check')+'"')
r('<p class="kana-label">正しい漢字をえらぶ</p>','<p class="kana-label">'+H('choice.kanji','正しい漢字をえらぶ','Pick the right kanji')+'</p>')
r('aria-label="正しい漢字をえらぶ"','aria-label="'+H('choice.kanji','正しい漢字をえらぶ','Pick the right kanji')+'"')
r('<use href="#i-chevron-left"/></svg><span>もう一回</span>','<use href="#i-chevron-left"/></svg><span>'+H('answer.again','もう一回','Again')+'</span>')
r('<span>覚えた</span><svg class="tg-icon" aria-hidden="true"><use href="#i-chevron-right"/>','<span>'+H('answer.remembered','覚えた','Got it')+'</span><svg class="tg-icon" aria-hidden="true"><use href="#i-chevron-right"/>')
r('<p class="mode-reveal-kicker">おまかせ</p>','<p class="mode-reveal-kicker">'+H('random.kicker','おまかせ','Surprise')+'</p>')
r('<p class="mode-reveal-skip">タップでスキップ</p>','<p class="mode-reveal-skip">'+H('random.skip','タップでスキップ','Tap to skip')+'</p>')
r('<span class="missed-dialog-label">さっきの単語</span>','<span class="missed-dialog-label">'+H('missed.label','さっきの単語','Just missed')+'</span>')
r('''                    タップでとめる''','''                    '''+H('missed.tapToStop','タップでとめる','Tap to stop'))
r('aria-hidden="true">上か下にスワイプで続ける</p>','aria-hidden="true">'+H('missed.swipeHint','上か下にスワイプで続ける','Swipe up or down to continue')+'</p>')
r('id="missed-dialog-close">閉じて続ける</button>','id="missed-dialog-close">'+H('missed.close','閉じて続ける','Close and continue')+'</button>')
r('<span id="summary-streak-count">0</span>日連続</p>','<span id="summary-streak-count">0</span>'+H('home.streakDays','日連続',' day streak')+'</p>')
r('<h2 id="summary-title">おつかれさま！</h2>','<h2 id="summary-title">'+H('summary.title','おつかれさま！','Well done!')+'</h2>')
r('<span>1回目で正解</span>','<span>'+H('summary.firstTry','1回目で正解','right first time')+'</span>')
r('<div class="stat-label">単語</div>','<div class="stat-label">'+H('summary.words','単語','Words')+'</div>')
r('<div class="stat-label">かかった時間</div>','<div class="stat-label">'+H('summary.time','かかった時間','Time')+'</div>')
r('<div class="stat-label">まちがえた</div>','<div class="stat-label">'+H('summary.missed','まちがえた','Missed')+'</div>')
r('<h3 class="summary-subheading">まちがえた単語 <span>（タップで答え）</span></h3>','<h3 class="summary-subheading">'+H('summary.missedWords','まちがえた単語','Missed words')+' <span>'+H('summary.tapForAnswer','（タップで答え）','(tap for the answer)')+'</span></h3>')
r('id="review-button">まちがえた単語を復習</button>','id="review-button">'+H('summary.review','まちがえた単語を復習','Review missed words')+'</button>')
r('id="repeat-level-button">もう一度</button>','id="repeat-level-button">'+H('summary.again','もう一度','Again')+'</button>')
r('id="restart-button">デッキ一覧</button>','id="restart-button">'+H('nav.allDecks','デッキ一覧','All decks')+'</button>')
e.save()

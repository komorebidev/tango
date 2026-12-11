import json, os
STORE='/home/claude/i18nwork/strings.json'
S=json.load(open(STORE)) if os.path.exists(STORE) else {}
class Ed:
    def __init__(self, path):
        self.path=path; self.s=open(path,encoding='utf-8').read(); self.miss=[]
    def r(self, old, new, key=None, ja=None, en=None, count=1, allow_many=False):
        if key: add(key, ja, en)
        n=self.s.count(old)
        if n==0: self.miss.append(old[:80]); return
        if n>1 and not allow_many and count==1: self.miss.append('MULTI:'+old[:70])
        self.s=self.s.replace(old,new,count if count else -1)
    def save(self):
        open(self.path,'w',encoding='utf-8').write(self.s)
        json.dump(S,open(STORE,'w'),ensure_ascii=False,indent=1)
        print(self.path.split('/')[-1], 'missed:', self.miss if self.miss else 'none', '| keys', len(S))
def add(key, ja, en):
    if key in S and S[key]!=[ja,en]: print('KEY CONFLICT', key, S[key], [ja,en])
    S[key]=[ja,en]
def H(key, ja, en):   # html text
    add(key,ja,en); return '{{ t("%s") }}' % key
def J(key, ja, en, args=None):  # js call
    add(key,ja,en)
    return 't("%s"%s)' % (key, (', {'+args+'}') if args else '')

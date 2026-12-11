import sys, glob; sys.path.insert(0,'/home/claude/i18nwork')
from kit import *
for f in glob.glob('/home/claude/tango/tangoapp/templates/*.html'):
    e=Ed(f); s=e.s
    for ja,key,en in [('記録','tab.stats','Stats'),('読解','tab.reading','Reading'),('ホーム','tab.home','Home'),('検索','tab.search','Search'),('追加','tab.add','Add')]:
        add(key,ja,en)
        e.s=e.s.replace('</svg>'+ja+'</a>','</svg>{{ t("%s") }}</a>'%key)
    add('nav.main','メインメニュー','Main menu')
    e.s=e.s.replace('aria-label="メインメニュー"','aria-label="{{ t("nav.main") }}"')
    e.s=e.s.replace('<html lang="ja">','<html lang="{{ lang }}">')
    e.save()

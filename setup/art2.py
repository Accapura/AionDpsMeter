# Графика установщика «тёмная лаванда». Страницы и кнопки рисуются в Chromium (HTML+CSS) один раз при сборке,
# в установщик попадают готовые картинки (jpg/png). В окне остаются живыми только путь, проценты и подписи статусов.
import os, sys, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eula import RU as EULA_RU, EN as EULA_EN
VER = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'art')
os.makedirs(OUT, exist_ok=True)
W, H = 780, 720
SC = 2
ASSETS = Path(HERE).parent / 'app' / 'assets'
FONTDIR = (ASSETS / 'fonts').as_uri()
ICON = (ASSETS / 'icon.png').as_uri()
SHARK = (Path(HERE) / 'shark.png').as_uri()
TEX = (Path(HERE) / 'bgtex.jpg').as_uri()
CONCEPT = (Path(HERE) / 'concept-b.png').as_uri()

CSS = '''
@font-face{font-family:M;src:url(%s/manrope-cyrillic-wght-normal.woff2);unicode-range:U+0400-04FF}
@font-face{font-family:M;src:url(%s/manrope-latin-wght-normal.woff2);unicode-range:U+0000-00FF,U+2000-206F,U+20AC,U+2190-21FF,U+2212,U+00B7}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:%dpx;height:%dpx;overflow:hidden}
body{font-family:M,sans-serif;color:#fff;position:relative;background:transparent}
.bg{position:absolute;inset:0;background:linear-gradient(145deg,#321d45d9,#180f2bf2 55%%,#0e0a1bef),linear-gradient(#23112fc8,#05030fea),url(%s) center/cover}
.ring{position:absolute;inset:0;border-radius:0;border:1px solid #e3b96866;box-shadow:inset 0 1px 0 #fff0cd40}
.abs{position:absolute}
.logo{position:absolute;left:348px;top:22px;width:84px;height:84px;border-radius:22px;outline:2px solid #e6dcff55;outline-offset:5px;box-shadow:0 0 30px #b9a4ff66}
.ttl{position:absolute;left:0;right:0;top:112px;text-align:center;font-size:32px;font-weight:800;line-height:42px;letter-spacing:.2px;background:linear-gradient(180deg,#fff5db 30%%,#e6bb72);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 2px 14px #b9a4ff77)}
.sub{position:absolute;left:0;right:0;top:158px;text-align:center;font-size:13px;color:#d9ccff;opacity:.85;font-weight:600}
.sec{position:absolute;left:40px;width:700px;display:flex;align-items:center;gap:10px;font-size:11px;font-weight:800;letter-spacing:2.5px;color:#e6dcff;height:18px}
.sec b{width:7px;height:7px;border-radius:50%%;background:#fff;box-shadow:0 0 10px #fff}.sec i{flex:1;height:1px;background:linear-gradient(90deg,#e6dcffaa,transparent)}
.card{position:absolute;border-radius:20px;background:linear-gradient(180deg,#ffffff24,#ffffff0a);border:1px solid #ffffff55;box-shadow:inset 0 1px 0 #ffffffaa,0 12px 28px #1a0f4a66}
.flat{background:#1f1650;border:1px solid #ffffff3a;box-shadow:inset 0 1px 0 #ffffff55,0 12px 28px #1a0f4a66}
.ic{width:26px;height:26px;border-radius:50%%;display:grid;place-items:center;flex:none;font-weight:800;font-size:14px}
.ok{background:linear-gradient(180deg,#fff,#cdbcff);color:#4a3590;box-shadow:0 0 14px #e6dcff99}
.no{background:linear-gradient(180deg,#ffe9b8,#ffc27a);color:#5a3a00;box-shadow:0 0 14px #ffc27a66}
.nm{font-size:14px;font-weight:800}
.s12{font-size:12px;opacity:.7;line-height:1.4;font-weight:500}
.chip{position:absolute;height:34px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:12.5px;font-weight:800}
.chipg{background:linear-gradient(180deg,#ffe4a0,#d5a348);color:#24152f}.chipm{background:#283e35;color:#abefc4}
.pill{position:absolute;left:640px;top:44px;width:100px;height:34px;border-radius:17px;background:#0c0828aa;border:1px solid #ffffff44}
.btn{display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;border-radius:14px;color:#fff}
.foot{position:absolute;left:40px;right:40px;top:664px;height:44px;display:flex;align-items:center;font-size:11.5px;font-weight:700;color:#e6dcff;opacity:.85}
.foot>span{flex:1}.foot>.m{display:flex;align-items:center;justify-content:center;gap:8px;flex:none;white-space:nowrap;opacity:1}
''' % (FONTDIR, FONTDIR, W, H, TEX)

CHECK = '<svg width="14" height="14" viewBox="0 0 16 16"><path d="M3 8.5l3.2 3.2L13 4.6" stroke="currentColor" fill="none" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
FOLDER = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>'

T = {
 'ru': dict(sub='Счётчик урона для AION 2  ·  v' + VER, comps='КОМПОНЕНТЫ', prog='Программа', progsub='Установится в профиль пользователя, ~240 МБ',
   ready='Готово к установке', have='Установлен', get='Скачать', net='.NET 10 Runtime', netsub='Среда для модуля чтения боя',
   pcap='Npcap', pcapsub='Драйвер захвата трафика. Без него бой не читается', where='Куда установить', need='Нужно около 240 МБ',
   hint='Папка в вашем профиле: права администратора не нужны. Можно выбрать любую другую.', browse='Обзор…',
   desk='Ярлык на рабочем столе', desksub='Значок для быстрого запуска', auto='Запускать с Windows', autosub='Сразу при входе в систему',
   install='Установить', author='Автор Accapura', oss='Open source', agree='Я согласен', cancel='Отмена', back='Назад',
   eula='Лицензионное соглашение', launch='Запустить', close='Закрыть',
   inst='Установка…', upd='Обновление до ' + VER + '…', work='ИДЁТ УСТАНОВКА', workupd='ИДЁТ ОБНОВЛЕНИЕ', copying='Копирую файлы программы',
   instsub='Это займёт меньше минуты', updsub='Настройки и история боёв сохраняются',
   f1='Урон и лечение в бою', f2='Расписание и напоминания', f3='Статус в Discord',
   done='Установка завершена', doneupd='Обновление завершено', doneok='ПРОГРАММА УСТАНОВЛЕНА', doneokupd='ПРОГРАММА ОБНОВЛЕНА',
   donesub='Файлы скопированы, ярлыки созданы', doneupdsub='Обновлено до версии ' + VER, ok='Готово',
   found='Найден на этом компьютере', nofound='Не найден на этом компьютере', miss='Не установлен',
   note='<b>Без этих компонентов программа не запустится и бой не будет читаться.</b> Нажмите кнопку ниже, и установщик скачает и поставит их сам.',
   allok='Всё готово: можно играть. Запускайте программу до игры или во время неё, оверлей появится поверх AION 2.',
   compgo='Скачать и установить компоненты', skip='Закрыть без установки компонентов',
   compsub='Скачиваю и устанавливаю компоненты', compsec='УСТАНАВЛИВАЮ КОМПОНЕНТЫ',
   compnote='Windows может запросить права администратора: разрешите. В окне Npcap нажмите «I Agree», «Install» и «Finish», остальное оставьте по умолчанию. Автоматически поставить Npcap без вас нельзя: так требует его лицензия.',
   fail='Не удалось установить', failtext='Закройте Aion DPS Meter, проверьте папку и свободное место на диске и запустите установку ещё раз.',
   un='Удаление', untext='Программа будет удалена из папки:', undata='Удалить также настройки и историю боёв', undatasub='Они хранятся отдельно от программы',
   unnote='Ярлыки и запись в «Установка и удаление программ» тоже будут удалены.', uninst='Удалить',
   unwork='Удаление…', unworksec='ИДЁТ УДАЛЕНИЕ', unworksub='Это займёт пару секунд', undone='Удаление завершено',
   undonetitle='Aion DPS Meter удалён', undonetext='Спасибо, что пользовались программой!'),
 'en': dict(sub='Damage meter for AION 2  ·  v' + VER, comps='COMPONENTS', prog='Application', progsub='Installs into your user profile, ~240 MB',
   ready='Ready to install', have='Installed', get='Download', net='.NET 10 Runtime', netsub='Runtime for the fight reading module',
   pcap='Npcap', pcapsub='Traffic capture driver. Fights are not read without it', where='Where to install', need='About 240 MB needed',
   hint='A folder in your profile: no administrator rights needed. You can pick any other.', browse='Browse…',
   desk='Desktop shortcut', desksub='An icon for quick launch', auto='Start with Windows', autosub='Right after you sign in',
   install='Install', author='By Accapura', oss='Open source', agree='I agree', cancel='Cancel', back='Back',
   eula='License agreement', launch='Launch', close='Close',
   inst='Installing…', upd='Updating to ' + VER + '…', work='INSTALLING', workupd='UPDATING', copying='Copying program files',
   instsub='This takes less than a minute', updsub='Your settings and fight history are kept',
   f1='Live damage & healing', f2='Event timers & alerts', f3='Discord status',
   done='Installation complete', doneupd='Update complete', doneok='APPLICATION INSTALLED', doneokupd='APPLICATION UPDATED',
   donesub='Files copied, shortcuts created', doneupdsub='Updated to version ' + VER, ok='Done',
   found='Found on this computer', nofound='Not found on this computer', miss='Not installed',
   note='<b>Without these components the app will not start and fights cannot be read.</b> Press the button below and the installer will download and install them for you.',
   allok='All set: you can play. Launch the app before the game or during it, the overlay appears on top of AION 2.',
   compgo='Download and install components', skip='Close without installing components',
   compsub='Downloading and installing components', compsec='INSTALLING COMPONENTS',
   compnote='Windows may ask for administrator rights: allow it. In the Npcap window click “I Agree”, “Install” and “Finish”, keep everything else as default. Npcap cannot be installed fully automatically: its license does not allow it.',
   fail='Could not install', failtext='Close Aion DPS Meter, check the folder and free disk space, then run the setup again.',
   un='Uninstall', untext='The app will be removed from this folder:', undata='Also delete settings and fight history', undatasub='They are stored separately from the app',
   unnote='Shortcuts and the “Apps & features” entry will be removed too.', uninst='Uninstall',
   unwork='Removing…', unworksec='REMOVING', unworksub='This takes a couple of seconds', undone='Uninstall complete',
   undonetitle='Aion DPS Meter is removed', undonetext='Thank you for using the app!'),
}

def sec(y, text): return f'<div class="sec" style="top:{y}px"><b></b>{text}<i></i></div>'
def header(sub): return f'<div class="logo"><img src="{ICON}" style="width:84px;height:84px;border-radius:22px"></div><div class="ttl">Aion DPS Meter</div><div class="sub">{sub}</div>'
def footer(t): return f'<div class="foot"><span>GPL-3.0</span><div class="m"><i id="shk" style="width:48px;height:44px;display:block"></i>{t["author"]}</div><span style="text-align:right">{t["oss"]}</span></div>'
def pill(): return '<div class="pill"></div>'
def icon(ok): return f'<div class="ic {"ok" if ok else "no"}">{CHECK if ok else "!"}</div>'
def page(body): return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="bg"></div>{body}<div class="ring"></div></body></html>'

def SHK(hot):
    # акула с запасом по краям: свечение при наведении целиком помещается в картинку (иначе виден квадрат)
    st = 'height:44px;filter:drop-shadow(0 0 2px #e6dccf) drop-shadow(0 0 4px #b9a4ff)' if hot else 'height:44px;opacity:.9'
    return f'<div style="position:absolute;left:10px;top:10px"><img src="{SHARK}" style="position:absolute;left:2px;top:0;{st}"></div>'
def shark_html(): return f'<img src="{SHARK}" style="position:absolute;left:2px;top:0;height:44px">'

# ------------------------------------------------------------------ страницы
def pg_main(t, net, pcap):
    cards = ''
    xs = (40, 278, 516)
    data = ((True, t['prog'], t['progsub'], ('g', t['ready'])),
            (net, t['net'], t['netsub'], ('m', t['have']) if net else None),
            (pcap, t['pcap'], t['pcapsub'], ('m', t['have']) if pcap else None))
    for x, (ok, nm, sb, chip) in zip(xs, data):
        c = f'<div class="card" style="left:{x}px;top:214px;width:224px;height:142px;padding:16px">'
        c += f'<div style="display:flex;align-items:center;gap:10px">{icon(ok)}<span class="nm">{nm}</span></div><div class="s12" style="margin-top:10px;height:34px">{sb}</div></div>'
        if chip: c += f'<div class="chip chip{chip[0]}" style="left:{x+16}px;top:312px;width:192px">{chip[1]}</div>'
        cards += c
    folder = (f'<div class="card" style="left:40px;top:372px;width:700px;height:140px;border-color:#ffffffaa;box-shadow:0 0 34px #b9a4ff55,inset 0 1px 0 #ffffffbb,0 14px 30px #1a0f4a66">'
              f'<div class="abs" style="left:18px;top:12px;display:flex;align-items:center;gap:10px;height:28px">{FOLDER}<span style="font-size:15px;font-weight:800">{t["where"]}</span></div>'
              f'<div class="abs" style="right:18px;top:12px;height:28px;display:flex;align-items:center;font-size:11.5px;font-weight:700;opacity:.8">{t["need"]}</div>'
              f'<div class="abs" style="left:18px;top:48px;width:544px;height:50px;border-radius:14px;background:#120c30;border:1px solid #ffffff44"></div>'
              f'<div class="abs s12" style="left:18px;top:106px;width:660px">{t["hint"]}</div></div>')
    hero = (f'<div style="position:absolute;left:40px;top:24px;width:220px;height:145px;'
            f'background:url({CONCEPT}) -73px -282px/740px 750px no-repeat;'
            'border-radius:16px;border:1px solid #e5ba6844"></div>'
            '<div style="position:absolute;left:292px;top:76px;color:#ffe9bb;font-size:32px;font-weight:800">Aion DPS Meter</div>'
            f'<div style="position:absolute;left:294px;top:122px;color:#e5d7ed;font-size:14px">{t["sub"]}</div>')
    body = hero + pill() + sec(190, t['comps']) + cards + folder + footer(t)
    return page(body)

def pg_eula(t, lang):
    body = (header(t['eula']) + '<div class="card flat" style="left:40px;top:196px;width:700px;height:396px"></div>' + footer(t))
    return page(body)

def pg_work(t, upd):
    key = 'workupd' if upd else 'work'
    feats = ''
    ics = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="#fff"><rect x="4" y="13" width="4" height="7" rx="1"/><rect x="10" y="8" width="4" height="12" rx="1"/><rect x="16" y="4" width="4" height="16" rx="1"/></svg>',
           '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.5 2"/></svg>',
           '<svg width="22" height="22" viewBox="0 0 24 24" fill="#fff"><path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-5 4v-4H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z"/></svg>')
    for i, (ic, k) in enumerate(zip(ics, ('f1', 'f2', 'f3'))):
        x = 40 + i * 238
        feats += f'<div class="card" style="left:{x}px;top:446px;width:224px;height:100px;padding:18px"><div style="width:38px;height:38px;border-radius:12px;background:#ffffff22;border:1px solid #ffffff44;display:grid;place-items:center">{ic}</div><div class="nm" style="margin-top:12px;font-size:13px;white-space:nowrap">{t[k]}</div></div>'
    body = (header(t['upd'] if upd else t['inst']) + sec(190, t[key]) +
            f'<div class="card flat" style="left:40px;top:214px;width:700px;height:200px">'
            f'<div class="abs nm" style="left:24px;top:24px;font-size:15px">{t["copying"]}</div>'
            f'<div class="abs" style="left:24px;top:110px;width:652px;height:14px;border-radius:7px;background:#ffffff26;box-shadow:inset 0 1px 3px #0006"></div>'
            f'<div class="abs s12" style="left:24px;top:142px;font-size:13px">{t["updsub"] if upd else t["instsub"]}</div></div>' + feats + footer(t))
    return page(body)

def row_done(y, ok, nm, sb, chip):
    chiphtml = f'<div style="position:absolute;right:58px;top:15px;height:34px;padding:0 18px;border-radius:12px;display:flex;align-items:center;font-size:12.5px;font-weight:800;' + ('background:linear-gradient(180deg,#b9a4ff,#8a6fe0);color:#fff' if ok else 'background:#ffc27a2a;color:#ffd699;border:1px solid #ffc27a55') + f'">{chip}</div>'
    return (f'<div class="card" style="left:40px;top:{y}px;width:700px;height:64px;padding:0 18px;display:flex;align-items:center;gap:14px">'
            f'<div class="ic {"ok" if ok else "no"}" style="width:30px;height:30px">{CHECK if ok else "!"}</div><div><div class="nm" style="font-size:15px">{nm}</div><div class="s12" style="margin-top:2px">{sb}</div></div></div>' + chiphtml.replace('top:15px', f'top:{y+15}px'))

def pg_done(t, upd, net, pcap):
    body = header(t['doneupd'] if upd else t['done']) + sec(190, t['doneokupd'] if upd else t['doneok'])
    body += row_done(214, True, 'Aion DPS Meter v' + VER, t['doneupdsub'] if upd else t['donesub'], t['ok'])
    body += sec(296, t['comps'])
    body += row_done(320, net, t['net'], t['found'] if net else t['nofound'], t['ok'] if net else t['miss'])
    body += row_done(394, pcap, t['pcap'], t['found'] if pcap else t['nofound'], t['ok'] if pcap else t['miss'])
    if net and pcap:
        body += f'<div class="abs" style="left:40px;top:480px;width:700px;text-align:center;font-size:14px;line-height:1.5;color:#e3dcf5">{t["allok"]}</div>'
    else:
        body += f'<div class="abs" style="left:40px;top:478px;width:700px;padding:14px 18px;border-radius:16px;background:#ffc27a1f;border:1px solid #ffc27a66;font-size:13px;line-height:1.5">{t["note"]}</div>'
    return page(body + footer(t))

def pg_fail(t):
    return page(header(t['fail']) + f'<div class="card flat" style="left:40px;top:214px;width:700px;height:110px;padding:22px 24px;font-size:14px;line-height:1.55;color:#ffb4a2">{t["failtext"]}</div>' + footer(t))

COMP_Y = (214, 332)
def pg_comp(t):
    rows = ''
    for y, nm in zip(COMP_Y, (t['net'], t['pcap'])):
        rows += (f'<div class="card flat" style="left:40px;top:{y}px;width:700px;height:106px"></div>'
                 f'<div class="abs nm" style="left:108px;top:{y+20}px;font-size:15px">{nm}</div>'
                 f'<div class="abs" style="left:108px;top:{y+80}px;width:592px;height:10px;border-radius:5px;background:#ffffff26;box-shadow:inset 0 1px 3px #0006"></div>')
    note = f'<div class="abs" style="left:40px;top:454px;width:700px;padding:14px 18px;border-radius:16px;background:#b9a4ff1f;border:1px solid #b9a4ff66;font-size:12.5px;line-height:1.5">{t["compnote"]}</div>'
    return page(header(t['compsub']) + sec(190, t['compsec']) + rows + note + footer(t))

def pg_un(t):
    body = (header(t['un']) + f'<div class="abs" style="left:40px;top:196px;font-size:14px;font-weight:700;color:#e3dcf5">{t["untext"]}</div>'
            f'<div class="abs" style="left:40px;top:226px;width:700px;height:50px;border-radius:14px;background:#120c30;border:1px solid #ffffff44"></div>'
            f'<div class="abs s12" style="left:40px;top:372px;font-size:13px">{t["unnote"]}</div>' + footer(t))
    return page(body)
def pg_unwork(t):
    return page(header(t['unwork']) + sec(190, t['unworksec']) +
                f'<div class="card flat" style="left:40px;top:214px;width:700px;height:200px"><div class="abs nm" style="left:24px;top:24px;font-size:15px">Aion DPS Meter</div>'
                f'<div class="abs" style="left:24px;top:110px;width:652px;height:14px;border-radius:7px;background:#ffffff26;box-shadow:inset 0 1px 3px #0006"></div>'
                f'<div class="abs s12" style="left:24px;top:142px;font-size:13px">{t["unworksub"]}</div></div>' + footer(t))
def pg_undone(t):
    return page(header(t['undone']) + f'<div class="abs" style="left:0;right:0;top:230px;text-align:center"><div class="ic ok" style="width:76px;height:76px;margin:0 auto;box-shadow:0 0 40px #e6dcffaa;transform:scale(1)">{CHECK.replace("14","34")}</div>'
                f'<div style="font-size:24px;font-weight:800;margin-top:22px">{t["undonetitle"]}</div><div style="font-size:14px;opacity:.75;margin-top:8px">{t["undonetext"]}</div></div>' + footer(t))

# ------------------------------------------------------------------ управляющие элементы (рисуются поверх фона)
def ctrl_btn(kind, text, w, h, hot, pad=0):
    inner = ''
    if kind == 'white':
        top, bot = ('#ffe7a7', '#d8a54e') if not hot else ('#fff1c7', '#f0c36b')
        bl = max(pad - 6, 0)   # свечение не выходит за рамку картинки, иначе виден светлый прямоугольник
        glow = f'0 {bl//3}px {bl}px {"#b9a4ff88" if not hot else "#e6dcffcc"}' if bl else 'none'
        st = f'background:linear-gradient(180deg,{top},{bot});color:#24152f;box-shadow:{glow};border-radius:{h//2}px;font-size:{16 if h>=50 else 14}px'
    elif kind == 'violet':
        st = f'background:linear-gradient(180deg,#{"c4b0ff" if hot else "b9a4ff"},#{"8f74e8" if hot else "7e63d8"});color:#fff;border-radius:{min(14,h//2)}px;font-size:13px;box-shadow:0 6px 16px #3a2a8a66'
    elif kind == 'glass':
        st = f'background:linear-gradient(180deg,#ffffff{"40" if hot else "28"},#ffffff{"1c" if hot else "10"});border:1px solid #ffffff{"99" if hot else "66"};border-radius:{h//2 if h<=52 else 14}px;font-size:14px'
    elif kind == 'field':
        st = f'background:linear-gradient(180deg,#ffffff,#{"efe6ff" if hot else "d9ccff"});color:#4a3590;border-radius:14px;font-size:14px'
    elif kind == 'link':
        st = f'color:#{"ffffff" if hot else "d9ccff"};font-size:13px;font-weight:700;text-decoration:underline;text-underline-offset:3px'
    return f'<div style="position:absolute;left:{pad}px;top:{pad}px;width:{w}px;height:{h}px" class="btn" ><div class="btn" style="width:100%;height:100%;{st}">{text}</div></div>'

def ctrl_toggle(t, key, on, hot=False):
    sw = ('<span style="width:46px;height:26px;border-radius:13px;background:linear-gradient(180deg,#b9a4ff,#8a6fe0);border:1px solid #ffffff66;position:relative;flex:none;box-shadow:0 0 12px #b9a4ff66"><i style="position:absolute;top:3px;right:3px;width:18px;height:18px;border-radius:50%;background:#fff;box-shadow:0 2px 6px #0006"></i></span>' if on else
          '<span style="width:46px;height:26px;border-radius:13px;background:#ffffff33;border:1px solid #ffffff66;position:relative;flex:none"><i style="position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#ffffffaa;box-shadow:0 2px 6px #0006"></i></span>')
    return (f'<div class="card" style="left:0;top:0;width:344px;height:58px;border-radius:20px;display:flex;align-items:center;gap:12px;padding:0 18px;{"border-color:#ffffffaa" if hot else ""}">'
            f'<div style="flex:1"><div class="nm" style="font-size:13.5px">{t[key]}</div><div class="s12" style="font-size:11px;margin-top:2px">{t[key+"sub"]}</div></div>{sw}</div>')

def ctrl_win(kind, hot):
    # круглые стеклянные кнопки окна 26×26: свернуть (чёрточка) и закрыть (крестик)
    if kind == 'close' and hot: bg = 'linear-gradient(180deg,#ff9bb4,#e0587f)'; bd = '#ffffffcc'
    else: bg = f'linear-gradient(180deg,#ffffff{"4a" if hot else "26"},#ffffff{"22" if hot else "10"})'; bd = f'#ffffff{"bb" if hot else "66"}'
    g = ('<i style="position:absolute;left:7px;top:12px;width:12px;height:2px;border-radius:1px;background:#fff"></i>' if kind == 'min' else
         '<i style="position:absolute;left:6px;top:12px;width:14px;height:2px;border-radius:1px;background:#fff;transform:rotate(45deg)"></i><i style="position:absolute;left:6px;top:12px;width:14px;height:2px;border-radius:1px;background:#fff;transform:rotate(-45deg)"></i>')
    return f'<div style="position:absolute;left:0;top:0;width:24px;height:24px;border-radius:50%;background:{bg};border:1px solid {bd};box-sizing:content-box">{g}</div>'

def ctrl_seg(text, active, hot):
    if active: st = 'background:linear-gradient(180deg,#fff,#d9ccff);color:#4a3590'
    else: st = f'color:#fff;opacity:{1 if hot else .6}'
    return f'<div class="btn" style="width:46px;height:28px;border-radius:14px;font-size:11.5px;{st}">{text}</div>'

def spinner(angle):
    return (f'<svg width="30" height="30" viewBox="0 0 30 30"><circle cx="15" cy="15" r="12" fill="none" stroke="#ffffff33" stroke-width="3.5"/>'
            f'<g transform="rotate({angle} 15 15)"><path d="M15 3a12 12 0 0 1 12 12" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/></g></svg>')
def state_icon(kind):
    if kind == 'ok': return f'<div class="ic ok" style="width:30px;height:30px">{CHECK}</div>'
    if kind == 'fail': return '<div class="ic" style="width:30px;height:30px;background:linear-gradient(180deg,#ffb4a2,#ff7a63);color:#4a0f05">✕</div>'
    if kind == 'wait': return '<svg width="30" height="30" viewBox="0 0 30 30"><circle cx="15" cy="15" r="12" fill="none" stroke="#ffffff55" stroke-width="2.5"/></svg>'
    return spinner(int(kind) * 45)

def fill_frame(i, n=8):
    # золото-лавандовая заливка полосы с бегущим бликом
    pos = (i / n) * 140 - 20
    return (f'<div style="width:100%;height:100%;border-radius:7px;background:linear-gradient(90deg,#9b86ff,#d9ccff);position:relative;overflow:hidden">'
            f'<i style="position:absolute;top:0;bottom:0;left:{pos}%;width:22%;background:linear-gradient(100deg,transparent,#ffffffaa,transparent)"></i></div>')

# ------------------------------------------------------------------ рендер
PW = sync_playwright().start()
BR = PW.chromium.launch(executable_path=os.environ.get('AION_CHROMIUM'), args=['--allow-file-access-from-files'])
PG = BR.new_page(viewport={'width': W, 'height': H}, device_scale_factor=SC)
TMPH = Path(OUT) / '_render.html'
def load(html):
    open(TMPH, 'w', encoding='utf-8').write(html); PG.goto(TMPH.as_uri())
def shot(html, w, h, transparent=False, js=None):
    PG.set_viewport_size({'width': w, 'height': h})
    load(html); PG.evaluate('document.fonts.ready')
    if js: PG.evaluate(js)
    PG.wait_for_function('Array.from(document.images).every(i=>i.complete)')
    png = PG.screenshot(omit_background=transparent, clip={'x': 0, 'y': 0, 'width': w, 'height': h})
    from io import BytesIO
    return Image.open(BytesIO(png)).convert('RGBA')

PAGES = {}   # имя → PIL-картинка страницы без живых элементов
def save_page(name, html, js=None, extra=None):
    html = html.replace('</body>', shark_overlay(html) + '</body>') if False else html
    im = shot(html, W, H, js=js)
    PAGES[name] = im
    im.convert('RGB').save(os.path.join(OUT, f'bg_{name}.jpg'), quality=96, optimize=True, subsampling=0)
    im = Image.open(os.path.join(OUT, f'bg_{name}.jpg')).convert('RGBA'); PAGES[name] = im
    return im

def px(v): return int(round(v * SC))
def crop(page, x, y, w, h): return PAGES[page].crop((px(x), px(y), px(x + w), px(y + h)))
def comp_ctrl(page, name, x, y, w, h, html):
    """картинка элемента: кусок фона страницы + нарисованный поверх элемент"""
    base = crop(page, x, y, w, h)
    over = shot(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="background:transparent;width:{w}px;height:{h}px">{html}</body></html>', w, h, transparent=True)
    base.alpha_composite(over)
    base.convert('RGB').save(os.path.join(OUT, name + '.png'), optimize=True)
    return base
def frames(page, name, x, y, w, h, html0, html1, n=4):
    a = comp_ctrl(page, name + '_0', x, y, w, h, html0)
    b = comp_ctrl(page, name + '_3', x, y, w, h, html1)
    for i in (1, 2):
        Image.blend(a, b, i / 3).convert('RGB').save(os.path.join(OUT, f'{name}_{i}.png'), optimize=True)

LAYOUT = {}
for lang in ('ru', 'en'):
    t = T[lang]
    # --- главная: 4 варианта по найденным компонентам
    for net in (0, 1):
        for pc in (0, 1):
            save_page(f'main{net}{pc}_{lang}', pg_main(t, net, pc))
    # координаты акулы берём из вёрстки
    PG.set_viewport_size({'width': W, 'height': H}); load(pg_main(t, 1, 1)); PG.wait_for_timeout(150)
    r = PG.evaluate('(()=>{const b=document.getElementById("shk").getBoundingClientRect();return [b.x,b.y,b.width,b.height]})()')
    LAYOUT['shark_'+lang] = [round(v) for v in r]
    save_page(f'eula_{lang}', pg_eula(t, lang))
    save_page(f'work_inst_{lang}', pg_work(t, False)); save_page(f'work_upd_{lang}', pg_work(t, True))
    for u in (0, 1):
        for net in (0, 1):
            for pc in (0, 1):
                save_page(f'done{u}{net}{pc}_{lang}', pg_done(t, u, net, pc))
    save_page(f'fail_{lang}', pg_fail(t))
    save_page(f'comp_{lang}', pg_comp(t))
    save_page(f'un_{lang}', pg_un(t)); save_page(f'unwork_{lang}', pg_unwork(t)); save_page(f'undone_{lang}', pg_undone(t))

    # --- кнопки главной
    M = f'main01_{lang}'  # образец фона под кнопками (карточки без «Установлен»)
    frames(M, f'b_install_{lang}', 186, 584, 408, 80, ctrl_btn('white', t['install'], 380, 56, False, 14), ctrl_btn('white', t['install'], 380, 56, True, 14))
    frames(M, f'b_browse_{lang}', 612, 420, 110, 50, ctrl_btn('field', t['browse'], 110, 50, False), ctrl_btn('field', t['browse'], 110, 50, True))
    frames(f'main00_{lang}', f'b_getnet_{lang}', 294, 312, 192, 34, ctrl_btn('white', t['get'], 192, 34, False), ctrl_btn('white', t['get'], 192, 34, True))
    frames(f'main00_{lang}', f'b_getpcap_{lang}', 532, 312, 192, 34, ctrl_btn('white', t['get'], 192, 34, False), ctrl_btn('white', t['get'], 192, 34, True))
    for k, on in (('0', 0), ('1', 1)):
        comp_ctrl(M, f't_desk_{lang}_{k}', 40, 526, 344, 58, ctrl_toggle(t, 'desk', on))
        comp_ctrl(M, f't_auto_{lang}_{k}', 396, 526, 344, 58, ctrl_toggle(t, 'auto', on))
    # кнопки соглашения
    E = f'eula_{lang}'
    frames(E, f'b_eagree_{lang}', 560, 608, 180, 52, ctrl_btn('white', t['agree'], 180, 52, False), ctrl_btn('white', t['agree'], 180, 52, True))
    frames(E, f'b_ecancel_{lang}', 400, 608, 150, 52, ctrl_btn('glass', t['cancel'], 150, 52, False), ctrl_btn('glass', t['cancel'], 150, 52, True))
    frames(E, f'b_eback_{lang}', 40, 608, 130, 52, ctrl_btn('glass', t['back'], 130, 52, False), ctrl_btn('glass', t['back'], 130, 52, True))
    # итог
    D = f'done001_{lang}'; D2 = f'done011_{lang}'
    frames(D, f'b_compgo_{lang}', 170, 546, 440, 76, ctrl_btn('white', t['compgo'], 420, 56, False, 10), ctrl_btn('white', t['compgo'], 420, 56, True, 10))
    frames(D, f'b_skip_{lang}', 240, 622, 300, 32, ctrl_btn('link', t['skip'], 300, 32, False), ctrl_btn('link', t['skip'], 300, 32, True))
    frames(D2, f'b_launch_{lang}', 400, 546, 340, 76, ctrl_btn('white', t['launch'], 320, 56, False, 10), ctrl_btn('white', t['launch'], 320, 56, True, 10))
    frames(D2, f'b_close_{lang}', 40, 556, 170, 56, ctrl_btn('glass', t['close'], 170, 56, False), ctrl_btn('glass', t['close'], 170, 56, True))
    F = f'fail_{lang}'
    frames(F, f'b_failclose_{lang}', 560, 608, 180, 52, ctrl_btn('white', t['close'], 180, 52, False), ctrl_btn('white', t['close'], 180, 52, True))
    # компоненты
    C = f'comp_{lang}'
    frames(C, f'b_ccancel_{lang}', 290, 600, 200, 48, ctrl_btn('glass', t['cancel'], 200, 48, False), ctrl_btn('glass', t['cancel'], 200, 48, True))
    # удаление
    U = f'un_{lang}'
    comp_ctrl(U, f't_wipe_{lang}_0', 40, 300, 344, 58, ctrl_toggle(t, 'undata', 0)); comp_ctrl(U, f't_wipe_{lang}_1', 40, 300, 344, 58, ctrl_toggle(t, 'undata', 1))
    frames(U, f'b_uninst_{lang}', 560, 608, 180, 52, ctrl_btn('white', t['uninst'], 180, 52, False), ctrl_btn('white', t['uninst'], 180, 52, True))
    frames(U, f'b_uncancel_{lang}', 400, 608, 150, 52, ctrl_btn('glass', t['cancel'], 150, 52, False), ctrl_btn('glass', t['cancel'], 150, 52, True))
    frames(f'undone_{lang}', f'b_unclose_{lang}', 560, 608, 180, 52, ctrl_btn('white', t['close'], 180, 52, False), ctrl_btn('white', t['close'], 180, 52, True))
    # кнопки окна (одинаковые на всех страницах, фон берём с соглашения)
    for nm, kd in (('wmin', 'min'), ('wclose', 'close')):
        x = 700 if kd == 'min' else 732
        frames(f'eula_{lang}', f'b_{nm}_{lang}', x, 12, 26, 26, ctrl_win(kd, False), ctrl_win(kd, True))
    # значки состояния строк компонентов (двух строк) и заливка полос
    for ri, y in enumerate(COMP_Y):
        for st in ['wait', 'ok', 'fail'] + [str(i) for i in range(8)]:
            comp_ctrl(C, f'i{ri}_{st}_{lang}', 62, y + 22, 30, 30, state_icon(st))
if True:
    M = 'main01_ru'
    for lang in ('ru', 'en'):
        M = f'main01_{lang}'
        sx, sy, sw, sh = LAYOUT['shark_'+lang]
        frames(M, f'b_shark_{lang}', sx - 10, sy - 10, sw + 20, sh + 20, SHK(False), SHK(True))
    # сегменты RU / EN
    for seg, x, tx in (('ru', 643, 'RU'), ('en', 691, 'EN')):
        for a, name in ((1, 'a'), (0, 'i')):
            frames('main01_ru', f'b_seg{seg}_{name}', x, 47, 46, 28, ctrl_seg(tx, a, False), ctrl_seg(tx, a, True))
    # заливка полосы (8 кадров блика), 652×14
    for i in range(8):
        im = shot(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="background:transparent;width:652px;height:14px">{fill_frame(i)}</body></html>', 652, 14, transparent=True)
        bg = Image.new('RGBA', im.size, (0x1F, 0x16, 0x50, 255)); bg.alpha_composite(im); bg.convert('RGB').save(os.path.join(OUT, f'fill_{i}.png'), optimize=True)
    # Заглушка точек для нагляда

# --- впечатываем кнопки (в обычном состоянии) прямо в фон страниц: они часть окна, а не наклейки
def over_img(html, w, h):
    return shot(f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="background:transparent;width:{w}px;height:{h}px">{html}</body></html>', w, h, transparent=True)
def put(page, x, y, w, h, html):
    PAGES[page].alpha_composite(over_img(html, w, h), (px(x), px(y)))
def resave(page):
    PAGES[page].convert('RGB').save(os.path.join(OUT, f'bg_{page}.jpg'), quality=96, optimize=True, subsampling=0)
for lang in ('ru', 'en'):
    t = T[lang]
    sx, sy, sw, sh = LAYOUT['shark_' + lang]
    def wins(pg, shk=True):
        put(pg, 700, 12, 26, 26, ctrl_win('min', False)); put(pg, 732, 12, 26, 26, ctrl_win('close', False))
        if shk: put(pg, sx - 10, sy - 10, sw + 20, sh + 20, SHK(False))  # акула есть на каждой странице (на главной — отдельно)
    for net in (0, 1):
        for pc in (0, 1):
            pg = f'main{net}{pc}_{lang}'
            put(pg, 186, 584, 408, 80, ctrl_btn('white', t['install'], 380, 56, False, 14))
            put(pg, 612, 420, 110, 50, ctrl_btn('field', t['browse'], 110, 50, False))
            if not net: put(pg, 294, 312, 192, 34, ctrl_btn('white', t['get'], 192, 34, False))
            if not pc: put(pg, 532, 312, 192, 34, ctrl_btn('white', t['get'], 192, 34, False))
            put(pg, 643, 47, 46, 28, ctrl_seg('RU', lang == 'ru', False)); put(pg, 691, 47, 46, 28, ctrl_seg('EN', lang == 'en', False))
            put(pg, sx - 10, sy - 10, sw + 20, sh + 20, SHK(False))
            wins(pg, False); resave(pg)
    pg = f'eula_{lang}'
    put(pg, 560, 608, 180, 52, ctrl_btn('white', t['agree'], 180, 52, False)); put(pg, 400, 608, 150, 52, ctrl_btn('glass', t['cancel'], 150, 52, False))
    put(pg, 40, 608, 130, 52, ctrl_btn('glass', t['back'], 130, 52, False)); wins(pg); resave(pg)
    for u in (0, 1):
        for net in (0, 1):
            for pc in (0, 1):
                pg = f'done{u}{net}{pc}_{lang}'
                if net and pc:
                    put(pg, 400, 546, 340, 76, ctrl_btn('white', t['launch'], 320, 56, False, 10)); put(pg, 40, 556, 170, 56, ctrl_btn('glass', t['close'], 170, 56, False))
                else:
                    put(pg, 170, 546, 440, 76, ctrl_btn('white', t['compgo'], 420, 56, False, 10)); put(pg, 240, 622, 300, 32, ctrl_btn('link', t['skip'], 300, 32, False))
                wins(pg); resave(pg)
    pg = f'fail_{lang}'; put(pg, 560, 608, 180, 52, ctrl_btn('white', t['close'], 180, 52, False)); wins(pg); resave(pg)
    pg = f'comp_{lang}'; put(pg, 290, 600, 200, 48, ctrl_btn('glass', t['cancel'], 200, 48, False)); wins(pg); resave(pg)
    pg = f'un_{lang}'; put(pg, 560, 608, 180, 52, ctrl_btn('white', t['uninst'], 180, 52, False)); put(pg, 400, 608, 150, 52, ctrl_btn('glass', t['cancel'], 150, 52, False)); wins(pg); resave(pg)
    pg = f'undone_{lang}'; put(pg, 560, 608, 180, 52, ctrl_btn('white', t['close'], 180, 52, False)); wins(pg); resave(pg)
    # страницы хода установки/удаления: акула просто на фоне (кнопки на них нет)
    for pg in (f'work_inst_{lang}', f'work_upd_{lang}', f'unwork_{lang}'):
        put(pg, sx - 10, sy - 10, sw + 20, sh + 20, SHK(False)); resave(pg)
LAYOUT['comp_y'] = list(COMP_Y)
json.dump(LAYOUT, open(os.path.join(HERE, 'layout.json'), 'w'))
BR.close(); PW.stop()
n = len(os.listdir(OUT)); sz = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) // 1024
print(n, 'files', sz, 'KB', LAYOUT)

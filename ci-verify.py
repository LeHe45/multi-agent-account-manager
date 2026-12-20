import glob, os, re, sys
from collections import Counter

def read(p):
    try:
        return open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        return ''

print('=== REJ 逐块核对 ===')
rejs = sorted(glob.glob('**/*.rej', recursive=True))
print('rej files:', len(rejs), rejs)
total_hunks = 0
for rej in rejs:
    target = rej[:-4]
    tlines = set(x.strip() for x in read(target).splitlines() if x.strip())
    hunks = []
    cur = None
    for line in read(rej).splitlines():
        if line.startswith('@@'):
            cur = {'head': line, 'add': [], 'del': []}
            hunks.append(cur)
        elif cur is not None and line.startswith('+') and not line.startswith('+++'):
            if line[1:].strip():
                cur['add'].append(line[1:].strip())
        elif cur is not None and line.startswith('-') and not line.startswith('---'):
            if line[1:].strip():
                cur['del'].append(line[1:].strip())
    for i, h in enumerate(hunks, 1):
        total_hunks += 1
        present = [x for x in h['add'] if x in tlines]
        missing = [x for x in h['add'] if x not in tlines]
        still = [x for x in h['del'] if x in tlines]
        print('REJ %s #%d %s add_present=%d/%d del_still=%d/%d' % (target, i, h['head'], len(present), len(h['add']), len(still), len(h['del'])))
        for x in missing[:6]:
            print('  MISSING +', x[:180])
        for x in still[:3]:
            print('  STILL   -', x[:180])
print('rej hunks total:', total_hunks)

print('=== 弹窗/头像/背景/底栏/版本号 ===')
markers = [
    ('弹窗-main', 'src/main.ts', 'modal-card update-modal-card'),
    ('弹窗-css', 'src/styles.css', '.update-modal-overlay .update-modal-card'),
    ('弹窗-移动端', 'src/styles.css', '.wx-mobile .inline-modal:not(.direct-fullscreen-overlay) .modal-card'),
    ('头像-提示', 'src/main.ts', 'profile-change-hint'),
    ('头像-文案', 'src/main.ts', '点击头像更换'),
    ('头像大图-批量修复', 'src/styles.css', 'v0.10.17 批量修复: 头像大图盖屏/滑动溢出/底栏遮内容/弹窗图标'),
    ('背景-浅色', 'src/styles.css', 'linear-gradient(165deg,#f7f9ff 0%,#eef2fb 55%,#e9eef9 100%)'),
    ('背景-深色', 'src/styles.css', 'linear-gradient(165deg,#0b1220 0%,#0d1628 55%,#111a2e 100%)'),
    ('底栏-css', 'src/styles.css', '.wx-mobile .mobile-bottom-nav{position:relative'),
    ('底栏-安全区', 'src/styles.css', 'env(safe-area-inset-bottom,0px) + 10px'),
    ('版本号-package', 'package.json', '0.10.17'),
    ('版本号-cargo', 'src-tauri/Cargo.toml', '0.10.17'),
    ('版本号-tauri', 'src-tauri/tauri.conf.json', '0.10.17'),    ('弹窗-外点关闭', 'src/main.ts', 'const updateOverlay'),    ('头像-isSelf', 'src/main.ts', 'isSelf ? "" :'),    ('版本号-cargolock', 'src-tauri/Cargo.lock', 'name = "yunlan-muse"'),
]
failed = []
for label, path, needle in markers:
    n = read(path).count(needle)
    print('MARK %s %s count=%d %s' % (label, path, n, needle[:80]))
    if n == 0:
        failed.append(label)
for path in ['package.json', 'package-lock.json', 'src-tauri/Cargo.toml', 'src-tauri/Cargo.lock', 'src-tauri/tauri.conf.json']:
    s = read(path)
    print('VER %s 0.10.17=%d 0.10.16=%d 0.10.15=%d' % (path, s.count('0.10.17'), s.count('0.10.16'), s.count('0.10.15')))
main = read('src/main.ts')
names = re.findall(r'(?m)^(?:export\s+)?(?:async\s+)?function\s+([A-Za-z0-9_$]+)', main)
dups = [k for k, v in Counter(names).items() if v > 1]
print('main.ts functions:', len(names), 'duplicate names:', dups)
print('styles.css lines:', len(read('src/styles.css').splitlines()), 'main.ts lines:', len(main.splitlines()))
if failed:
    print('FAILED markers:', failed)
    sys.exit(1)
print('VERIFY OK')

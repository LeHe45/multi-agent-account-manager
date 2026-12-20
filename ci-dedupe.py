import pathlib, re, collections
p = pathlib.Path('src/main.ts')
lines = p.read_text(encoding='utf-8').splitlines(True)
pat = re.compile(r'^(?:export )?(?:async )?function ([A-Za-z_$][A-Za-z0-9_$]*)\s*\(')
seen = collections.Counter()
for i, l in enumerate(lines):
    m = pat.match(l)
    if m:
        seen[m.group(1)] += 1
        if seen[m.group(1)] > 1:
            print('dup', m.group(1), i + 1)
            lines[i] = 'export ' + l.replace(m.group(1), m.group(1) + 'Dup' + str(seen[m.group(1)]), 1) if not l.startswith('export ') else l.replace(m.group(1), m.group(1) + 'Dup' + str(seen[m.group(1)]), 1)
p.write_text(''.join(lines), encoding='utf-8')
print('done')

# v0.10.17 被拒块修复: 更新弹窗外点关闭(main.ts rej 中 updateOverlay 块) + Cargo.lock 版本
main_p = pathlib.Path('src/main.ts')
main_s = main_p.read_text(encoding='utf-8')
if 'const updateOverlay' not in main_s:
    rej = pathlib.Path('src/main.ts.rej')
    block = []
    if rej.exists():
        cur = []
        for rl in rej.read_text(encoding='utf-8', errors='replace').splitlines():
            if rl.startswith('@@'):
                if any('updateOverlay' in x for x in cur):
                    block = cur
                cur = []
            elif rl.startswith('+') and not rl.startswith('+++'):
                cur.append(rl[1:])
        if any('updateOverlay' in x for x in cur):
            block = cur
    block = block[next((i for i, x in enumerate(block) if 'const updateOverlay' in x), 0):]; block = block[:next((j + 1 for j in range(1, len(block)) if block[j].rstrip() == '  }'), len(block))]; anchor = 'document.querySelector("#update-recheck-btn")'
    if block and anchor in main_s:
        idx = main_s.index(anchor)
        line_start = main_s.rfind('\n', 0, idx) + 1
        main_s = main_s[:line_start] + '\n'.join(block) + '\n' + main_s[line_start:]
        main_p.write_text(main_s, encoding='utf-8')
        print('inserted updateOverlay block', len(block))
    else:
        print('updateOverlay block not inserted', len(block), anchor in main_s)
lock_p = pathlib.Path('src-tauri/Cargo.lock')
if lock_p.exists():
    lock_s = lock_p.read_text(encoding='utf-8')
    lock_s2 = lock_s.replace('name = "yunlan-muse"\nversion = "0.10.5"', 'name = "yunlan-muse"\nversion = "0.10.17"')
    if lock_s2 != lock_s:
        lock_p.write_text(lock_s2, encoding='utf-8')
        print('Cargo.lock yunlan-muse version -> 0.10.17')

# -C1 可能插入重复的顶层 const/let 声明, 重命名后续声明
lines = main_p.read_text(encoding='utf-8').splitlines(True)
pat2 = re.compile(r'^(?:export )?(?:const|let|var) ([A-Za-z_$][A-Za-z0-9_$]*)\b')
seen2 = collections.Counter()
for i, l in enumerate(lines):
    m = pat2.match(l)
    if m:
        seen2[m.group(1)] += 1
        if seen2[m.group(1)] > 1:
            print('dup var', m.group(1), i + 1)
            lines[i] = 'export ' + l.replace(m.group(1), m.group(1) + 'Dup' + str(seen2[m.group(1)]), 1) if not l.startswith('export ') else l.replace(m.group(1), m.group(1) + 'Dup' + str(seen2[m.group(1)]), 1)
main_p.write_text(''.join(lines), encoding='utf-8')

# styles.css 大块被拒时, 将 rej 中最大的新增块追加到文件末尾(弹窗/头像/背景/底栏)
css_p = pathlib.Path('src/styles.css')
css_s = css_p.read_text(encoding='utf-8')
if 'v0.10.17 批量修复' not in css_s:
    rej = pathlib.Path('src/styles.css.rej')
    hunks = []
    cur = []
    if rej.exists():
        for rl in rej.read_text(encoding='utf-8', errors='replace').splitlines():
            if rl.startswith('@@'):
                hunks.append(cur)
                cur = []
            elif rl.startswith('+') and not rl.startswith('+++'):
                cur.append(rl[1:])
        hunks.append(cur)
    big = max(hunks, key=len) if hunks else []
    if len(big) > 100:
        css_p.write_text(css_s.rstrip() + '\n\n' + '\n'.join(big) + '\n', encoding='utf-8')
        print('appended styles rej block', len(big))
    else:
        print('styles rej block not appended', len(big))

import pathlib
p = pathlib.Path('src/main.ts')
lines = p.read_text(encoding='utf-8').splitlines(True)
name = 'quotaWindowGroupKey'
hits = [(i, l.rstrip()) for i, l in enumerate(lines) if name in l]
print('hits', hits[:20])
decl = [i for i, l in enumerate(lines) if name in l and 'function' in l]
print('decl', decl)
for i in decl[1:]:
    lines[i] = lines[i].replace(name, name + 'Dup', 1)
p.write_text(''.join(lines), encoding='utf-8')
print('done')

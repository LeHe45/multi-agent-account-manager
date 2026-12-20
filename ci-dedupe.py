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

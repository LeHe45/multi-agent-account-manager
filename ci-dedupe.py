import pathlib, re
p = pathlib.Path('src/main.ts')
lines = p.read_text(encoding='utf-8').splitlines(True)
names = ['quotaWindowGroupKey']
for name in names:
    starts = [i for i, l in enumerate(lines) if re.match(r'\s*(?:export )?(?:async )?function ' + name + r'\s*\(', l)]
    print(name, starts)
    for start in reversed(starts[1:]):
        depth = 0
        started = False
        j = start
        while j < len(lines):
            depth += lines[j].count('{') - lines[j].count('}')
            if '{' in lines[j]:
                started = True
            j += 1
            if started and depth <= 0:
                break
        print('dedupe', name, start, j)
        del lines[start:j]
p.write_text(''.join(lines), encoding='utf-8')

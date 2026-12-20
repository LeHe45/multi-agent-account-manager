import pathlib, re
p = pathlib.Path('src/main.ts')
lines = p.read_text(encoding='utf-8').splitlines(True)
out = []
seen = set()
i = 0
while i < len(lines):
    m = re.match(r'(?:export )?(?:async )?function ([A-Za-z_$][A-Za-z0-9_$]*)\s*\(', lines[i])
    if m:
        depth = 0
        started = False
        j = i
        while j < len(lines):
            depth += lines[j].count('{') - lines[j].count('}')
            if '{' in lines[j]:
                started = True
            j += 1
            if started and depth <= 0:
                break
        if m.group(1) in seen:
            print('dedupe', m.group(1))
            i = j
            continue
        seen.add(m.group(1))
        out.extend(lines[i:j])
        i = j
        continue
    out.append(lines[i])
    i += 1
p.write_text(''.join(out), encoding='utf-8')

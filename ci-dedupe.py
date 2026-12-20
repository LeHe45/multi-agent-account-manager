import pathlib
p = pathlib.Path('src/main.ts')
t = p.read_text(encoding='utf-8')
name = 'quotaWindowGroupKey'
parts = t.split('function ' + name + '(')
print('occurrences', len(parts) - 1)
if len(parts) > 2:
    t = parts[0] + 'function ' + name + '(' + parts[1] + 'function ' + name + 'Dup(' + ('function ' + name + '(').join(parts[2:])
    p.write_text(t, encoding='utf-8')
print('done')

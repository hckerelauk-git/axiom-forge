import re
s = open('ir_full.txt', encoding='utf-8', errors='replace').read()
for name in ['relEq', 'relNe', 'relLt']:
    m = re.search(r'function ' + name + r'\b.*?(?=\nfunction |\Z)', s, re.S)
    if m:
        print(m.group(0))

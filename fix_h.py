import re

with open('main.tex', 'r', encoding='utf-8') as f:
    content = f.read()

content = re.sub(r'\\begin\{(table|figure)\}\[H\]', r'\\begin{\1}[htbp]', content)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(content)

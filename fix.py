import re

def fix_broken_tables(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # The broken string looks like: \begin{tabularx}{\textwidth}{|@|{|} l X X X @{}}
    # We want to match \begin{tabularx}{\textwidth}{|@|{|}(.*?)\\} where (.*?) is ` l X X X @{}`
    # Wait, the string is \begin{tabularx}{\textwidth}{|@|{|} l X X X @{}}
    # Let's write a regex to find \begin{tabularx}{\textwidth}{|@|{|}(.*?)\\}
    def fix_tabularx(m):
        inner_cols = m.group(1).replace('@{}', '').replace(' ', '').replace('}', '').strip()
        col_def = '|' + '|'.join(list(inner_cols)) + '|'
        return r'\begin{tabularx}{\textwidth}{' + col_def + '}'

    content = re.sub(r'\\begin\{tabularx\}\{\\textwidth\}\{\|\@\|\{\|\}(.*?)\}', fix_tabularx, content)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

fix_broken_tables('main.tex')

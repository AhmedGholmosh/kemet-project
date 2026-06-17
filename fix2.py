import re

def fix_tabularx(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # The broken string is \begintabularx\textwidth|...}
    # We want to replace it with \begin{tabularx}{\textwidth}{|...|}
    def fix_match(m):
        cols = m.group(1)
        return r'\begin{tabularx}{\textwidth}{' + cols + r'|}'

    content = re.sub(r'\\begintabularx\\textwidth(\|[^}]+)\}', fix_match, content)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

fix_tabularx('main.tex')

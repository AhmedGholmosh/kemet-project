import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix table specifically:
def table_repl(m):
    # This matches \begin{tabularx}{\textwidth}{|c| >{\hsize=1.4\hsize}X | >{\hsize=0.6\hsize}X |} from earlier
    # if I did that already, let's just make sure it's the right one.
    return m.group(0)

# Wait, let's manually find the block.
import sys

# print the exact table block
idx = text.find('EMAIL\_HOST')
if idx != -1:
    start = text.rfind(r'\begin{', 0, idx)
    end = text.find(r'\end{', idx)
    print("TABLE BLOCK FOUND:")
    print(text[start:end+15])


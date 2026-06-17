import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace('such as LLM network calls$) while', 'such as LLM network calls) while')

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

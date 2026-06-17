with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace("LLMs$)", "LLMs)")

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

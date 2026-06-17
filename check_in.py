with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

print('group of $ users' in text)
print('where  < 50\\%$' in text)
print('reaches  \\geq 5 compatible' in text)

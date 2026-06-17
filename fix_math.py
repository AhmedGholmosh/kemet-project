import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix U and n
text = re.sub(r'Let  = \\\{u_1', r'Let  = \\{u_1', text)
text = re.sub(r'group of \$ users', r'group of $ users', text)
text = re.sub(r'Each user \$ is mapped', r'Each user $ is mapped', text)
text = re.sub(r'where \$ is the total number', r'where $ is the total number', text)

# Fix Missing $ near >= 5
text = re.sub(r'reaches  \\geq', r'reaches  \\geq', text)

# Fix missing $ in chapter 4 load test?
# Wait, I already fixed those but maybe there are others. Let's do a catch-all.
text = re.sub(r'\(\=5\)', r'(=5$)', text)
text = re.sub(r'10,000 virtual users', r',000$ virtual users', text)
text = re.sub(r'40\\% exploring', r'\\%$ exploring', text)
text = re.sub(r'30\\% engaging', r'\\%$ engaging', text)
text = re.sub(r'20\\% invoking', r'\\%$ invoking', text)
text = re.sub(r'10\\% running', r'\\%$ running', text)
text = re.sub(r'45\\text\{ms\}', r'\\text{ms}$', text)
text = re.sub(r'1.2\\text\{s\}', r'.2\\text{s}$', text)
text = re.sub(r'5,000 concurrent', r',000$ concurrent', text)
text = re.sub(r'4.5\\text\{s\}', r'.5\\text{s}$', text)
text = re.sub(r'>8\\text\{s\}', r'$>8\\text{s}$', text)
text = re.sub(r'78\\% reduction', r'\\%$ reduction', text)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix U and n
text = text.replace(r'Let  = \{u_1', r'Let $U = \{u_1')
text = text.replace(r'group of  users', r'group of $n$ users')
text = text.replace(r'Each user  is mapped', r'Each user $u_i$ is mapped')
text = text.replace(r'where  is the total number', r'where $d$ is the total number')

# Fix Missing $ near >= 5
text = text.replace(r'reaches  \geq 5', r'reaches $N \geq 5$')

# Fix missing $ in chapter 4 load test and % errors
text = text.replace(r'(=5)', r'($k=5$)')
text = text.replace(r'10,000 virtual users', r'$10,000$ virtual users')
text = text.replace(r'40% exploring', r'40\% exploring')
text = text.replace(r'30% engaging', r'30\% engaging')
text = text.replace(r'20% invoking', r'20\% invoking')
text = text.replace(r'10% running', r'10\% running')
text = text.replace(r'45\text{ms}', r'$45\text{ms}$')
text = text.replace(r'1.2\text{s}', r'$1.2\text{s}$')
text = text.replace(r'5,000 concurrent', r'$5,000$ concurrent')
text = text.replace(r'4.5\text{s}', r'$4.5\text{s}$')
text = text.replace(r'>8\text{s}', r'$>8\text{s}$')
text = text.replace(r'78% reduction', r'78\% reduction')
text = text.replace(r'50%', r'50\%')

# Fix trailing users$) and Positives$) in tables
text = text.replace(r'users$)', r'users)')
text = text.replace(r'Positives$)', r'Positives)')

# The tabularx error: $\sim$45\% & $\sim$92\% & $\sim$78\% (tested on 15 users) 
# Wait, if I replaced 40% with 40\%, I should also replace the table ones if they have % unescaped
text = text.replace(r'~45%', r'~45\%')
text = text.replace(r'~92%', r'~92\%')
text = text.replace(r'~78%', r'~78\%')
text = text.replace(r'~35%', r'~35\%')
text = text.replace(r'~8%', r'~8\%')
text = text.replace(r'~12%', r'~12\%')

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

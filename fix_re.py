import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Replace missing variables using re.sub
text = re.sub(r'group of \$ users\. Each user \$ is mapped', r'group of $ users. Each user $ is mapped', text)
text = re.sub(r'where \$ is the total number of tourism categories', r'where $ is the total number of tourism categories', text)
text = re.sub(r'where \$ is the total number of candidate attractions\. Each candidate attraction \$ is represented', r'where $ is the total number of candidate attractions. Each candidate attraction $ is represented', text)
text = re.sub(r'Harmony Score \$ for each', r'Harmony Score $ for each', text)
text = re.sub(r'where\s+<\s+50\\%\$', r'where  < 50\\%$', text)
text = re.sub(r'reaches \ \\geq 5\$\$\s+compatible', r'reaches  \\geq 5$ compatible', text)
text = re.sub(r'Neighbors \(=5\$\)', r'Neighbors (=5$)', text)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("regex fixed")

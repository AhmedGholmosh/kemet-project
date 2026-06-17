import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix the missing variables / corruptions
replacements = [
    (r"group of \$ users. Each user \$ is mapped", r"group of \\$ users. Each user \\$ is mapped"),
    (r"where \$ is the total number of tourism categories", r"where \\$ is the total number of tourism categories"),
    (r"where \$ is the total number of candidate attractions. Each candidate attraction \$ is represented", r"where \\$ is the total number of candidate attractions. Each candidate attraction \\$ is represented"),
    (r"Harmony Score \$ for each destination", r"Harmony Score \\$ for each destination"),
    (r"where  < 50\\%\$", r"where \ < 50\%\$"),
    (r"reaches \ \\geq 5\$\$ compatible users", r"reaches \ \geq 5\$ compatible users"),
    (r"K-Nearest Neighbors \(=5\$\)", r"K-Nearest Neighbors (\=5\$)"),
    (r"threshold of >0.75\$\)", r"threshold of \$>0.75\$)"),
    (r"threshold of >0.75\)", r"threshold of \$>0.75\$)"),
    (r"distance threshold of >0.75", r"distance threshold of \$>0.75\$")
]

for old, new in replacements:
    text = re.sub(old, new, text)

# I will also just manually replace '.75$)' with '.75)'
text = text.replace('.75$)', '.75)')

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Done")

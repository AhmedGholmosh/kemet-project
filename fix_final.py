with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

replacements = [
    (r"reaches  \geq 5 compatible users", r"reaches  \geq 5$ compatible users"),
    (r"K-Nearest Neighbors (=5$) search", r"K-Nearest Neighbors (=5$) search"),
    (r"from (N)$ to effectively (1)$ in", r"from $\mathcal{O}(N)$ to effectively $\mathcal{O}(1)$ in"),
    (r"revealed a \\%$ reduction", r"revealed a \%$ reduction"),
    (r"where  < 50\\%$", r"where  < 50\%$"),
]

for old, new in replacements:
    text = text.replace(old, new)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed final vars")

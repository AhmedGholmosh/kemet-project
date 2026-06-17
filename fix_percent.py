with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(r"\% reduction", "96\% reduction")
text = text.replace(r"\%$ reduction", r"96\% reduction")
text = text.replace(r"\% $ reduction", r"96\% reduction")
# Let's just find "revealed a" and "reduction"
import re
text = re.sub(r"revealed a.*?reduction", r"revealed a 96\% reduction", text)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Fixed")

with open('main.tex', 'r', encoding='utf-8') as f:
    with open('out.txt', 'w', encoding='utf-8') as out:
        for i, line in enumerate(f):
            if '$' in line and 'equation' not in line:
                out.write(f"Line {i+1}: {line.strip()}\n")

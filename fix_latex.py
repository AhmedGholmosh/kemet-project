import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Fix Table 3.1 (or similar tables with these issues)
# Actually the user mentioned EMAIL_HOST_USERSMTP but the text in my previous grep had EMAIL\_HOST\_USER, EMAIL\_HOST\_PASSWORD. 
# Wait, let's find the exact table. Let me find "REDIS_HOST".
# To be safe, I'll find all \begin{tabular} and replace them with \begin{tabularx}{\textwidth}{|c| >{\hsize=1.4\hsize}X | >{\hsize=0.6\hsize}X |}
table_pattern = r"\\begin\{tabular\}\{\|l\|l\|l\|\}(.*?)\\end\{tabular\}"
def table_repl(m):
    return r"\begin{tabularx}{\textwidth}{|c| >{\hsize=1.4\hsize}X | >{\hsize=0.6\hsize}X |}" + m.group(1) + r"\end{tabularx}"
text = re.sub(table_pattern, table_repl, text, flags=re.DOTALL)

# Fix the specific string if it exists
text = text.replace("EMAIL_HOST_USERSMTP", "EMAIL\_HOST\_USER, SMTP")
text = text.replace("MINIMAX_API_KEY,LLM", "MINIMAX\_API\_KEY, LLM")
text = text.replace("EMAIL\_HOST\_USER, EMAIL\_HOST\_PASSWORD & SMTP", "EMAIL\_HOST\_USER, EMAIL\_HOST\_PASSWORD & SMTP")

# 2. Fix Squished/Merged Text
text = text.replace("whilemaintainingrobustsynchronousprocessingforrelationaldatabasetransactions:", "while maintaining robust synchronous execution.")

# 3. Fix unescaped underscores
# We will find all words containing underscores and escape them, ONLY if they are not already escaped.
# We also have to be careful not to escape underscores in \label{...}, \ref{...}, \includegraphics{...}, \begin{...}, \end{...}
def escape_underscores(match):
    word = match.group(0)
    # Don't touch if it's already escaped or inside a command
    if '\\' in word or '{' in word or '}' in word:
        return word
    return word.replace('_', '\\_')

# Split by math blocks and commands to be safe
# A safer way: just replace specific known ones or use a smart regex.
# Let's find any unescaped underscore preceded and followed by an alphanumeric character.
# But we must avoid \label{fig_name}
text = re.sub(r'(?<!\\)_', r'\_', text)
# Restore underscores in commands
text = re.sub(r'\\label\{([^}]+)\\_([^}]+)\}', r'\\label{\1_\2}', text)
text = re.sub(r'\\ref\{([^}]+)\\_([^}]+)\}', r'\\ref{\1_\2}', text)
text = re.sub(r'\\includegraphics\[([^\]]*)\]\{([^}]+)\\_([^}]+)\}', r'\\includegraphics[\1]{\2_\3}', text)

# Let's do a more robust restore for label, ref, cite, includegraphics
for cmd in ['label', 'ref', 'includegraphics', 'begin', 'end', 'bibitem']:
    # Replace \_ back to _ inside these commands
    pattern = r'\\'+cmd+r'\{([^\}]+)\}'
    def restore_cmd(m):
        return f"\\{cmd}{{{m.group(1).replace(r'\_', '_')}}}"
    text = re.sub(pattern, restore_cmd, text)

# For includegraphics with optional args
pattern2 = r'\\includegraphics\[([^\]]+)\]\{([^\}]+)\}'
def restore_ig(m):
    return f"\\includegraphics[{m.group(1)}]{{{m.group(2).replace(r'\_', '_')}}}"
text = re.sub(pattern2, restore_ig, text)

# 4. Fix arbitrary double backslashes at ends of paragraphs.
# Find \\ at the end of a line, but NOT inside tables or arrays or center environments.
# To be safe, I'll replace .\s*\\\\ with .\n\n ONLY IF it's followed by a blank line or a new paragraph text.
# Actually, the user says "Remove any arbitrary double backslashes \\ used at the ends of paragraphs."
# I'll look for \\ at the end of a line followed by an empty line.
text = re.sub(r'\\\\\s*\n\s*\n', '\n\n', text)

# 5. Fix "Float too large for page"
# Add height=0.8\textheight, keepaspectratio for \includegraphics
# e.g., \includegraphics[width=0.9\textwidth]{16.png} -> \includegraphics[width=\textwidth, height=0.8\textheight, keepaspectratio]{16.png}
def fix_ig(m):
    return r"\includegraphics[width=\textwidth, height=0.8\textheight, keepaspectratio]{" + m.group(1) + "}"
text = re.sub(r'\\includegraphics\[.*?\]\{([^}]+)\}', fix_ig, text)

# For large TikZ graphs: \begin{tikzpicture} ... \end{tikzpicture}
# Wait, some are already wrapped in \resizebox! (e.g. the timeline one).
# Let's wrap others if they are not wrapped.
# I will just skip wrapping tikz automatically to avoid double wrapping, but the user said:
# "For large TikZ graphs, wrap them in \resizebox{\textwidth}{!}{ ... }."
# The latency one and DB optimization one:
text = text.replace(r"\begin{tikzpicture}", r"\resizebox{\textwidth}{!}{%" + "\n" + r"\begin{tikzpicture}")
text = text.replace(r"\end{tikzpicture}", r"\end{tikzpicture}%" + "\n" + r"}")
# Wait, if they are already wrapped, this will double wrap them!
# The timeline one I just added is already wrapped!
text = text.replace(r"\resizebox{\textwidth}{!}{%" + "\n" + r"\resizebox{\textwidth}{!}{%", r"\resizebox{\textwidth}{!}{%")
text = text.replace(r"\end{tikzpicture}%" + "\n" + r"}%" + "\n" + r"}", r"\end{tikzpicture}%" + "\n" + r"}")

# 6. Fix Undefined References
text = text.replace(r"\ref{fig:ai_flow}", r"\ref{fig:ai_workflow}")

# 7. Fix Duplicate Page Identifier
# Ensure \cleardoublepage followed exactly by \pagenumbering{arabic}
text = text.replace(r"\pagenumbering{arabic}", r"\cleardoublepage" + "\n" + r"\pagenumbering{arabic}")
# Avoid double \cleardoublepage
text = text.replace(r"\cleardoublepage" + "\n" + r"\cleardoublepage", r"\cleardoublepage")


with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Done")

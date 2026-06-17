import re

def rewrite_tables(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Fix longtable
    def longtable_repl(m):
        inner = m.group(1)
        # replace \toprule, \midrule, \bottomrule with \hline
        inner = re.sub(r'\\toprule', r'\\hline', inner)
        inner = re.sub(r'\\midrule', r'\\hline', inner)
        inner = re.sub(r'\\bottomrule', r'\\hline', inner)
        
        # add \hline to every row in the body
        lines = inner.split('\n')
        new_lines = []
        for line in lines:
            new_lines.append(line)
            # if line is a table row ending with \\ and not part of headers/footers
            if line.strip().endswith(r'\\') and not 'textbf' in line:
                new_lines.append(r'\hline')
        
        return r'\begin{longtable}{|c|l|l|}' + '\n' + '\n'.join(new_lines) + '\n' + r'\end{longtable}'
        
    content = re.sub(r'\\begin\{longtable\}\{@\{\} c l l @\{\}\}(.*?)\\end\{longtable\}', longtable_repl, content, flags=re.DOTALL)

    # Fix tabularx tables
    def tabularx_repl(m):
        col_def = m.group(1)
        # Change @{} l X X X @{} to |l|X|X|X|
        col_def = col_def.replace('@{}', '').replace(' ', '')
        col_def_with_bars = '|' + '|'.join(list(col_def)) + '|'
        
        inner = m.group(2)
        inner = re.sub(r'\\toprule', r'\\hline', inner)
        inner = re.sub(r'\\midrule', r'\\hline', inner)
        inner = re.sub(r'\\bottomrule', r'\\hline', inner)
        inner = re.sub(r'\\addlinespace\n?', r'\\hline\n', inner)
        
        return r'\begin{tabularx}{\textwidth}{' + col_def_with_bars + '}' + inner + r'\end{tabularx}'

    content = re.sub(r'\\begin\{tabularx\}\{\\textwidth\}\{([^\}]+)\}(.*?)\\end\{tabularx\}', tabularx_repl, content, flags=re.DOTALL)

    # Fix \chapter{...} to have \clearpage immediately after it
    # We want to insert \clearpage after \chapter{...} but NOT \chapter*{...} since those are frontmatter (except maybe them too? user said "immediately after every \chapter{...} command").
    # Let's just do \chapter{...}.
    content = re.sub(r'(\\chapter\{[^\}]+\})\n(?!\\clearpage)', r'\1\n\\clearpage\n', content)

    # Specific page break
    content = content.replace(r'% ── 2.4 Summary ──' + '\n' + r'\section{Summary}', r'\clearpage' + '\n' + r'% ── 2.4 Summary ──' + '\n' + r'\section{Summary}')

    # Missing Figure 3.1
    # First, let's remove the figure from its current place
    figure_block = r"""\begin{figure}[H]
\centering
\includegraphics[width=0.95\textwidth]{1.png}
\caption{Kemet High-Level System Architecture}
\label{fig:arch}
\end{figure}
"""
    content = content.replace(figure_block, '')
    
    # Now, insert it after the sentence
    target_sentence = r"The four microservices are as follows, as illustrated in Figure~\ref{fig:arch}."
    content = content.replace(target_sentence, target_sentence + '\n\n' + figure_block)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

rewrite_tables('main.tex')

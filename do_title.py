with open('main.tex', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix preamble
preamble_insert = r"""
% -- Custom Colors and Packages --
\usepackage[table]{xcolor}
\usepackage{underscore}
\definecolor{kemetblue}{RGB}{0, 105, 170}
\definecolor{kemetorange}{RGB}{235, 95, 0}
"""

if r"\definecolor{kemetblue}" not in content:
    content = content.replace(r"\usepackage{graphicx}", preamble_insert + r"\usepackage{graphicx}")

# Extract boundaries for titlepage
start_idx = content.find(r"\begin{titlepage}")
end_idx = content.find(r"\end{titlepage}") + len(r"\end{titlepage}")

if start_idx != -1 and end_idx != -1:
    old_title = content[start_idx:end_idx]
    
    new_title = r"""\begin{titlepage}
    \centering
    \begin{minipage}{0.2\textwidth}
        \includegraphics[width=\linewidth]{kfs.jpg}
    \end{minipage}
    \hfill
    \begin{minipage}{0.55\textwidth}
        \centering
        {\large \textbf{KAFR EL-SHEIKH UNIVERSITY}}\\[0.2cm]
        {\large \textbf{Faculty of Computers and Information}}\\[0.1cm]
        {\normalsize Department of Information Systems}
    \end{minipage}
    \hfill
    \begin{minipage}{0.2\textwidth}
        \includegraphics[width=\linewidth]{computer.jpg}
    \end{minipage}

    \vspace{0.8cm}
    \colorbox{kemetblue}{\makebox[\textwidth]{\textcolor{white}{\large \textbf{GRADUATION PROJECT BOOK}}}}
    \vspace{1cm}

    \includegraphics[width=6cm]{logo.png}
    \vspace{0.5cm}

    {\Huge \textbf{\textcolor{kemetblue}{KEMET}}}\\[0.5cm]
    {\Large \textbf{\textcolor{kemetorange}{An AI-Powered Tourism and Community Platform for Egypt}}}\\[0.3cm]
    {\normalsize \textbf{\textcolor{kemetblue}{Using Machine Learning and Large Language Models}}}\\[0.3cm]
    {\small Python | Django | FastAPI | React | RAG | MySQL}

    \vspace{0.8cm}
    \begin{table}[H]
        \centering
        \begin{tabular}{|c|c|}
            \hline
            \rowcolor{gray!10}
            \textbf{Academic Year} & \textbf{Project Domain} \\
            \textbf{2025 / 2026} & \textbf{Artificial Intelligence \& Information Systems} \\
            \hline
        \end{tabular}
    \end{table}

    \vspace{0.3cm}
    \begin{table}[H]
        \centering
        \renewcommand{\arraystretch}{1.3}
        \begin{tabularx}{0.9\textwidth}{|c|X|}
            \hline
            \rowcolor{kemetblue}
            \multicolumn{2}{|c|}{\textcolor{white}{\textbf{SUBMITTED BY}}} \\
            \hline
            \rowcolor{blue!5}
            \textbf{1} & \textbf{Ahmed Gamal Mohamed Golmosh} \\
            \hline
            \textbf{2} & \textbf{Abdelrahman Eltohamy Atef Lamouna} \\
            \hline
            \rowcolor{blue!5}
            \textbf{3} & \textbf{Bassem Fady Magdy Fahim} \\
            \hline
            \textbf{4} & \textbf{Ibrahim Anwar Ali Abdrabbo} \\
            \hline
            \rowcolor{blue!5}
            \textbf{5} & \textbf{Maryam Mohamed Rashed Mohamed} \\
            \hline
            \textbf{6} & \textbf{Mostafa Ahmed Elsayed Eltresy} \\
            \hline
            \multicolumn{2}{|c|}{\cellcolor{gray!10} \textbf{SUPERVISED BY}} \\
            \multicolumn{2}{|c|}{\cellcolor{gray!10} \textbf{\textcolor{red!80!black}{Dr. Moatasem Draz}}} \\
            \hline
        \end{tabularx}
    \end{table}
    \vfill
\end{titlepage}"""
    
    content = content.replace(old_title, new_title)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(content)

print("Replacement done")

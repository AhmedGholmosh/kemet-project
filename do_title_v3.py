with open('main.tex', 'r', encoding='utf-8') as f:
    content = f.read()

# Make sure preamble has colors
if r"\definecolor{tabledarkblue}" not in content:
    content = content.replace(r"\definecolor{kemetorange}{RGB}{235, 95, 0}", r"\definecolor{kemetorange}{RGB}{235, 95, 0}" + "\n" + r"\definecolor{tabledarkblue}{RGB}{14, 38, 74}")

# Extract boundaries for titlepage
start_idx = content.find(r"\begin{titlepage}")
end_idx = content.find(r"\end{titlepage}") + len(r"\end{titlepage}")

if start_idx != -1 and end_idx != -1:
    old_title = content[start_idx:end_idx]
    
    new_title = r"""\begin{titlepage}
    \centering
    \vspace*{-1cm}
    
    \begin{minipage}{0.18\textwidth}
        \includegraphics[width=\linewidth]{kfs.png}
    \end{minipage}
    \hfill
    \begin{minipage}{0.6\textwidth}
        \centering
        {\large \textbf{KAFR EL-SHEIKH UNIVERSITY}}\\[0.1cm]
        {\large \textbf{Faculty of Computers and Information}}\\[0.1cm]
        {\normalsize Department of Information Systems}
    \end{minipage}
    \hfill
    \begin{minipage}{0.18\textwidth}
        \includegraphics[width=\linewidth]{computer.jpg}
    \end{minipage}

    \vspace{0.3cm}
    \colorbox{kemetblue}{\makebox[\textwidth]{\textcolor{white}{\large \textbf{GRADUATION PROJECT BOOK}}}}
    \vspace{0.3cm}

    \includegraphics[width=4.5cm]{logo.png} 
    \vspace{0.3cm}

    {\Huge \textbf{\textcolor{kemetblue}{KEMET}}}\\[0.2cm]
    {\Large \textbf{\textcolor{kemetorange}{An AI-Powered Tourism and Community Platform for Egypt}}}\\[0.2cm]
    {\normalsize \textbf{\textcolor{kemetblue}{Using Machine Learning and Large Language Models}}}\\[0.2cm]
    {\footnotesize Python | Django | FastAPI | React | RAG | MySQL}

    \vspace{0.4cm}
    \begin{table}[H]
        \centering
        \renewcommand{\arraystretch}{1.1}
        \begin{tabular}{|c|c|}
            \hline
            \rowcolor{gray!10}
            \textbf{Academic Year} & \textbf{Project Domain} \\
            \textbf{2025 / 2026} & \textbf{Artificial Intelligence \& Information Systems} \\
            \hline
        \end{tabular}
    \end{table}

    \vspace{0.2cm}
    \begin{table}[H]
        \centering
        \renewcommand{\arraystretch}{1.15}
        \begin{tabularx}{0.9\textwidth}{|c|X|}
            \hline
            \rowcolor{tabledarkblue}
            \multicolumn{2}{|c|}{\textcolor{white}{\textbf{SUBMITTED BY}}} \\
            \hline
            \cellcolor{tabledarkblue}\textcolor{white}{\textbf{1}} & \textbf{Ahmed Gamal Mohamed Golmosh} \\
            \hline
            \cellcolor{tabledarkblue}\textcolor{white}{\textbf{2}} & \textbf{Abdelrahman Eltohamy Atef Lamouna} \\
            \hline
            \cellcolor{tabledarkblue}\textcolor{white}{\textbf{3}} & \textbf{Bassem Fady Magdy Fahim} \\
            \hline
            \cellcolor{tabledarkblue}\textcolor{white}{\textbf{4}} & \textbf{Ibrahim Anwar Ali Abdrabbo} \\
            \hline
            \cellcolor{tabledarkblue}\textcolor{white}{\textbf{5}} & \textbf{Maryam Mohamed Rashed Mohamed} \\
            \hline
            \cellcolor{tabledarkblue}\textcolor{white}{\textbf{6}} & \textbf{Mostafa Ahmed Elsayed Eltresy} \\
            \hline
            \multicolumn{2}{|c|}{\cellcolor{gray!5} \textbf{\small SUPERVISED BY}} \\
            \multicolumn{2}{|c|}{\cellcolor{gray!5} \textbf{\large \textcolor{red!70!black}{Dr. Moatasem Draz}}} \\
            \hline
        \end{tabularx}
    \end{table}
    \vfill
\end{titlepage}"""
    
    content = content.replace(old_title, new_title)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(content)

print("Replacement done")

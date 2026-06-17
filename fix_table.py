import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

old_table = r"""\begin{tabularx}{\textwidth}{|l|X|l|}
\hline
\textbf{Variable Group} & \textbf{Parameters} & \textbf{Purpose} \\
\hline
Database Connectivity & DB\_HOST, DB\_PORT, DB\_NAME, DB\_USER & Orchestrates MySQL connection \\
\hline
Security & SECRET\_KEY, CORS\_ALLOWED\_ORIGINS & Cryptographic signing and browser security \\
\hline
Caching Layer & REDIS\_HOST, REDIS\_PORT, REDIS\_DB & Connects to ephemeral storage \\
\hline
External Services & EMAIL\_HOST\_USER, EMAIL\_HOST\_PASSWORD & SMTP relay for OTP delivery \\
\hline
AI Configuration & MINIMAX\_API\_KEY, FAISS\_INDEX\_PATH & LLM access and Vector Store routing \\
\hline
\end{tabularx}"""

new_table = r"""\begin{tabularx}{\textwidth}{|c| >{\hsize=1.4\hsize}X | >{\hsize=0.6\hsize}X |}
\hline
\textbf{Variable Group} & \textbf{Parameters} & \textbf{Purpose} \\
\hline
Database Connectivity & DB\_HOST, DB\_PORT, DB\_NAME, DB\_USER & Orchestrates MySQL connection \\
\hline
Security & SECRET\_KEY, CORS\_ALLOWED\_ORIGINS & Cryptographic signing and browser security \\
\hline
Caching Layer & REDIS\_HOST, REDIS\_PORT, REDIS\_DB & Connects to ephemeral storage \\
\hline
External Services & EMAIL\_HOST\_USER, EMAIL\_HOST\_PASSWORD & SMTP relay for OTP delivery \\
\hline
AI Configuration & MINIMAX\_API\_KEY, FAISS\_INDEX\_PATH & LLM access and Vector Store routing \\
\hline
\end{tabularx}"""

text = text.replace(old_table, new_table)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Done replacing table")

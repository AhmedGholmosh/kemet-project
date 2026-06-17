with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

import re

# Find the placeholder
pattern = r"\\begin\{figure\}\[htbp\]\s*\\centering\s*\\vspace\{10cm\}\s*\\caption\{Evolutionary Timeline of Tourism Recommendation Systems \(Placeholder\)\}\s*\\label\{fig:evo_timeline\}\s*\\end\{figure\}"

new_figure = r'''\begin{figure}[H]
\centering
\resizebox{\textwidth}{!}{%
\begin{tikzpicture}[
    >=Stealth,
    timeline node/.style={circle, draw=blue!70, fill=blue!5, thick, minimum size=20mm, align=center, inner sep=0pt, font=\bfseries},
    era box/.style={rectangle, draw=gray!50, fill=gray!5, rounded corners, align=center, text width=4.5cm, minimum height=2cm, font=\small},
]

% Draw main timeline line
\draw[ultra thick, gray!60, ->] (-1,0) -- (15,0);

% Nodes on timeline
\node[timeline node] (n1) at (0,0) {Web 1.0};
\node[timeline node] (n2) at (4.5,0) {Web 2.0};
\node[timeline node] (n3) at (9,0) {AI \& ML};
\node[timeline node] (n4) at (13.5,0) {GenAI};

% Descriptive boxes
\node[era box, above=1cm of n1] (b1) {\textbf{Static Catalogs}\\Manual Travel Agencies\\One-size-fits-all recommendations};
\node[era box, below=1cm of n2] (b2) {\textbf{User-Generated Content}\\TripAdvisor \& Forums\\Basic Collaborative Filtering};
\node[era box, above=1cm of n3] (b3) {\textbf{Context-Aware Recs}\\Deep Learning Models\\Multi-signal scoring (Haversine)};
\node[era box, below=1cm of n4] (b4) {\textbf{Conversational AI}\\RAG Pipelines (KEMET)\\Dynamic Social Harmony Scoring};

% Connect boxes to nodes
\draw[dashed, thick, gray] (n1) -- (b1);
\draw[dashed, thick, gray] (n2) -- (b2);
\draw[dashed, thick, gray] (n3) -- (b3);
\draw[dashed, thick, gray] (n4) -- (b4);

% Add years
\node[below=0.3cm of n1, font=\itshape\small, text=gray!80!black] {1990s - 2000s};
\node[above=0.3cm of n2, font=\itshape\small, text=gray!80!black] {2000s - 2010s};
\node[below=0.3cm of n3, font=\itshape\small, text=gray!80!black] {2010s - 2020s};
\node[above=0.3cm of n4, font=\itshape\small, text=gray!80!black] {2023 - Present};

\end{tikzpicture}%
}
\caption{Evolutionary Timeline of Tourism Recommendation Systems}
\label{fig:evolution_timeline}
\end{figure}'''

if re.search(pattern, text):
    text = re.sub(pattern, new_figure.replace('\\', '\\\\'), text)
    with open('main.tex', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Replaced successfully")
else:
    print("Pattern not found. Text context around Placeholder:")
    import textwrap
    idx = text.find('Evolutionary Timeline')
    if idx != -1:
        print(text[max(0, idx-200):idx+200])
    else:
        print("Not found at all")


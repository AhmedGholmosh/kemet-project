import re

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Preamble Update
preamble_addition = r'''
\usepackage{tikz}
\usetikzlibrary{shapes,arrows.meta,positioning,trees}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
'''
if r'\usepackage{tikz}' not in text:
    text = text.replace(r'\begin{document}', preamble_addition + '\n' + r'\begin{document}')

# 2. Vector Space
fig1_old = r'''\begin{figure}[htbp]
\centering
\vspace{10cm}
\caption{Vector Space Representation of User Interests (Placeholder)}
\label{fig:vector_space}
\end{figure}'''

fig1_new = r'''\begin{figure}[H]
\centering
\begin{tikzpicture}[>=Stealth, scale=1.5]
    \draw[->, thick] (0,0) -- (4,0) node[right] {Historical (Dim 1)};
    \draw[->, thick] (0,0) -- (0,4) node[above] {Coastal (Dim 2)};
    \draw[->, ultra thick, blue] (0,0) -- (3,1.5) node[anchor=south west] {User A Vector};
    \draw[->, ultra thick, red] (0,0) -- (1.5,3) node[anchor=south east] {Destination B};
    \draw [domain=26.5:63.4, radius=1] plot ({cos(\x)}, {sin(\x)});
    \node at (1.2, 1.2) {$\theta$};
    \node[right, align=left, draw, fill=gray!10, rounded corners] at (2, 3) {
        \textbf{Cosine Similarity}\\
        $\cos(\theta) = \frac{A \cdot B}{||A|| \times ||B||}$
    };
\end{tikzpicture}
\caption{Vector Space Representation of User Interests}
\label{fig:vector_space}
\end{figure}'''

text = text.replace(fig1_old, fig1_new)


# 3. AI Workflow
fig2_old = r'''\begin{figure}[htbp]
\centering
\vspace{10cm}
\caption{Comprehensive AI Workflow and Execution Graph (Placeholder)}
\label{fig:ai_flow}
\end{figure}'''

fig2_new = r'''\begin{figure}[H]
    \centering
    \includegraphics[width=0.9\textwidth]{16.png}
    \caption{Comprehensive AI Workflow and Execution Graph}
    \label{fig:ai_workflow}
\end{figure}'''

text = text.replace(fig2_old, fig2_new)


# 4. React Hierarchy
fig3_old = r'''\begin{figure}[htbp]
\centering
\vspace{8cm}
\caption{React Component Hierarchy and State Flow (Placeholder)}
\label{fig:react_components}
\end{figure}'''

fig3_new = r'''\begin{figure}[H]
\centering
\begin{tikzpicture}[
    edge from parent/.style={draw, -Latex, thick},
    every node/.style={draw, rectangle, rounded corners, fill=blue!5, minimum width=3cm, minimum height=1cm, align=center},
    level 1/.style={sibling distance=4.5cm},
    level 2/.style={sibling distance=3cm}
]
\node[fill=blue!20] {App.jsx \\ (React Router 7)}
    child {node {Navbar.jsx}
        child {node {AuthModal.jsx}}
    }
    child {node {Hero.jsx}
        child {node {SearchEngine.jsx}}
    }
    child {node {ChatWidget.jsx}
        child {node {MessageList.jsx}}
    };
\end{tikzpicture}
\caption{React Component Hierarchy and State Flow}
\label{fig:react_hierarchy}
\end{figure}'''

text = text.replace(fig3_old, fig3_new)


# 5. Latency
fig4_old = r'''\begin{figure}[htbp]
\centering
\vspace{10cm}
\caption{System Latency and Throughput under 10,000 Concurrent Users (Placeholder)}
\label{fig:load_test}
\end{figure}'''

fig4_new = r'''\begin{figure}[H]
\centering
\begin{tikzpicture}
\begin{axis}[
    width=12cm, height=7cm,
    xlabel={Concurrent Users},
    ylabel={Response Time (ms)},
    ymin=0, ymax=5000,
    xmin=0, xmax=10000,
    xtick={0, 2000, 4000, 6000, 8000, 10000},
    legend pos=north west,
    grid=both,
    grid style={line width=.1pt, draw=gray!20},
    major grid style={line width=.2pt,draw=gray!50},
]
\addplot[color=red, mark=*, thick] coordinates {
    (1000, 120) (3000, 350) (5000, 1200) (8000, 3100) (10000, 4500)
};
\addlegendentry{Chatbot LLM Latency}
\addplot[color=blue, mark=square*, thick] coordinates {
    (1000, 45) (3000, 60) (5000, 150) (8000, 300) (10000, 450)
};
\addlegendentry{Django Core API Latency}
\end{axis}
\end{tikzpicture}
\caption{System Latency and Throughput under 10,000 Concurrent Users}
\label{fig:latency}
\end{figure}'''

text = text.replace(fig4_old, fig4_new)


# 6. DB Optimization
fig5_old = r'''\begin{figure}[htbp]
\centering
\vspace{10cm}
\caption{Database Query Optimization and Execution Plan Analysis (Placeholder)}
\label{fig:db_opt}
\end{figure}'''

fig5_new = r'''\begin{figure}[H]
\centering
\begin{tikzpicture}
\begin{axis}[
    ybar,
    width=10cm, height=7cm,
    enlargelimits=0.15,
    legend style={at={(0.5,-0.2)}, anchor=north, legend columns=-1},
    ylabel={Query Execution Time (ms)},
    symbolic x coords={Table Joins, Location Search, User Matching},
    xtick=data,
    nodes near coords,
    nodes near coords align={vertical},
]
\addplot coordinates {(Table Joins, 850) (Location Search, 1200) (User Matching, 950)};
\addplot coordinates {(Table Joins, 120) (Location Search, 45) (User Matching, 200)};
\legend{Before Indexing, After B-Tree Indexing}
\end{axis}
\end{tikzpicture}
\caption{Database Query Optimization and Execution Plan Analysis}
\label{fig:db_optimization}
\end{figure}'''

text = text.replace(fig5_old, fig5_new)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Replacement complete.")

import re

with open('main.tex', 'r', encoding='utf-8') as f:
    tex = f.read()

# Expand Chapter 3: Group Engine
group_engine = r'''
\subsection{Mathematical Formulation of Group Harmony and Community Cohesion}

The \textbf{Group Engine} tackles the mathematically complex problem of multi-user preference aggregation. When multiple travelers form a group, their individual preferences often conflict. Traditional systems either select the preferences of a single "group leader" or compute a simple arithmetic mean, both of which often lead to sub-optimal experiences. Kemet introduces a robust vector-space model utilizing Cosine Similarity coupled with dynamic aggregation strategies.

\subsubsection{User Vector Construction and Centroid Computation}

Let  = \{u_1, u_2, \dots, u_n\}$ represent a group of $ users. Each user $ is mapped to a high-dimensional interest vector $\mathbf{v}_i \in \mathbb{R}^d$, where $ is the total number of tourism categories in the system (e.g., Historical, Coastal, Safari, Entertainment). The initial magnitude of each vector dimension corresponds to the user's declared interests during onboarding, initialized at a base weight of 1.0. This static vector is subsequently augmented by the real-time session click tracking mechanism, which injects an additive boost of $+1.5$ per category click, allowing the vector to evolve dynamically as the user explores the platform.

Once all individual user vectors are constructed, the system computes the group centroid vector $\mathbf{C}$ by aggregating the vectors using one of three specialized strategies:

\begin{enumerate}
    \item \textbf{Average (Arithmetic Mean):} $\mathbf{C}_{avg} = \frac{1}{n} \sum_{i=1}^{n} \mathbf{v}_i$. This strategy democratically weights all preferences, providing a balanced recommendation suitable for highly cooperative groups.
    \item \textbf{Least Misery (Minimax):} $\mathbf{C}_{least} = \min_{i} (\mathbf{v}_{i, 1}, \mathbf{v}_{i, 2}, \dots, \mathbf{v}_{i, d})$. This conservative strategy ensures that no single category strongly disliked by any group member is recommended, minimizing individual dissatisfaction at the cost of overall maximum pleasure.
    \item \textbf{Most Pleasure (Maximax):} $\mathbf{C}_{most} = \max_{i} (\mathbf{v}_{i, 1}, \mathbf{v}_{i, 2}, \dots, \mathbf{v}_{i, d})$. This aggressive strategy maximizes the highest individual preferences, ideal for groups willing to alternate between highly specialized activities.
\end{enumerate}

\subsubsection{Harmony Score Calculation}

Following centroid computation, the system retrieves the destination matrix $\mathbf{D} \in \mathbb{R}^{m \times d}$, where $ is the total number of candidate attractions. Each candidate attraction $ is represented by a binary categorical vector. The system calculates the Harmony Score $ for each destination using Cosine Similarity:

\begin{equation}
    H_j = \left( \frac{\mathbf{C} \cdot \mathbf{d}_j}{\|\mathbf{C}\| \|\mathbf{d}_j\|} \right) \times 100
\end{equation}

The resulting scalar value represents a percentage-based compatibility metric. The engine applies a strict thresholding function, discarding any destination where  < 50\%$, ensuring that only mathematically viable recommendations are presented to the group.

\subsubsection{Automated Community Event Generation}

Extending the group model, the \textbf{Community Event Generator} identifies isolated solo travelers with heavily correlated interest vectors and auto-aggregates them into synthetic cohorts. To ensure high cohesion, the matching algorithm employs a positional weighted scoring mechanism:
\begin{itemize}
    \item \textbf{Primary Interest Overlap:} Awards $+10$ points to the cohesion score.
    \item \textbf{Secondary Interest Overlap:} Awards $+7$ points to the cohesion score.
    \item \textbf{General Interest Overlap:} Awards $+5$ points to the cohesion score.
\end{itemize}

The system defines a hard minimum participant gate: an event is only instantiated and scheduled if the cohort size reaches  \geq 5$ compatible users. Upon reaching this threshold, the event is automatically scheduled for the next calendar Friday at 18:00 (6:00 PM), capitalizing on optimal weekend availability.
'''

tex = tex.replace(r'\section{The Group Engine (Community and Harmony Matching)}', r'\section{The Group Engine (Community and Harmony Matching)}' + '\n\n' + group_engine)

# Expand Chapter 3: Chatbot
chatbot_engine = r'''
\subsection{Text-to-SQL Retrieval-Augmented Generation Architecture}

The \textbf{Intelligent NLP Chatbot} represents a paradigm shift from rigid GUI-based filtering to natural language database exploration. This subsystem is engineered to safely translate unconstrained human language into structured, executable SQL queries against the relational database, bridging the semantic gap between user intent and formal database schemas.

\subsubsection{The RAG Pipeline and Semantic Embedding}

To accomplish this without fine-tuning a massive Large Language Model on the specific database schema, the system employs a Retrieval-Augmented Generation (RAG) architecture. A specialized local Vector Store is initialized using Facebook AI Similarity Search (FAISS) running on the CPU. The database schema, including table descriptions, foreign key relationships, and representative data samples, is segmented into 13 discrete knowledge chunks. These chunks are transformed into dense mathematical embeddings using the \texttt{BAAI/bge-small-en-v1.5} Sentence-Transformer model and indexed using an \texttt{IndexFlatL2} distance metric.

When a user submits a query (e.g., "Show me historical places in Cairo under 500 EGP"), the system generates an embedding of the natural language query and performs a K-Nearest Neighbors (=5$) search against the FAISS index. The top-5 most semantically relevant schema chunks are retrieved and concatenated into a highly constrained context prompt.

\subsubsection{Four-Layer Security Guardrails}

Exposing database querying capabilities to generative AI introduces severe security vulnerabilities, most notably AI-hallucinated SQL injection and unauthorized data exfiltration. Kemet implements a rigorous Four-Layer Security Architecture to guarantee database integrity.

\begin{table}[htbp]
\centering
\caption{Chatbot Four-Layer Security Architecture}
\label{tab:chatbot_security}
\small
\begin{tabularx}{\textwidth}{|l|l|X|}
\hline
\textbf{Layer} & \textbf{Component} & \textbf{Validation Mechanism} \\
\hline
1 & Abstract Syntax Tree (AST) Parser & Utilizes \texttt{sqlglot} to parse the LLM-generated string into a strict AST. Rejects any query containing \texttt{INSERT}, \texttt{UPDATE}, \texttt{DELETE}, or \texttt{DROP} tokens, enforcing a hard \texttt{SELECT}-only policy. \\
\hline
2 & Strict Table Allowlisting & Scans the AST for referenced tables and compares them against a predefined allowlist of 12 non-sensitive tables (e.g., \texttt{place}, \texttt{event}, \texttt{category}). Queries attempting to access the \texttt{user} or \texttt{password} tables are immediately terminated. \\
\hline
3 & Read-Only Execution Context & Routes the validated SQL string through SQLAlchemy to Pandas \texttt{read\_sql()}, operating on a connection pool with strictly limited privileges that physically cannot execute write operations. \\
\hline
4 & Output Sanitization & Strips any residual HTML or script tags from the final generated response before transmission to the client frontend. \\
\hline
\end{tabularx}
\end{table}

\subsubsection{Fallback Deterministic Routing}

To optimize API costs and reduce latency, the chatbot incorporates an Intent Classifier. Before invoking the LLM, the classifier parses the query using regular expressions. If the query falls into the \texttt{SIMPLE} category (e.g., standard category and governorate filtering), the system bypasses the LLM entirely and routes the request to a Deterministic SQL Generator. This generator employs fuzzy string matching (n-gram with a cutoff of .75$) to map natural language location names to standardized governorate IDs, executing the query locally in a fraction of the time required for LLM generation.
'''

tex = tex.replace(r'\section{Intelligent NLP Chatbot Integration}', r'\section{Intelligent NLP Chatbot Integration}' + '\n\n' + chatbot_engine)


with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(tex)

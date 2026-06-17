with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace(
    r"Let  = \{u\_1, u\_2, \dots, u\_n\}$ represent a group of $ users. Each user $ is mapped to a high-dimensional interest vector $\mathbf{v}\_i \in \mathbb{R}^d$, where $ is the total number of tourism categories in the system",
    r"Let  = \{u\_1, u\_2, \dots, u\_n\}$ represent a group of $ users. Each user $ is mapped to a high-dimensional interest vector $\mathbf{v}\_i \in \mathbb{R}^d$, where $ is the total number of tourism categories in the system"
)

text = text.replace(
    r"Following centroid computation, the system retrieves the destination matrix $\mathbf{D} \in \mathbb{R}^{m \times d}$, where $ is the total number of candidate attractions. Each candidate attraction $ is represented by a binary categorical vector. The system calculates the Harmony Score $ for each destination using Cosine Similarity:",
    r"Following centroid computation, the system retrieves the destination matrix $\mathbf{D} \in \mathbb{R}^{m \times d}$, where $ is the total number of candidate attractions. Each candidate attraction $ is represented by a binary categorical vector. The system calculates the Harmony Score $ for each destination using Cosine Similarity:"
)

text = text.replace(
    r"The resulting scalar value represents a percentage-based compatibility metric. The engine applies a strict thresholding function, discarding any destination where  < 50\%$, ensuring that only mathematically viable recommendations are presented to the group.",
    r"The resulting scalar value represents a percentage-based compatibility metric. The engine applies a strict thresholding function, discarding any destination where  < 50\%$, ensuring that only mathematically viable recommendations are presented to the group."
)

text = text.replace(
    r"The system defines a hard minimum participant gate: an event is only instantiated and scheduled if the cohort size reaches  \geq 5 compatible users. Upon reaching this threshold, the event is automatically scheduled for the next calendar Friday at 18:00 (6:00 PM), capitalizing on optimal weekend availability.",
    r"The system defines a hard minimum participant gate: an event is only instantiated and scheduled if the cohort size reaches  \geq 5$ compatible users. Upon reaching this threshold, the event is automatically scheduled for the next calendar Friday at 18:00 (6:00 PM), capitalizing on optimal weekend availability."
)

text = text.replace(
    r'When a user submits a query (e.g., "Show me historical places in Cairo under 500 EGP"), the system generates an embedding of the natural language query and performs a K-Nearest Neighbors (=5$) search against the FAISS index. The top-5 most semantically relevant schema chunks are retrieved and concatenated into a highly constrained context prompt.',
    r'When a user submits a query (e.g., "Show me historical places in Cairo under 500 EGP"), the system generates an embedding of the natural language query and performs a K-Nearest Neighbors (=5$) search against the FAISS index. The top-5 most semantically relevant schema chunks are retrieved and concatenated into a highly constrained context prompt.'
)

text = text.replace(
    r"from (N)$ to effectively (1)$ in interpreted Python execution time",
    r"from $\mathcal{O}(N)$ to effectively $\mathcal{O}(1)$ in interpreted Python execution time"
)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("done specific replace")

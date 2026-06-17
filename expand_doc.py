import re

with open('main.tex', 'r', encoding='utf-8') as f:
    tex = f.read()

# 1. Expand Chapter 3 Architecture with API Endpoints
api_endpoints = r'''
\subsection{API Lifecycle and Endpoint Documentation}

To orchestrate the communication between the frontend client and the backend microservices, a comprehensive suite of RESTful Application Programming Interface (API) endpoints was developed. These endpoints are logically grouped by their hosting microservice and functional domain. Table~\ref{tab:api_django_auth} through Table~\ref{tab:api_chatbot} detail the precise methods, routes, and authentication requirements for each endpoint.

\begin{table}[htbp]
\centering
\caption{Django Core API: Authentication and User Management}
\label{tab:api_django_auth}
\small
\begin{tabularx}{\textwidth}{|c|l|X|c|}
\hline
\textbf{Method} & \textbf{Endpoint} & \textbf{Description} & \textbf{Auth} \\
\hline
POST & /auth/signup/ & Registers a new user and initiates OTP flow & None \\
\hline
POST & /auth/verify-otp/ & Verifies Redis-backed OTP and commits user & None \\
\hline
GET & /auth/categories/ & Retrieves system interest categories & None \\
\hline
POST & /auth/interests/ & Saves user declared interests & JWT \\
\hline
GET & /auth/nationalities/ & Retrieves available nationalities & None \\
\hline
POST & /auth/signin/ & Authenticates user and issues JWT tokens & None \\
\hline
POST & /auth/token/refresh/ & Issues new access token via refresh token & JWT \\
\hline
POST & /auth/forgot-password/ & Initiates password reset OTP flow & None \\
\hline
POST & /auth/reset-password/ & Sets new user password securely & None \\
\hline
\end{tabularx}
\end{table}

\begin{table}[htbp]
\centering
\caption{Django Core API: Profile and Explore Domains}
\label{tab:api_django_profile}
\small
\begin{tabularx}{\textwidth}{|c|l|X|c|}
\hline
\textbf{Method} & \textbf{Endpoint} & \textbf{Description} & \textbf{Auth} \\
\hline
GET/PUT & /profile/ & Retrieves or updates user profile data & JWT \\
\hline
GET/POST & /profile/favorites/ & Manages user favorite places and events & JWT \\
\hline
GET/POST & /profile/wishlist/ & Manages user future travel wishlist & JWT \\
\hline
GET & /explore/search/ & Executes multi-criteria search queries & None \\
\hline
GET & /explore/places/<id>/ & Retrieves comprehensive place details & None \\
\hline
GET & /explore/events/<id>/ & Retrieves comprehensive event details & None \\
\hline
\end{tabularx}
\end{table}

\begin{table}[htbp]
\centering
\caption{FastAPI AI Engine and Chatbot Services}
\label{tab:api_chatbot}
\small
\begin{tabularx}{\textwidth}{|c|l|X|c|}
\hline
\textbf{Method} & \textbf{Endpoint} & \textbf{Description} & \textbf{Auth} \\
\hline
GET & /api/solo & Generates personalized recommendations & JWT \\
\hline
POST & /api/track & Records real-time session category clicks & JWT \\
\hline
POST & /api/group & Computes group Cosine Similarity harmony & JWT \\
\hline
GET & /api/community-events & Retrieves generated community events & JWT \\
\hline
POST & /api/chat (Port 8002) & Executes NLP Text-to-SQL RAG pipeline & None \\
\hline
\end{tabularx}
\end{table}

The separation of these endpoints across distinct ports (8000 for Django, 8001 for AI, 8002 for Chatbot) enforces the Service-Oriented Architecture described previously, ensuring that compute-intensive recommendation requests do not block standard data retrieval operations.
'''

tex = tex.replace(r'\subsection{Three-Tier Middleware Authorization}', api_endpoints + '\n\n' + r'\subsection{Three-Tier Middleware Authorization}')

# 2. Expand Setup and Environment Variables (Deployment Architecture)
deployment_details = r'''
\subsection{Deployment Architecture and Environment Configuration}

The transition from a theoretical model to a functional software system requires rigorous environment configuration. The Kemet platform employs environment-variable-based configuration management to ensure security credentials and network topology details remain isolated from the source code. The primary environment configuration, loaded at runtime by both Django and FastAPI services, includes database connection parameters, Redis cache locations, Cross-Origin Resource Sharing (CORS) origins, and the critical JSON Web Token symmetric signing key.

\begin{table}[htbp]
\centering
\caption{System Environment Configuration Variables}
\label{tab:env_vars}
\small
\begin{tabularx}{\textwidth}{|l|X|l|}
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
\end{tabularx}
\end{table}

The deployment topology relies on Uvicorn as the Asynchronous Server Gateway Interface (ASGI) server for the FastAPI components, while Django utilizes standard Web Server Gateway Interface (WSGI) execution. This hybrid execution model maximizes throughput where asynchronous I/O is required (such as LLM network calls) while maintaining robust synchronous processing for relational database transactions.
'''

tex = tex.replace(r'\section{High-Level System Architecture}', r'\section{High-Level System Architecture}' + '\n\n' + deployment_details)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(tex)

with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

# Fix the missing variables / corruptions
replacements = [
    ("group of $ users. Each user $ is mapped", "group of $ users. Each user $ is mapped"),
    ("where $ is the total number of tourism categories", "where $ is the total number of tourism categories"),
    ("where $ is the total number of candidate attractions. Each candidate attraction $ is represented", "where $ is the total number of candidate attractions. Each candidate attraction $ is represented"),
    ("Harmony Score $ for each destination", "Harmony Score $ for each destination"),
    ("where  < 50\\%$", r"where  < 50\%$"),
    ("where  < 50\%$", r"where  < 50\%$"),
    ("reaches  \geq 5 compatible users", r"reaches  \geq 5$ compatible users"),
    ("K-Nearest Neighbors (=5$)", r"K-Nearest Neighbors (=5$)"),
    ("threshold of >0.75$)", r"threshold of $>0.75$)"),
    ("distance threshold of >0.75)", r"distance threshold of $>0.75$)"),
    ("distance threshold of >0.75", r"distance threshold of $>0.75$"),
    (".75$)", ".75)"),
    ("LLM net-work calls$\OT1/ztmcm/m/n/12 )\OML/ztmcm/m/it/12 whilemaintainingrobust", "LLM network calls) while maintaining robust"),
    ("LLM network calls$) while", "LLM network calls) while")
]

for old, new in replacements:
    text = text.replace(old, new)

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("Done")

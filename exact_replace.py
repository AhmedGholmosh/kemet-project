with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace("a group of $ users", "a group of $n$ users")
text = text.replace("Each user $ is mapped", "Each user $i$ is mapped")
text = text.replace("where $ is the total number of tourism categories", "where $d$ is the total number of tourism categories")
text = text.replace("where $ is the total number of candidate attractions", "where $m$ is the total number of candidate attractions")
text = text.replace("Each candidate attraction $ is represented", "Each candidate attraction $j$ is represented")
text = text.replace("Harmony Score $ for each", "Harmony Score $H_j$ for each")
text = text.replace(r"where  < 50\%$", r"where $H_j < 50\%$")
text = text.replace(r"reaches $N \geq 5$$ compatible", r"reaches $N \geq 5$ compatible")
text = text.replace("Neighbors (=5$) search", "Neighbors ($k=5$) search")

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("done exact replace")

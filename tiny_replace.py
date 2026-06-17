with open('main.tex', 'r', encoding='utf-8') as f:
    text = f.read()

text = text.replace("a group of $ users", "a group of $ users")
text = text.replace("Each user $ is mapped", "Each user $ is mapped")
text = text.replace("where $ is the total number of tourism categories", "where $ is the total number of tourism categories")
text = text.replace("where $ is the total number of candidate attractions", "where $ is the total number of candidate attractions")
text = text.replace("Each candidate attraction $ is represented", "Each candidate attraction $ is represented")
text = text.replace("Harmony Score $ for each", "Harmony Score $ for each")
text = text.replace(r"where  < 50\%$", r"where  < 50\%$")
text = text.replace(r"reaches  \geq 5 compatible", r"reaches  \geq 5$ compatible")
text = text.replace("Neighbors (=5$) search", "Neighbors (=5$) search")

with open('main.tex', 'w', encoding='utf-8') as f:
    f.write(text)

print("done tiny replace")

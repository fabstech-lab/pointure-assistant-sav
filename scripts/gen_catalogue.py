"""Génère data/catalogue.json : 2 000 produits fictifs (déterministe)."""
import json, random, pathlib
random.seed(4528)
cats = {"Trail": (89, 169), "Running": (69, 149), "Ville": (59, 189), "Randonnée": (99, 229), "Enfant": (25, 59), "Sandales": (29, 89)}
adj = ["Aube", "Crête", "Brume", "Sillon", "Granit", "Écume", "Lisière", "Zénith", "Mistral", "Orage", "Falaise", "Sentier"]
mat = ["mesh respirant", "cuir pleine fleur", "toile recyclée", "nubuck", "textile déperlant", "daim"]
col = ["noir", "blanc cassé", "bleu nuit", "vert sauge", "sable", "rouge brique", "gris anthracite"]
out = []
for i in range(2000):
    c = random.choice(list(cats)); lo, hi = cats[c]
    out.append({"ref": f"PT-{c[:3].upper()}-{i:04d}", "nom": f"{c} {random.choice(adj)}",                 "prix": round(random.uniform(lo, hi)) - 0.01, "couleur": random.choice(col),
                "stock": random.randint(0, 120),
                "description": f"{random.choice(mat).capitalize()}, semelle {random.choice(['amortie', 'crantée', 'souple', 'antidérapante'])}."})
pathlib.Path("data/catalogue.json").write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in out), encoding="utf-8")
print(len(out), "produits")

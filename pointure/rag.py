"""RAG de Pointure : la doc découpée en morceaux, rangée dans Chroma (embeddings locaux multilingues)."""
import pathlib
import chromadb
from fastembed import TextEmbedding

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = "intfloat/multilingual-e5-large"  # e5 : préfixes « query: » / « passage: »
_emb = None


def embed(texts, prefix="passage: "):
    global _emb
    if _emb is None:
        _emb = TextEmbedding(MODEL)
    return [v.tolist() for v in _emb.embed([prefix + t for t in texts])]


def collection():
    client = chromadb.PersistentClient(path=str(ROOT / ".chroma"))
    return client.get_or_create_collection("docs_e5", metadata={"hnsw:space": "cosine"})


def chunks():
    """Un morceau = une phrase ou un paragraphe d'une page de doc ou d'avis, préfixé du titre de la page."""
    for folder in ("docs", "avis"):
        for f in sorted((ROOT / "data" / folder).glob("*.md")):
            lines = f.read_text(encoding="utf-8").splitlines()
            titre = lines[0].lstrip("# ").strip()
            for i, l in enumerate(x.strip() for x in lines[1:]):
                if l:
                    yield f"{folder}/{f.stem}#{i}", f"{titre} : {l}", {"source": f"{folder}/{f.name}", "titre": titre}


def index():
    col = collection()
    ids, docs, metas = zip(*chunks())
    col.upsert(ids=list(ids), documents=list(docs), metadatas=list(metas), embeddings=embed(docs))
    return len(ids)


def search(question, k=5):
    col = collection()
    r = col.query(query_embeddings=embed([question], "query: "), n_results=k)
    return [{"source": m["source"], "texte": d, "similarite": round(1 - dist, 3)}
            for d, m, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0])]


if __name__ == "__main__":
    print(index(), "morceaux indexés")

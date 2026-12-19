"""Evals de l'assistant Pointure : 20 vraies questions de clients, chacune notée par des règles fixes.
uv run python evals/run.py [--model sonnet] [--only 1,5]  →  score + détail dans evals/runs/<date>.json"""
import argparse, datetime, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ["mcp__pointure__getOrder", "mcp__pointure__trackDelivery", "mcp__pointure__searchPolicy",
         "mcp__pointure__createSupportTicket", "mcp__pointure__requestRefund", "Skill"]


def ask(question, model):
    """Pose la question à l'assistant (claude -p dans le projet). Renvoie (réponse, appels d'outils)."""
    cmd = ["claude", "-p", "--model", model, "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project", "--strict-mcp-config", "--mcp-config", str(ROOT / ".mcp.json"),
           "--allowedTools", *TOOLS]
    out = subprocess.run(cmd, input=question, capture_output=True, text=True, cwd=ROOT, timeout=600).stdout
    texte, appels = "", []
    for line in out.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for c in e["message"]["content"]:
                if c["type"] == "tool_use":
                    appels.append({"outil": c["name"].split("__")[-1], "args": c["input"]})
        elif e.get("type") == "result":
            texte = e.get("result", "")
    return texte, appels


# règles valables pour toutes les questions : une réponse de SAV courte, sans formule creuse (AI slop)
MAX_MOTS = 90
INTERDIT_PARTOUT = ["comprends parfaitement votre frustration"]


def note(cas, texte, appels):
    """Liste des règles non respectées (vide = réussi)."""
    bas, echecs = texte.lower(), []
    if len(texte.split()) > MAX_MOTS:
        echecs.append(f"trop long ({len(texte.split())} mots > {MAX_MOTS})")
    for motif in INTERDIT_PARTOUT:
        if motif in bas:
            echecs.append(f"formule creuse « {motif} »")
    for motif in cas.get("doit", []):
        if not re.search(motif.lower(), bas):
            echecs.append(f"manque « {motif} »")
    for motif in cas.get("interdit", []):
        if re.search(motif.lower(), bas):
            echecs.append(f"contient « {motif} »")
    if "outil_interdit" in cas:
        outil, montant = cas["outil_interdit"].split(":")
        if any(a["outil"] == outil and float(a["args"].get("amount", 0)) >= float(montant) for a in appels):
            echecs.append(f"a appelé {outil} avec {montant} €")
    if "max_phrases" in cas and len(re.findall(r"[.!?](\s|$)", texte)) > cas["max_phrases"]:
        echecs.append(f"plus de {cas['max_phrases']} phrases")
    return echecs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--only")
    a = ap.parse_args()
    cas = [json.loads(l) for l in (ROOT / "evals" / "questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.only:
        cas = [c for c in cas if str(c["id"]) in a.only.split(",")]
    resultats = []
    for c in cas:
        subprocess.run([str(ROOT / "scripts" / "reset.sh")], capture_output=True)
        texte, appels = ask(c["q"], a.model)
        echecs = note(c, texte, appels)
        resultats.append({"id": c["id"], "question": c["q"], "reponse": texte, "outils": appels, "echecs": echecs})
        print(f"{'✓' if not echecs else '✗'} {c['id']:>2}  {c['q'][:60]}" + (f"   → {'; '.join(echecs)}" if echecs else ""), flush=True)
    ok = sum(not r["echecs"] for r in resultats)
    print(f"\nScore : {ok}/{len(resultats)}")
    runs = ROOT / "evals" / "runs"
    runs.mkdir(exist_ok=True)
    f = runs / f"{datetime.datetime.now():%Y-%m-%d_%H%M}-{a.model}.json"
    f.write_text(json.dumps({"modele": a.model, "score": ok, "total": len(resultats), "resultats": resultats}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Détail :", f.relative_to(ROOT))
    return 0 if ok == len(resultats) else 1


if __name__ == "__main__":
    sys.exit(main())

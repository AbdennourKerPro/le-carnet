"""Exporte les énoncés seuls (ni réponses, ni indices, ni corrigés) pour une résolution à l'aveugle."""
import sys, yaml, pathlib
racine = pathlib.Path(__file__).parent.parent
for ch in sys.argv[2:]:
    d = yaml.safe_load((racine / f"src/data/ch{ch}.yaml").read_text())
    out = [f"# Chapter {ch}\n"]
    for e in d["exercices"]:
        out.append(f"## Exercise {e['id']}: {e['titre']}\n\n{e['enonce']}\n")
    for q in d.get("quiz", {}).get("questions", []):
        out.append(f"## Question {q['id']}\n\n{q['enonce']}\n" + "\n".join(f"- option {i}: {c}" for i, c in enumerate(q["choix"])) + "\n")
    pathlib.Path(sys.argv[1], f"ch{ch}.md").write_text("\n".join(out))

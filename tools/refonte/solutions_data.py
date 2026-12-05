"""Données du menu Solutions et des pages métier.

- solutions.json : objectifs, partenaires, hub /solutions/, page Générer des leads,
  et les métiers dont la page n'est pas encore sur le gabarit (metiers_existants).
- metiers/<slug>.json : un fichier par métier sur le gabarit. Ajouter un métier =
  ajouter un fichier : il entre seul dans le menu, le hub et le pied de page (clé ordre)
  et remplace l'entrée de metiers_existants qui a le même slug.
"""
import glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


SOL = _load(os.path.join(HERE, "solutions.json"))
METIERS = {}
for _p in sorted(glob.glob(os.path.join(HERE, "metiers", "*.json"))):
    _d = _load(_p)
    METIERS[_d["slug"]] = _d


def menu_metiers():
    """Métiers du menu, dans l'ordre : (slug, libellé, sous-libellé, phrase « moment »)."""
    rows = {m["slug"]: m for m in SOL["metiers_existants"]}
    rows.update(METIERS)
    out = sorted(rows.values(), key=lambda m: m["ordre"])
    return [(m["slug"], m["libelle"], m["sous_libelle"], m.get("moment", "")) for m in out]


def a_valider():
    """Fichiers dont les textes attendent une relecture."""
    out = []
    if SOL.get("statut") == "a-valider":
        out.append("solutions.json")
    out += [f"metiers/{s}.json" for s, d in METIERS.items() if d.get("statut") == "a-valider"]
    return out

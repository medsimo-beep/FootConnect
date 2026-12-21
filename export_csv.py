"""
Exporte les données publiques de FootConnect (Supabase) vers un fichier CSV.
Lecture seule : ne modifie rien dans Supabase.

Lancement : python export_csv.py   (Python 3.11 ou plus)
"""
import csv
import tomllib
from datetime import datetime
from pathlib import Path

from supabase import create_client

ROOT = Path(__file__).resolve().parent
COLUMNS = (
    "record_type,id,user_id,target_id,clip_id,name,role,kind,city,position,pos,club,age,"
    "author_name,title,link,video_url,level,looking,style,exp,content,created_at"
).split(",")
# table -> colonnes qui identifient une ligne (tri stable pour la pagination)
# "connections" est absente : sa règle de sécurité exige un utilisateur connecté.
TABLES = {
    "profiles": ["id"],
    "clips": ["id"],
    "likes": ["user_id", "clip_id"],
    "listings": ["id"],
    "chat_messages": ["id"],
}
PAGE = 500


def fetch_all(sb, table, keys):
    start = 0
    while True:
        query = sb.table(table).select("*")
        for key in keys:
            query = query.order(key)
        rows = query.range(start, start + PAGE - 1).execute().data
        if not rows:
            return
        yield from rows
        start += len(rows)


def safe(value):
    # Empêche Excel d'exécuter comme formule un texte saisi par un utilisateur
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def main():
    secrets = tomllib.loads((ROOT / ".streamlit" / "secrets.toml").read_text(encoding="utf-8"))
    sb = create_client(secrets["SUPABASE_URL"], secrets["SUPABASE_KEY"])

    rows = []
    for table, keys in TABLES.items():
        found = [{**row, "record_type": table} for row in fetch_all(sb, table, keys)]
        print(f"{table} : {len(found)} ligne(s)")
        rows.extend(found)

    folder = ROOT / "exports"
    folder.mkdir(exist_ok=True)
    # Les exports contiennent de vraies données : Git doit les ignorer
    (folder / ".gitignore").write_text("*\n", encoding="utf-8")

    path = folder / f"footconnect_export_{datetime.now():%Y-%m-%d_%H%M%S}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows({k: safe(v) for k, v in row.items()} for row in rows)
    print(f"Export terminé : {path}")


if __name__ == "__main__":
    main()

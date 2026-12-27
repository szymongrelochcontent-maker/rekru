#!/usr/bin/env python3
"""prywatnosc.py <profil.json> [katalog_pluginu] - przed commitem: czy dane kandydata nie trafiły do pluginu."""
import json, os, sys

def secrets(p):
    vals = [p.get(k, "") for k in ("imie_nazwisko", "email", "telefon", "linkedin", "folder")]
    vals += p.get("imie_nazwisko", "").split() + [p.get("tracker", {}).get("id", "")]
    for f in p.get("fakty", []):
        vals += [f.get("firma", "")] + [x.get("tekst", "") for x in f.get("punkty", [])]
    return {v.strip().lower() for v in vals if v and len(v.strip()) >= 4}

def scan(profile, root):
    s = secrets(json.load(open(profile, encoding="utf-8"))); hits = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for n in files:
            path = os.path.join(base, n)
            text = (n + "\n" + open(path, encoding="utf-8", errors="ignore").read()).lower()
            hits += [(os.path.relpath(path, root), v) for v in s if v in text]
    return hits

if __name__ == "__main__":
    h = scan(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), ".."))
    print("\n".join(f"{f}: {v}" for f, v in h) or "czysto"); sys.exit(bool(h))

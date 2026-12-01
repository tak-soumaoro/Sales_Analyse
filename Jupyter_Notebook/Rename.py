import fitz
import re
from pathlib import Path

dossier = Path(r"C:\Data_Analyst\PDF_VIREX")

def nettoyer_nom(nom):
    nom = re.sub(r'[\\/:*?"<>|]', '', nom)
    nom = nom.replace("FZE", "").replace("LTD", "").strip()
    return nom

for fichier in Path(dossier).glob("*.pdf"):
    try:
        doc = fitz.open(fichier)

        texte = ""
        for page in doc:
            texte += page.get_text()

        doc.close()

        # Devise + montant
        devise = None
        montant = None

        m = re.search(r'(USD|EUR|GBP)\s+([\d\s]+,\d{2})', texte)
        if m:
            devise = m.group(1)
            montant = m.group(2).strip()

        # Date
        date = None
        d = re.search(r'DATE\s*:?\s*(\d{2})/(\d{2})/(\d{4})', texte)
        if d:
            jj, mm, aaaa = d.groups()
            date = f"{jj}{mm}{aaaa[-2:]}"

        # Donneur d'ordre
        donneur = None
        bo = re.search(r'b/o\s+([A-Z0-9\s&.,/-]+)', texte, re.IGNORECASE)
        if bo:
            donneur = bo.group(1).strip()

            donneur = re.sub(r'[\r\n].*', '', donneur)
            donneur = donneur.split('FZE')[0].strip()
            donneur = donneur.split('LIMITED')[0].strip()

            mots = donneur.split()
            if len(mots) > 0:
                donneur = mots[0]

        if devise and montant and date and donneur:

            nouveau_nom = f"{devise} {montant} {date} {nettoyer_nom(donneur)}.pdf"

            nouveau_fichier = fichier.parent / nouveau_nom

            compteur = 1
            while nouveau_fichier.exists():
                nouveau_fichier = fichier.parent / f"{devise} {montant} {date} {nettoyer_nom(donneur)}_{compteur}.pdf"
                compteur += 1

            fichier.rename(nouveau_fichier)

            print(f"OK  : {fichier.name}")
            print(f" ==> {nouveau_fichier.name}")

        else:
            print(f"ERREUR : informations introuvables dans {fichier.name}")

    except Exception as e:
        print(f"Erreur sur {fichier.name} : {e}")

print("Traitement terminé.")
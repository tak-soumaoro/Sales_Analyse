import pymupdf
import pandas as pd
import re
from pathlib import Path

DOSSIER = Path(r"C:\Data_Analyst\PDF_VIREX")

# Recherche du fichier Excel contenant "vir"
excel_files = list(DOSSIER.glob("*vir*.xlsx"))

if not excel_files:
    raise Exception("Aucun fichier Excel contenant 'vir' trouvé")

FICHIER_EXCEL = excel_files[0]

print(f"Excel trouvé : {FICHIER_EXCEL.name}")

# ==========================================
# INDEXATION DES PDF
# ==========================================

pdf_data = {}

for pdf in DOSSIER.glob("*.pdf"):

    try:

        doc = pymupdf.open(pdf)

        texte = ""

        for page in doc:
            texte += page.get_text()

        doc.close()

        refs = re.findall(
            r'K01INFT[A-Z0-9]+',
            texte,
            flags=re.IGNORECASE
        )

        montant = None
        devise = None

        m = re.search(
            r'(USD|EUR|GBP)\s+([\d\s]+,\d{2})',
            texte
        )

        if m:
            devise = m.group(1)
            montant = m.group(2).strip()

        for ref in refs:

            pdf_data[ref.upper()] = {
                "montant": montant,
                "devise": devise
            }

    except Exception as e:

        print(f"Erreur PDF : {pdf.name} -> {e}")

# ==========================================
# LECTURE EXCEL
# ==========================================

df = pd.read_excel(
    FICHIER_EXCEL,
    engine="openpyxl"
)

# nettoyage des noms de colonnes

df.columns = [str(c).strip() for c in df.columns]

colonnes_requises = {
    "Référence avis",
    "Montant Devise",
    "Devise",
}
colonnes_manquantes = colonnes_requises.difference(df.columns)

if colonnes_manquantes:
    raise ValueError(
        "Colonnes requises absentes du fichier Excel : "
        f"{', '.join(sorted(colonnes_manquantes))}. "
        f"Colonnes trouvées : {', '.join(df.columns)}"
    )

df["Devise"] = df["Devise"].astype("object")

# ==========================================
# MISE A JOUR
# ==========================================

for idx, row in df.iterrows():

    reference = str(
        row["Référence avis"]
    ).strip().upper()

    if reference in pdf_data:

        data = pdf_data[reference]

        for colonne, cle in (
            ("Montant Devise", "montant"),
            ("Devise", "devise"),
        ):
            valeur_actuelle = df.at[idx, colonne]
            if (
                data[cle] is not None
                and (
                    pd.isna(valeur_actuelle)
                    or not str(valeur_actuelle).strip()
                )
            ):
                valeur = data[cle]
                if colonne == "Montant Devise":
                    valeur = float(
                        re.sub(r"\s+", "", valeur).replace(",", ".")
                    )
                df.at[idx, colonne] = valeur

        print(
            f"{reference} -> "
            f"{data['montant']} "
            f"{data['devise']}"
        )

# ==========================================
# SAUVEGARDE
# ==========================================

sortie = DOSSIER / (
    FICHIER_EXCEL.stem + "_MAJ.xlsx"
)

df.to_excel(
    sortie,
    index=False,
    engine="openpyxl"
)

print()
print("Fichier créé :")
print(sortie)
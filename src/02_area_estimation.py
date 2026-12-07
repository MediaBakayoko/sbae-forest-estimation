"""
02_area_estimation.py - Estimation de superficie corrigee (methode Olofsson et al. 2014,
standard FAO/GFOI/REDD+) a partir de l'echantillon SBAE : compare la "carte" (ESA WorldCover
2021) a la "reference" (Dynamic World 2021, produit independant).

Reference : Olofsson, P. et al. (2014). "Good practices for estimating area and assessing
accuracy of land change." Remote Sensing of Environment, 148, 42-57.

Sortie : reports/area_estimation_olofsson.csv, reports/figures/area_comparison.png,
         reports/accuracy_metrics.txt
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
IN_PATH = os.path.join(BASE, "data", "processed", "sample_points_sw_civ.csv")
REPORT_DIR = os.path.join(BASE, "reports")
FIG_DIR = os.path.join(REPORT_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# Superficie totale de la zone d'etude (Sud-Ouest CIV, ~7.8-6.5 lon x 5.3-6.5 lat)
# calculee a partir du rectangle de la grille d'echantillonnage (approx, en ha)
ZONE_BOUNDS = [-7.8, 5.3, -6.5, 6.5]
LAT_MOY = (ZONE_BOUNDS[1] + ZONE_BOUNDS[3]) / 2
KM_PAR_DEG_LON = 111.32 * np.cos(np.radians(LAT_MOY))
KM_PAR_DEG_LAT = 111.32
LARGEUR_KM = (ZONE_BOUNDS[2] - ZONE_BOUNDS[0]) * KM_PAR_DEG_LON
HAUTEUR_KM = (ZONE_BOUNDS[3] - ZONE_BOUNDS[1]) * KM_PAR_DEG_LAT
SURFACE_TOTALE_HA = LARGEUR_KM * HAUTEUR_KM * 100  # km2 -> ha


def run():
    df = pd.read_csv(IN_PATH)
    print(f"{len(df)} points, surface totale zone d'etude ~ {SURFACE_TOTALE_HA:,.0f} ha")

    # Superficie cartographiee par classe (WorldCover = "carte" a valider), proportionnelle
    # au nombre de points tombant dans chaque classe sur la grille systematique
    n_total = len(df)
    prop_carte = df["carte_wc"].value_counts(normalize=True)
    superficie_carte_ha = prop_carte * SURFACE_TOTALE_HA
    classes = sorted(set(df["carte_wc"]) | set(df["reference_dw"]))

    # Wi = proportion de la surface cartographiee affectee a chaque strate (classe carte)
    Wi = prop_carte.reindex(classes).fillna(0)
    ni_dot = df["carte_wc"].value_counts().reindex(classes).fillna(0)

    mat_confusion = pd.crosstab(df["carte_wc"], df["reference_dw"]).reindex(
        index=classes, columns=classes, fill_value=0)

    # pij pondere par strate (Olofsson eq. 1-4)
    pij = mat_confusion.div(mat_confusion.sum(axis=1).replace(0, np.nan), axis=0)
    pij = pij.mul(Wi, axis=0).fillna(0)

    prop_reference = pij.sum(axis=0)  # proportion "vraie" par classe

    def variance_classe(classe_j):
        total = 0.0
        for strate_i in classes:
            wi = Wi[strate_i]
            ni = ni_dot[strate_i]
            if ni <= 1 or wi == 0:
                continue
            pij_brut = mat_confusion.loc[strate_i, classe_j] / ni if ni > 0 else 0
            total += (wi ** 2 * pij_brut * (1 - pij_brut)) / (ni - 1)
        return total

    resultats = pd.DataFrame({"classe": classes})
    resultats["proportion_reference"] = resultats["classe"].map(prop_reference)
    resultats["variance"] = resultats["classe"].apply(variance_classe)
    resultats["erreur_standard"] = np.sqrt(resultats["variance"])
    resultats["superficie_reference_ha"] = resultats["proportion_reference"] * SURFACE_TOTALE_HA
    resultats["IC95_marge_ha"] = 1.96 * resultats["erreur_standard"] * SURFACE_TOTALE_HA
    resultats["superficie_carte_ha"] = resultats["classe"].map(superficie_carte_ha).fillna(0)
    resultats["ecart_ha"] = resultats["superficie_reference_ha"] - resultats["superficie_carte_ha"]
    resultats["ecart_pct"] = 100 * resultats["ecart_ha"] / resultats["superficie_carte_ha"].replace(0, np.nan)

    print(resultats.round(1).to_string(index=False))
    resultats.to_csv(os.path.join(REPORT_DIR, "area_estimation_olofsson.csv"), index=False)

    # Exactitude globale, producteur, utilisateur
    exactitude_globale = np.trace(pij.values) / pij.values.sum()
    exactitude_utilisateur = pd.Series(
        np.diag(mat_confusion.values) / mat_confusion.sum(axis=1).replace(0, np.nan).values,
        index=classes)
    exactitude_producteur = pd.Series(np.diag(pij.values) / prop_reference.values, index=classes)

    with open(os.path.join(REPORT_DIR, "accuracy_metrics.txt"), "w", encoding="utf-8") as f:
        f.write(f"Zone d'etude : Sud-Ouest Cote d'Ivoire (Tai-Soubre-Guiglo)\n")
        f.write(f"Surface totale estimee : {SURFACE_TOTALE_HA:,.0f} ha\n")
        f.write(f"Points d'echantillonnage valides : {n_total}\n\n")
        f.write(f"Exactitude globale (ponderee) : {exactitude_globale*100:.1f}%\n\n")
        f.write("Exactitude utilisateur (fiabilite carte par classe) :\n")
        f.write(exactitude_utilisateur.mul(100).round(1).to_string())
        f.write("\n\nExactitude producteur (capacite a retrouver la reference) :\n")
        f.write(exactitude_producteur.mul(100).round(1).to_string())

    print(f"\nExactitude globale : {exactitude_globale*100:.1f}%")

    # Visualisation
    fig, ax = plt.subplots(figsize=(9, 6))
    x = np.arange(len(resultats))
    width = 0.35
    ax.bar(x - width/2, resultats["superficie_carte_ha"], width, label="Carte (WorldCover 2021)", color="steelblue")
    ax.bar(x + width/2, resultats["superficie_reference_ha"], width, label="Reference corrigee (SBAE, methode Olofsson)", color="darkorange")
    ax.errorbar(x + width/2, resultats["superficie_reference_ha"], yerr=resultats["IC95_marge_ha"],
                fmt="none", ecolor="black", capsize=4)
    ax.set_xticks(x)
    ax.set_xticklabels(resultats["classe"], rotation=20)
    ax.set_ylabel("Superficie (ha)")
    ax.set_title("Superficie par classe. Carte brute vs estimation SBAE corrigee\nSud-Ouest Cote d'Ivoire, 2021 (IC95% sur la reference)")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "area_comparison.png"), dpi=180)
    plt.close()

    return resultats


if __name__ == "__main__":
    run()

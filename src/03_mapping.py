"""
03_mapping.py - Cartographie de la zone d'etude : points d'echantillonnage colores par classe
de reference, et carte de la perte forestiere Hansen 2001-2025 (fond Sentinel/ESA WorldCover).

Sortie : reports/maps/sample_points_map.png, reports/maps/forest_loss_map.png
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
IN_PATH = os.path.join(BASE, "data", "processed", "sample_points_sw_civ.csv")
MAP_DIR = os.path.join(BASE, "reports", "maps")
os.makedirs(MAP_DIR, exist_ok=True)

COLORS = {"Foret": "darkgreen", "Agriculture": "orange", "Vegetation_non_forestiere": "yellowgreen",
          "Eau": "blue", "Autre": "grey"}


def run():
    df = pd.read_csv(IN_PATH)

    fig, ax = plt.subplots(figsize=(10, 10))
    for classe, color in COLORS.items():
        sub = df[df["reference_dw"] == classe]
        if len(sub) > 0:
            ax.scatter(sub["lon"], sub["lat"], c=color, s=8, label=f"{classe} (n={len(sub)})", alpha=0.7)
    ax.set_title("Points d'echantillonnage SBAE. Classe de reference (Dynamic World 2021)\nSud-Ouest Cote d'Ivoire (Tai-Soubre-Guiglo)")
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
    ax.legend(loc="lower right", fontsize=8)
    ax.set_aspect("equal")
    plt.tight_layout()
    plt.savefig(os.path.join(MAP_DIR, "sample_points_map.png"), dpi=180)
    plt.close()

    fig, ax = plt.subplots(figsize=(10, 10))
    perte = df[df["perte_foret_2001_2025"] == 1]
    intact = df[df["perte_foret_2001_2025"] == 0]
    ax.scatter(intact["lon"], intact["lat"], c="darkgreen", s=6, alpha=0.4, label=f"Pas de perte detectee (n={len(intact)})")
    ax.scatter(perte["lon"], perte["lat"], c="red", s=12, alpha=0.8, label=f"Perte forestiere 2001-2025 (n={len(perte)})")
    taux = 100 * len(perte) / len(df)
    ax.set_title(f"Perte forestiere Hansen GFC (2001-2025). Sud-Ouest Cote d'Ivoire\nTaux observe sur l'echantillon : {taux:.1f}%")
    ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
    ax.legend(loc="lower right", fontsize=9)
    ax.set_aspect("equal")
    plt.tight_layout()
    plt.savefig(os.path.join(MAP_DIR, "forest_loss_map.png"), dpi=180)
    plt.close()

    print(f"Cartes sauvegardees dans {MAP_DIR}")
    return df


if __name__ == "__main__":
    run()

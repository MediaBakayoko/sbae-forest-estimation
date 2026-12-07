"""
01_sample_points.py - Genere un echantillon systematique de points sur le Sud-Ouest de la
Cote d'Ivoire (zone Tai-Soubre-Guiglo, mosaique foret/cacao sous pression de deforestation) et
extrait, pour chaque point : la classe ESA WorldCover 2021 ("carte" a valider), la classe
Dynamic World 2021 (produit de reference independant), le couvert arbore 2000 et l'annee de
perte forestiere Hansen Global Forest Change (v1.13, 2001-2025).

Necessite un compte Google Earth Engine authentifie (projet GEE : voir variable GEE_PROJECT).

Sortie : data/processed/sample_points_sw_civ.csv
"""
import os
import numpy as np
import pandas as pd
import ee

GEE_PROJECT = "ornate-serenity-509219-d5"
BASE = os.path.join(os.path.dirname(__file__), "..")
OUT_DIR = os.path.join(BASE, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)

# Zone d'etude : Sud-Ouest Cote d'Ivoire (Tai, Soubre, Guiglo) - mosaique foret dense / agroforesterie
# cacaoyere / savane, zone prioritaire de suivi deforestation (EUDR, REDD+)
ZONE_BOUNDS = [-7.8, 5.3, -6.5, 6.5]  # lon_min, lat_min, lon_max, lat_max
GRID_STEP_DEG = 0.03  # grille systematique ~3.3 km, SBAE standard
SAMPLE_SCALE_M = 100

WC_LEGEND = {10: "Foret", 20: "Arbustive", 30: "Herbacee", 40: "Culture", 50: "Bati",
             60: "Sol_nu", 70: "Neige_glace", 80: "Eau", 90: "Zone_humide", 95: "Mangrove",
             100: "Mousse_lichen"}
DW_LEGEND = {0: "Eau", 1: "Arbres", 2: "Herbe", 3: "Vegetation_inondee", 4: "Culture",
             5: "Arbustive", 6: "Bati", 7: "Sol_nu", 8: "Neige_glace"}

# Schema harmonise commun pour comparer WorldCover (carte) et Dynamic World (reference)
WC_HARMONISE = {10: "Foret", 20: "Vegetation_non_forestiere", 30: "Vegetation_non_forestiere",
                40: "Agriculture", 50: "Autre", 60: "Autre", 70: "Autre", 80: "Eau",
                90: "Eau", 95: "Foret", 100: "Vegetation_non_forestiere"}
DW_HARMONISE = {0: "Eau", 1: "Foret", 2: "Vegetation_non_forestiere", 3: "Vegetation_non_forestiere",
                4: "Agriculture", 5: "Vegetation_non_forestiere", 6: "Autre", 7: "Autre", 8: "Autre"}


def run():
    ee.Initialize(project=GEE_PROJECT)

    lon_min, lat_min, lon_max, lat_max = ZONE_BOUNDS
    zone = ee.Geometry.Rectangle(ZONE_BOUNDS)

    wc = ee.Image("ESA/WorldCover/v200/2021").select("Map").clip(zone).rename("wc_class")
    dw = (ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1")
          .filterDate("2021-01-01", "2021-12-31").filterBounds(zone)
          .select("label").mode().clip(zone).rename("dw_label"))

    hansen = ee.Image("UMD/hansen/global_forest_change_2025_v1_13")
    treecover2000 = hansen.select("treecover2000").clip(zone)
    # IMPORTANT : lossyear est masque la ou il n'y a pas eu de perte - unmask(0) est
    # indispensable, sinon sampleRegions() exclut silencieusement tous les points sans perte
    # et biaise completement l'echantillon vers 100% de deforestation (piege rencontre et corrige).
    lossyear = hansen.select("lossyear").clip(zone).unmask(0)

    combined = wc.addBands(dw).addBands(treecover2000).addBands(lossyear)

    lons = np.arange(lon_min, lon_max, GRID_STEP_DEG)
    lats = np.arange(lat_min, lat_max, GRID_STEP_DEG)
    grid_coords = [[lon, lat] for lon in lons for lat in lats]
    print(f"Grille theorique : {len(grid_coords)} points")

    grid_fc = ee.FeatureCollection([ee.Feature(ee.Geometry.Point(c)) for c in grid_coords])
    sampled = combined.sampleRegions(collection=grid_fc, scale=SAMPLE_SCALE_M, geometries=True)
    features = sampled.getInfo()["features"]
    print(f"Points valides extraits : {len(features)}")

    rows = []
    for f in features:
        p = f["properties"]
        coords = f["geometry"]["coordinates"]
        rows.append({
            "lon": coords[0], "lat": coords[1], "wc_class": p.get("wc_class"),
            "dw_label": p.get("dw_label"), "treecover2000": p.get("treecover2000"),
            "lossyear": p.get("lossyear"),
        })
    df = pd.DataFrame(rows).dropna(subset=["wc_class", "dw_label"])
    df["perte_foret_2001_2025"] = (df["lossyear"] > 0).astype(int)
    df["carte_wc"] = df["wc_class"].map(WC_HARMONISE)
    df["reference_dw"] = df["dw_label"].map(DW_HARMONISE)
    df = df.dropna(subset=["carte_wc", "reference_dw"])

    print(f"Dataset final : {len(df)} points")
    print(f"Taux de perte forestiere observe (2001-2025) : {df['perte_foret_2001_2025'].mean()*100:.1f}%")
    print(pd.crosstab(df["carte_wc"], df["reference_dw"]))

    df.to_csv(os.path.join(OUT_DIR, "sample_points_sw_civ.csv"), index=False)
    return df


if __name__ == "__main__":
    run()

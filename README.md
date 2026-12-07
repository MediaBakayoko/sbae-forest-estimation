# SBAE - Estimation de superficie par echantillonnage : foret et deforestation en Cote d'Ivoire

## Problematique
Comment une estimation de superficie par echantillonnage (SBAE, methodologie standard
FAO/GFOI/REDD+) permet-elle de corriger les biais d'une carte d'occupation du sol issue de
classification satellite, et de quantifier la perte forestiere dans une zone agroforestiere
cacaoyere sous pression ?

## Zone d'etude
Sud-Ouest de la Cote d'Ivoire (Tai, Soubre, Guiglo) : mosaique de foret dense (Parc National de
Tai), d'agroforesterie cacaoyere et de savane degradee. Zone prioritaire de suivi pour la
conformite EUDR (reglement europeen anti-deforestation) et le reporting REDD+.

## Donnees
Toutes les donnees sont publiques, acces via Google Earth Engine (aucune inscription payante) :
- **ESA WorldCover v200 (2021)** : carte d'occupation du sol a 10m a valider.
- **Google Dynamic World V1 (2021)** : produit de classification independant utilise comme
  reference de comparaison (10m, mise a jour quasi temps reel).
- **UMD Hansen Global Forest Change v1.13 (2025)** : couvert arbore 2000 et annee de perte
  forestiere 2001-2025 (30m).
- Echantillonnage : grille systematique (~3,3 km, standard SBAE), 1 478 points valides sur
  1 804 theoriques.

## Objectifs
1. Estimer la superficie reelle par classe d'occupation du sol (methode Olofsson et al. 2014)
   et corriger le biais de la carte brute.
2. Quantifier la perte forestiere observee (2001-2025) sur l'echantillon.
3. Illustrer un biais connu : la confusion agroforesterie cacaoyere / foret dense dans les
   classifications automatiques (le cacao sous couvert arbore est souvent classe "foret").

## Methodologie
1. `src/01_sample_points.py` : genere la grille systematique et extrait, pour chaque point,
   la classe WorldCover, la classe Dynamic World, le couvert arbore 2000 et l'annee de perte
   Hansen (via Google Earth Engine).
2. `src/02_area_estimation.py` : calcule la matrice de confusion ponderee par strate et
   l'estimation de superficie corrigee avec intervalle de confiance a 95% (methode Olofsson
   et al. 2014, standard des rapports FAO/GFOI/REDD+).
3. `src/03_mapping.py` : cartographie les points d'echantillonnage par classe et la perte
   forestiere observee.

## Resultats cles
- **1 478 points** d'echantillonnage valides, exactitude globale WorldCover vs Dynamic World :
  **87,5%**.
- Ecart carte/reference le plus marque : la classe "Vegetation non forestiere" (savane,
  arbustive, herbacee) est sous-estimee de 88,5% par WorldCover par rapport a Dynamic World,
  et la classe "Foret" est surestimee de 10,8% - signal coherent avec la confusion connue
  agroforesterie cacaoyere / foret dense.
- **Taux de perte forestiere observe (2001-2025, Hansen GFC) : 26,8%** sur l'echantillon.
- Carte : le coeur du Parc National de Tai reste largement intact, tandis que les zones
  peripheriques (Nord, Est) montrent une perte forestiere massive et continue - pattern
  classique de pression agricole en couronne autour d'une aire protegee.

## Limites
- L'echantillon de reference utilise ici (Dynamic World) est lui-meme un produit de
  teledetection, pas une verite terrain issue d'interpretation visuelle experte (Collect Earth
  Online) ni de releves de terrain. C'est une validation croisee entre deux produits
  independants, methodologiquement utile mais moins rigoureuse qu'un echantillon de reference
  interprete manuellement point par point, qui serait l'etape suivante recommandee.
- La resolution de la grille (~3,3 km) est volontairement large pour un exercice reproductible
  rapidement ; un SBAE operationnel (rapport national REDD+) utiliserait un echantillon plus
  dense et stratifie selon le risque de deforestation.

## Reproductibilite
```bash
pip install -r requirements.txt
# necessite une authentification Google Earth Engine prealable (earthengine authenticate)
python src/01_sample_points.py
python src/02_area_estimation.py
python src/03_mapping.py
```

## Article complet
Voir [`ARTICLE.md`](ARTICLE.md).

## Auteur
Media Marcel Bakayoko - Expert geomatique / donnees geospatiales & agricoles / GeoAI / Suivi-Evaluation.

## Licence des donnees
ESA WorldCover (CC BY 4.0), Google Dynamic World (CC BY 4.0), Hansen Global Forest Change
(domaine public, University of Maryland / Google / USGS / NASA). Toutes accessibles via Google
Earth Engine sans restriction de redistribution des resultats agreges.

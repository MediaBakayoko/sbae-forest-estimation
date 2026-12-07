# Deforestation et agroforesterie cacaoyere : ce que revele un echantillonnage SBAE au Sud-Ouest de la Cote d'Ivoire

*Media Marcel Bakayoko - Expert geomatique / donnees geospatiales & agricoles / GeoAI / Suivi-Evaluation*

## Le probleme

Les cartes d'occupation du sol issues de classification satellite (ESA WorldCover, par exemple)
sont largement utilisees pour estimer les superficies forestieres, mais elles comportent des
biais systematiques - en particulier dans les zones d'agroforesterie cacaoyere, ou le cacao
cultive sous couvert arbore est frequemment confondu avec de la foret dense par les
classificateurs automatiques. La methodologie SBAE (Sampling-Based Area Estimation), standard
FAO/GFOI utilise pour les rapports REDD+, permet de corriger ce biais par echantillonnage
independant.

## La zone d'etude : Tai-Soubre-Guiglo

Cette zone du Sud-Ouest ivoirien concentre le Parc National de Tai (foret dense, patrimoine
UNESCO), des bassins de production cacaoyere majeurs, et une pression de deforestation
documentee de longue date. C'est precisement le type de zone ou la conformite au reglement
europeen anti-deforestation (EUDR) exige des donnees fiables de suivi du couvert forestier.

## Methode : comparer deux produits satellite independants

![Carte des points d'echantillonnage](reports/maps/sample_points_map.png)

Plutot que de se fier a une seule carte, j'ai genere une grille systematique de 1 804 points
(methode SBAE standard, maillage ~3,3 km) et extrait, pour chacun, deux classifications
independantes : **ESA WorldCover 2021** (la "carte" a valider) et **Google Dynamic World 2021**
(utilise comme reference de comparaison), ainsi que les donnees de perte forestiere **Hansen
Global Forest Change** (2001-2025). 1 478 points ont pu etre extraits avec succes via Google
Earth Engine.

## Un biais de pile technique rencontre et corrige

Premiere extraction : 100% des points semblaient avoir subi une perte forestiere - resultat
absurde. La cause : la bande "annee de perte" de Hansen est masquee (valeur nulle) la ou il n'y
a *pas* eu de perte, et la fonction d'echantillonnage de Google Earth Engine exclut par defaut
les points avec une bande masquee, biaisant completement l'echantillon vers les seuls pixels
ayant deja perdu leur foret. Corrige en forcant la valeur 0 explicite (`unmask(0)`) avant
l'extraction - une lecon utile pour quiconque travaille avec des bandes a donnees manquantes
structurelles sur Earth Engine.

## Resultats : la carte sous-estime la vegetation non forestiere, surestime la foret

![Comparaison des superficies](reports/figures/area_comparison.png)

L'estimation Olofsson (methode ponderee par strate, avec intervalle de confiance a 95%) donne :
- **Exactitude globale** : 87,5% entre WorldCover et Dynamic World.
- **Classe Foret** : surestimee de 10,8% par WorldCover par rapport a la reference.
- **Classe Vegetation non forestiere** (savane, arbustive, herbacee) : sous-estimee de 88,5% -
  l'ecart le plus marque, coherent avec le biais connu de confusion agroforesterie/foret dense
  dans les classificateurs automatiques.

Ce resultat illustre concretement pourquoi un rapport de superficie forestiere officiel ne
devrait jamais se fier a une seule carte sans validation par echantillonnage independant.

## Deforestation : 26,8% des points touches en 24 ans

![Carte de perte forestiere](reports/maps/forest_loss_map.png)

Sur l'echantillon de 1 478 points, 396 (26,8%) montrent une perte forestiere entre 2001 et
2025 selon les donnees Hansen. La carte revele un pattern tres net : le coeur du Parc National
de Tai reste largement preserve (points verts concentres au centre), tandis que les zones
peripheriques, en particulier au Nord et a l'Est de la zone d'etude, affichent une perte
massive et continue - signature classique d'une pression agricole croissant en couronne autour
d'une aire protegee.

## Recommandations

1. **Ne jamais utiliser une seule carte de classification pour un rapport de superficie
   officiel** (REDD+, EUDR, statistiques nationales) sans validation par echantillonnage
   independant - l'ecart de 88,5% observe ici sur la vegetation non forestiere serait
   suffisant pour fausser une estimation nationale.
2. **Renforcer le suivi dans les zones peripheriques des aires protegees**, ou la pression de
   deforestation est la plus marquee et la plus rapide a progresser.
3. **Distinguer explicitement l'agroforesterie cacaoyere de la foret naturelle** dans les
   futurs protocoles de classification destines au reporting EUDR - un simple indice de
   vegetation ne suffit pas, une approche par serie temporelle (phenologie) ou par donnees
   radar (structure du couvert) serait necessaire.

## Limites

- La reference utilisee (Dynamic World) est elle-meme un produit de teledetection, pas une
  verite terrain issue d'interpretation visuelle experte (type Collect Earth Online) ni de
  releves GPS de terrain. C'est une validation croisee entre deux produits independants,
  methodologiquement informative mais moins rigoureuse qu'un echantillon interprete
  manuellement - etape recommandee pour un rapport officiel.
- Le maillage de la grille (~3,3 km) est volontairement large pour un exercice reproductible
  rapidement ; un SBAE operationnel utiliserait un echantillon plus dense, stratifie selon le
  risque de deforestation.

---
*Sources : ESA WorldCover v200 (CC BY 4.0), Google Dynamic World V1 (CC BY 4.0), UMD Hansen
Global Forest Change v1.13 - toutes accessibles via Google Earth Engine.*

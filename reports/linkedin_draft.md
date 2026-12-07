# Post LinkedIn - brouillon en francais (a valider)

🌳 CE QUE 1 478 POINTS D'ECHANTILLONNAGE REVELENT SUR LA DEFORESTATION AU SUD-OUEST DE LA COTE D'IVOIRE

J'ai teste une methodologie SBAE (Sampling-Based Area Estimation), le standard FAO/GFOI utilise
pour les rapports REDD+ et la conformite EUDR, sur la zone Tai-Soubre-Guiglo : foret dense,
agroforesterie cacaoyere et pression de deforestation documentee.

🎯 Principe : ne jamais se fier a une seule carte satellite pour estimer une superficie
forestiere. J'ai compare deux classifications independantes (ESA WorldCover vs Google Dynamic
World) sur une grille systematique de 1 478 points, avec la methode Olofsson et al. (2014),
reference internationale pour corriger les biais de cartographie.

📊 Resultats cles :
• Exactitude globale entre les deux cartes : 87,5%
• Mais la classe "Vegetation non forestiere" (savane) est sous-estimee de 88,5% par la carte
  WorldCover - un signal coherent avec un biais connu : le cacao cultive sous couvert arbore est
  souvent classe comme "foret" par les algorithmes automatiques
• Perte forestiere observee (donnees Hansen, 2001-2025) : 26,8% des points de l'echantillon
• Le coeur du Parc National de Tai reste preserve, mais les zones peripheriques montrent une
  deforestation massive en couronne

💡 Implication concrete : un rapport officiel de superficie forestiere qui se fierait a une
seule carte de classification sans validation par echantillonnage independant prendrait un
risque d'erreur significatif - exactement le type de rigueur qu'exigent les nouvelles
obligations de tracabilite forestiere (EUDR) pour les filieres cacao.

💻 Code, methodologie complete (Google Earth Engine + Python) en open-source :
🔗 https://github.com/MediaBakayoko/sbae-forest-estimation

#GeoAI #Deforestation #EUDR #REDD #TeledetectionForestiere #GoogleEarthEngine #CoteDIvoire #Cacao #DataScience

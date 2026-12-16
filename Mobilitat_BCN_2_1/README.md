# Mobilitat BCN 2.1

## Execució
1. Descomprimeix el ZIP complet.
2. Instal·la Python 3.10 o superior si no el tens.
3. Obre un terminal a la carpeta i executa `python server.py` (Windows també `py server.py`). Espera que es carreguin els tres GTFS.
4. Obre http://localhost:8000 al navegador. Internet necessari per al mapa, geocodificació i ORS. Introdueix una clau ORS nova a Configuració; no està inclosa.

## Dades i limitacions
GTFS TMB, TBX i TBS aportats; actualitza els ZIP i reinicia el servidor quan caduquin. Horaris programats, no temps real. Cerca de connexions cronològica amb accés a parades fins a 900 m i transbordaments aproximats fins a 250 m; no inclou serveis per freqüència, restriccions específiques de transbordament ni geometries exactes GTFS. Distàncies de transport públic esquemàtiques. Tarifa editable, TRAM provisional; transbordaments de metro estimats. ORS opcional; sense clau, estimacions indirectes. Cotxe compartit local, no multiusuari real. No utilitzar com a navegador de viatge. Les dades d'adreces i coordenades es transmeten als serveis externs indicats a la web.

## Proves suggerides
Sants–Sagrada Família; intercanvi de punts; punt fora del municipi; data fora de vigència; clau ORS incorrecta; afegir conductor de prova; mostrar i ocultar carrils bici. Comprovar manualment els itineraris amb el planificador oficial TMB.

## Repartiment proposat (5 membres)
1. Interfície i accessibilitat. 2. Cartografia i límits. 3. Motor GTFS. 4. ORS i cotxe compartit. 5. Validació, documentació i demostració.

## Canvis 2.1
Mapa vectorial MapLibre GL JS 4.7.1 i OpenFreeMap (estil Liberty), sense clau cartogràfica. Controls de parades, límit, inclinació i escala. Es manté Nominatim per a cerques manuals i ORS per a rutes; endpoint ORS actualitzat a api.heigit.org, pendent de prova en directe. La clau s'introdueix a Configuració i dades, no es desa al projecte. Si falla ORS, es mostra una estimació indirecta i l'error quan està disponible. La cartografia i biblioteques externes necessiten Internet. Proves de sintaxi JS/Python fetes; cal validar el mapa i les peticions externes en un navegador amb Internet.

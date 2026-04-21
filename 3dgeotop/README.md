# 3dgeotop

Dit onderdeel van 3DToolboxNL converteert [GeoTOP (GTM)](https://basisregistratieondergrond.nl/inhoud-bro/registratieobjecten/modellen/geotop-gtm/) voxelmodeldata naar 3D Tiles point clouds voor visualisatie in Cesium.

> GeoTOP is een 3D-model dat de ondergrond tot 50 meter onder NAP weergeeft in voxels van 100 x 100 x 0,5 meter. Het model geeft informatie over de laagopbouw en de grondsoort (zand, grind, klei of veen) van de ondiepe ondergrond van Nederland.

Het model kan als zipbestand worden gedownload via het [BROloket](http://www.broloket.nl/) of [PDOK](http://www.pdok.nl/).

## gt2pc

`gt2pc.py` is een Python script dat GeoTOP CSV-bestanden converteert naar 3D Tiles point clouds geschikt voor Cesium.

### Principe van de conversie

Het script gebruikt [py3dtiles](https://github.com/Oslandia/py3dtiles) voor het construeren van de point cloud in 3D Tiles. Omdat py3dtiles niet direct met GeoTOP CSV-bestanden overweg kan, verwerkt `gt2pc.py` de data eerst met `ogr2ogr`:

- De juiste velden selecteren
- De meest waarschijnlijke lithoklasse omzetten naar een RGB-kleur via een lookup tabel (`lut.csv`)
- De lithoklasse omzetten naar een classificatiewaarde
- Een verticale overdrijving toepassen (standaard: 100x)
- Nodata-waarden uitsluiten (tenzij `--nodata` is opgegeven)

De kleurentabel (`lut.csv`) koppelt lithoklassen aan kleuren op basis van [TNO-documentatie](https://www.tno.nl/media/1688/productieblad_geotop_modellering.pdf), aangevuld met klassen 9 en 10 uit het DINO-portaal:

| Lithoklasse | Nummer | R | G | B |
|---|---|---|---|---|
| Antropogeen | 0 | 166 | 168 | 172 |
| Organisch materiaal (veen) | 1 | 148 | 65 | 63 |
| Klei | 2 | 46 | 162 | 64 |
| Kleiig zand, zandig klei en leem | 3 | 173 | 215 | 80 |
| Fijn zand | 5 | 231 | 231 | 28 |
| Middelgrof zand | 6 | 231 | 231 | 28 |
| Grof zand | 7 | 221 | 192 | 31 |
| Grind | 8 | 207 | 155 | 35 |
| Schelpen | 9 | 47 | 97 | 208 |
| Zand met onbekende korrelgrootte | 10 | 231 | 231 | 28 |

### Gebruik

```
python3 gt2pc.py [OPTIONS] file
```

| Argument | Beschrijving | Standaard |
|----------|-------------|---------|
| `file` | Het GeoTOP CSV-bestand om te converteren | *(verplicht)* |
| `-v`, `--verbose` | Uitgebreide uitvoer (kan zeer lang zijn) | uit |
| `--out OUT` | Uitvoermap voor 3D Tiles | `3dtiles` |
| `--nodata` | Nodata-waarden meenemen in de uitvoer | uit |
| `--multiplier N` | Z-as vermenigvuldigingsfactor (verticale overdrijving) | `100` |
| `--srs_in EPSG` | Ruimtelijk referentiesysteem van de bron | `28992` |
| `--srs_out EPSG` | Ruimtelijk referentiesysteem van de bestemming | `4978` |
| `--color_table PATH` | Pad naar een aangepaste kleurentabel | `/home/lut.csv` |
| `--clipsrc SRC` | Clippen op bounding box, WKT of datasource | geen |
| `--clipsrclayer LAYER` | Benoemde laag uit de clip-datasource | geen |

"Normaal gebruik" met standaard parameters is dan eenvoudig:

```bash
python3 gt2pc.py sample.csv
```

Dit geeft een `3dtiles` folder met daarin een point cloud met de volgende eigenschappen:

- Spatial reference system EPSG:4978 (geschikt voor Cesium)
- Verticale overdrijving: 100x
- Nodata-punten uitgesloten
- Kleuren toegekend volgens de standaard kleurentabel
- Intensity ingesteld op 1
- Classificatie ingesteld op lithoklasse + 100

Bij gebruik van een *bounding box* om te clippen is het correct gebruik van quotes belangrijk; bijvoorbeeld:

```bash
python3 gt2pc.py -v --clipsrc "57000 425000 58000 426000" sample.csv
```

## Het gebruik van Docker voor de conversie

Er is een Dockerfile beschikbaar die `gt2pc.py` samen met alle afhankelijkheden (GDAL, py3dtiles) verpakt.

### Het bouwen van de container

```bash
docker build -t 3dgeotop ./3dgeotop
```

### Het gebruik van de container

Indien het shell script `3dgeotop` is geplaatst op het zoekpad en uitvoerbaar is gemaakt:

```bash
3dgeotop python3 /usr/bin/gt2pc -v --clipsrc "57000 425000 58000 426000" sample.csv
```

Eventueel kan de container ook direct worden gebruikt met `docker run`:

```bash
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host -e PYTHONUNBUFFERED=0 3dgeotop python3 /usr/bin/gt2pc sample.csv
```

ogr/gdal en py3dtiles zijn beide beschikbaar in de container:

```bash
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host 3dgeotop ogrinfo sample.csv
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host 3dgeotop py3dtiles info ./3dtiles/r4.pnts
```

## Werken met meerdere kaartbladen

Point clouds gebaseerd op GeoTOP-data kunnen erg groot worden. Gebruik `--clipsrc` (en eventueel `--clipsrclayer`) om alleen het gewenste gebied uit te snijden.

Als het gewenste gebied meerdere GeoTOP-kaartbladen beslaat, zijn er twee aanpakken mogelijk:

- Eerst clippen en samenvoegen met `ogr2ogr`, dan converteren met `gt2pc.py`
- Per kaartblad clippen en converteren met `gt2pc.py`, dan de point clouds samenvoegen met `py3dtiles merge`

## Het gebruik van point clouds in Cesium

Cesium haalt zelf de juiste onderdelen op uit een point cloud. Het is dus niet nodig om een speciaal soort server in te richten. Het is voldoende om de `3dtiles` folder op een webserver te plaatsen en deze in Cesium te laden:

```javascript
Cesium.Cesium3DTileset.fromUrl('https://your-server.example/3dtiles/tileset.json')
```

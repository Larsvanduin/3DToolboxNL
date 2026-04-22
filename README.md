# 3DToolboxNL

3DToolboxNL is een open-source verzameling van tools en scripts voor het voorbewerken van 3D-geodata voor gebruik in [Cesium](https://cesium.com/)-gebaseerde viewers zoals de LEIA-viewer. Het project richt zich op Nederlandse geodatasets en biedt kant-en-klare converters, Docker-containers en documentatie per tool.

## Tools

| Tool | Beschrijving | Docs |
|------|--------------|------|
| **3dgeotop** | Converteert [GeoTOP](https://basisregistratieondergrond.nl/inhoud-bro/registratieobjecten/modellen/geotop-gtm/) voxelmodel-CSV-data naar 3D Tiles puntenwolken | [README](./3dgeotop) |
| **3dfreshem** | Converteert FRESHEM chlorideconcentratie-CSV-data naar 3D Tiles puntenwolken | [README](./3dfreshem) |
| **ctb** | Documentatie voor het gebruik van Cesium Terrain Builder om quantized-mesh terreinmodellen te genereren | [README](./ctb) |
| **cts** | Documentatie voor het serveren van quantized-mesh terreinmodellen met Cesium Terrain Server | [README](./cts) |
| **3d_buildings_from_footprints** | Genereert LOD1.0 3D Tiles van gebouwcontouren met hoogtewaarden | [README](./3d_buildings_from_footprints) |
| **netcdf_to_floodlayer** | Converteert NetCDF-overstromingsmodelbestanden naar FloodLayer-formaat voor de LEIA-viewer | [README](./netcdf_to_floodlayer) |

## Vereisten

- Python 3.8+
- Docker (voor containergebruik van 3dgeotop en 3dfreshem)
- [GDAL/OGR](https://gdal.org/) (wordt automatisch geïnstalleerd in de Docker-containers)
- [py3dtiles](https://gitlab.com/Oslandia/py3dtiles) (wordt automatisch geïnstalleerd in de Docker-containers)

## Snel aan de slag

### 3dgeotop — GeoTOP naar 3D Tiles puntenwolk

Met Docker:

```bash
# Bouw de container
docker build -t 3dgeotop ./3dgeotop

# Converteer een GeoTOP CSV-bestand naar 3D Tiles
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host 3dgeotop python3 /usr/bin/gt2pc sample.csv
```

Of voer het Python-script direct uit (vereist lokaal geïnstalleerde GDAL en py3dtiles):

```bash
python3 3dgeotop/gt2pc.py sample.csv
```

### 3dfreshem — FRESHEM naar 3D Tiles puntenwolk

Met Docker:

```bash
# Bouw de container
docker build -t 3dfreshem ./3dfreshem

# Converteer een FRESHEM CSV-bestand naar 3D Tiles
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host 3dfreshem python3 /usr/bin/freshem2pc sample.csv
```

Of voer het Python-script direct uit:

```bash
python3 3dfreshem/freshem2pc.py sample.csv
```

### Puntenwolken gebruiken in Cesium

Plaats de gegenereerde `3dtiles`-map op een willekeurige webserver en laad deze in Cesium:

```javascript
Cesium.Cesium3DTileset.fromUrl('https://your-server.example/3dtiles/tileset.json')
```

## Licentie

Zie [license.md](./license.md).


# 3DToolboxNL

3DToolboxNL is an open-source collection of tools and scripts for preprocessing 3D geospatial data for use in [Cesium](https://cesium.com/)-based viewers such as the LEIA viewer. The project focuses on Dutch geospatial datasets and provides ready-to-use converters, Docker containers, and documentation for each tool.

## Tools

| Tool | Description | Docs |
|------|-------------|------|
| **3dgeotop** | Converts [GeoTOP](https://basisregistratieondergrond.nl/inhoud-bro/registratieobjecten/modellen/geotop-gtm/) voxel model CSV data to 3D Tiles point clouds | [README](./3dgeotop) |
| **3dfreshem** | Converts FRESHEM chloride concentration CSV data to 3D Tiles point clouds | [README](./3dfreshem) |
| **ctb** | Documentation for using Cesium Terrain Builder to create quantized-mesh terrain models | [README](./ctb) |
| **cts** | Documentation for serving quantized-mesh terrain models with Cesium Terrain Server | [README](./cts) |
| **3d_buildings_from_footprints** | Generates LOD1.0 3D Tiles from building footprints with height values | [README](./3d_buildings_from_footprints) |
| **netcdf_to_floodlayer** | Converts NetCDF flood model files to FloodLayer format for the LEIA viewer | [README](./netcdf_to_floodlayer) |

## Prerequisites

- Python 3.8+
- Docker (for containerized usage of 3dgeotop and 3dfreshem)
- [GDAL/OGR](https://gdal.org/) (installed automatically inside the Docker containers)
- [py3dtiles](https://gitlab.com/Oslandia/py3dtiles) (installed automatically inside the Docker containers)

## Quick Start

### 3dgeotop — GeoTOP to 3D Tiles point cloud

Using Docker:

```bash
# Build the container
docker build -t 3dgeotop ./3dgeotop

# Convert a GeoTOP CSV file to 3D Tiles
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host 3dgeotop python3 /usr/bin/gt2pc sample.csv
```

Or run the Python script directly (requires GDAL and py3dtiles installed locally):

```bash
python3 3dgeotop/gt2pc.py sample.csv
```

### 3dfreshem — FRESHEM to 3D Tiles point cloud

Using Docker:

```bash
# Build the container
docker build -t 3dfreshem ./3dfreshem

# Convert a FRESHEM CSV file to 3D Tiles
docker run -u "$UID" -w "$PWD" -v "$PWD":"$PWD" --net host 3dfreshem python3 /usr/bin/freshem2pc sample.csv
```

Or run the Python script directly:

```bash
python3 3dfreshem/freshem2pc.py sample.csv
```

### Using point clouds in Cesium

Place the generated `3dtiles` folder on any web server and load it in Cesium:

```javascript
Cesium.Cesium3DTileset.fromUrl('https://your-server.example/3dtiles/tileset.json')
```

## License

See [license.md](./license.md).


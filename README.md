# Catastro ATOM Downloader & GeoParquet Builder

Tools for downloading INSPIRE cadastral parcel data from the Spanish Cadastre ATOM service and converting the resulting GML datasets into consolidated GeoParquet files grouped by coordinate reference system (CRS).

## Features

### ATOMCPDownloader

* Downloads cadastral parcel datasets directly from the Spanish Cadastre INSPIRE ATOM service.
* Allows downloading a specific province or the entire country.
* Automatically navigates the hierarchical ATOM feed structure.
* Handles special feed structures found in some provinces (e.g. Álava).
* Skips files that have already been downloaded.

### ATOMCPStructure

* Processes ZIP archives downloaded by `ATOMCPDownloader`.
* Extracts GML files from each archive.
* Reads cadastral layers using GeoPandas.
* Automatically detects the coordinate reference system (EPSG code).
* Converts geometries to WKB format.
* Creates consolidated Parquet datasets grouped by CRS.
* Writes data incrementally, avoiding the need to load the entire dataset into memory.


# Requirements

## Python

Python 3.10 or newer.

## Dependencies

```bash
pip install requests geopandas pandas pyarrow fiona shapely pyproj
```

# Usage

## 1. Download ATOM Data

Run:

```bash
python ATOMCPDownloader.py
```

The script will display the available provinces:

```text
0: All Territorial offices
1: Álava
2: Albacete
3: Alicante
...
```

Choose:

* `0` to download the entire Spanish cadastral dataset.
* A specific number to download a single province.

Downloaded ZIP files will be stored in:

```text
catastro_zip/
```

## 2. Convert to GeoParquet

Once the ZIP files have been downloaded:

```bash
python ATOMCPStructure.py
```

The script will iterate through all ZIP files, extract GML files to a temporary directory (`CadastralZoning` layers are skipped) and detect the CRS of each dataset. The records append to the corresponding Parquet file.

---

# Supported Coordinate Reference Systems

The following output files are currently generated:

| EPSG  | Output File              |
| ----- | ------------------------ |
| 25829 | catastro_utm29.parquet   |
| 25830 | catastro_utm30.parquet   |
| 25831 | catastro_utm31.parquet   |
| 32628 | catastro_wgs84.parquet   |
| 4258  | catastro_etrs89.parquet  |
| 3042  | catastro_utm30ne.parquet |

Each file contains only features stored in that specific CRS.

---

# Output Format

Geometries are stored as WKB (Well-Known Binary) in a column named:

```text
geometry
```

This approach provides Apache Arrow compatibility, efficient incremental writing and easy integration with QGIS, GeoPandas, DuckDB, Spark, and other analytics tools.

---

# Performance

The processing workflow is designed for very large datasets.
This allows processing tens of millions of cadastral features while maintaining reasonable memory usage.

---

# Data Source

The data originates from the Spanish Cadastre INSPIRE ATOM service:

https://www.catastro.hacienda.gob.es/INSPIRE/

For more information about the INSPIRE framework:

https://inspire.ec.europa.eu/

---

# Known Limitations

* Some provincial feeds use slightly different ATOM structures and require special handling.
* Schema variations between datasets may cause attribute loss when automatic schema casting occurs.
* No CRS reprojection is currently performed; datasets are stored separately by coordinate system.

---

# Future Improvements

* Native GeoParquet output with embedded CRS metadata.
* Automatic reprojection into a unified CRS.
* Parallel ZIP downloads.
* Parallel GML processing.
* Spatial indexing support.

---

# License

This project provides tools for downloading and transforming publicly available cadastral data.

The original datasets belong to the Spanish Directorate General for Cadastre (Dirección General del Catastro) and remain subject to their respective licensing and usage terms.


## Author



Miguel Ángel Freijedo

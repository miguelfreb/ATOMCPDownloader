import os
import zipfile
import geopandas as gpd
import pandas as pd
import tempfile
import pyarrow as pa
import pyarrow.parquet as pq

INPUT_DIR = "catastro_zip"

OUTPUT_FILES = {
    25829: "catastro_utm29.parquet",
    25830: "catastro_utm30.parquet",
    25831: "catastro_utm31.parquet",
    32628: "catastro_wgs84.parquet",
    4258: "catastro_etrs89.parquet",
    3042: "catastro_utm30ne.parquet"
}

writers = {}
schemas = {}

def detect_epsg(gdf):
    try:
        return int(gdf.crs.to_epsg())
    except:
        return None

def gdf_to_arrow(gdf):
    import pyarrow as pa
    if gdf.geometry is None:
        raise ValueError("No geometry in layer")
    gdf2 = gdf.copy()
    geom_wkb = gdf2.geometry.to_wkb()
    gdf2 = gdf2.drop(columns=gdf2.geometry.name)
    gdf2["geometry"] = geom_wkb
    return pa.Table.from_pandas(gdf2, preserve_index=False)
    return table

filelist = os.listdir(INPUT_DIR)
nfiles = len(filelist)
cufile = 0

def create_writer(output_path, schema):
    return pq.ParquetWriter(
        output_path,
        schema,
        compression="zstd",
        use_dictionary=True,
        write_statistics=True
    )

for file in filelist:
    cufile += 1
    if not file.endswith(".zip"):
        continue
    
    zip_path = os.path.join(INPUT_DIR, file)
    print(f"File Unpacking {file}")
    with zipfile.ZipFile(zip_path, 'r') as z:
        for name in z.namelist():

            if not name.endswith(".gml"):
                continue
            if "cadastralzoning" in name.lower():
                continue

            with tempfile.TemporaryDirectory() as tmpdir:
                z.extract(name, tmpdir)
                gml_path = os.path.join(tmpdir, name)

                try:
                    gdf = gpd.read_file(gml_path)

                    if gdf.empty:
                        continue

                    epsg = detect_epsg(gdf)
                    if epsg not in OUTPUT_FILES:
                        print(f"Unsupported CRS: {epsg}")
                        continue

                    table = gdf_to_arrow(gdf)

                    if epsg not in writers:
                        output_path = OUTPUT_FILES[epsg]

                        writers[epsg] = pq.ParquetWriter(
                            output_path,
                            table.schema,
                            compression="snappy"
                        )
                        schemas[epsg] = table.schema

                        print(f"Creating {output_path}")

                    if table.schema != schemas[epsg]:
                        print("Casting schema, may loose attributes!")
                        table = table.cast(schemas[epsg], safe=False)

                    writers[epsg].write_table(table)

                    print(f"   {name} | EPSG:{epsg} | {table.num_rows}")

                except Exception as e:
                    print(f"Error: {e}")

for epsg, writer in writers.items():
    writer.close()

print("\n Compleated")
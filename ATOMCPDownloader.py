import os
import requests
import xml.etree.ElementTree as ET

BASE_URL = "https://www.catastro.hacienda.gob.es/INSPIRE/CadastralParcels/ES.SDGC.CP.Atom.xml"
OUTPUT_DIR = "catastro_zip"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_xml(url):
    print(f"Descargando XML: {url}")
    r = requests.get(url)
    r.raise_for_status()
    return ET.fromstring(r.content)

def extract_links(root):
    links = []
    for elem in root.iter():
        if elem.tag.endswith("link"):
            href = elem.attrib.get("href")
            if href:
                links.append(href)
    return links

def download_file(url):
    filename = os.path.join(OUTPUT_DIR, url.split("/")[-1])
    
    if os.path.exists(filename):
        print(f"Ya existe: {filename}")
        return

    print(f"Descargando ZIP: {url}")
    with requests.get(url, stream=True) as r:
        r.raise_for_status()
        with open(filename, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

def main():
    root = get_xml(BASE_URL)

    province_links = [l for l in extract_links(root) if l.endswith(".xml")]

    print(f"Provincias encontradas: {len(province_links)}")

    for prov_url in province_links:
        try:
            prov_root = get_xml(prov_url)

            zip_links = [l for l in extract_links(prov_root) if l.endswith(".zip")]

            print(f"  -> {len(zip_links)} municipios")

            for zip_url in zip_links:
                download_file(zip_url)

        except Exception as e:
            print(f"Error con {prov_url}: {e}")

if __name__ == "__main__":
    main()
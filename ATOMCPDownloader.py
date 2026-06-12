import os
import requests
import xml.etree.ElementTree as ET

BASE_URL = "https://www.catastro.hacienda.gob.es/INSPIRE/CadastralParcels/ES.SDGC.CP.Atom.xml"
OUTPUT_DIR = "catastro_zip"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_xml(url):
    print(f"Downloading XML: {url}")
    r = requests.get(url)
    r.raise_for_status()
    return ET.fromstring(r.content)

def extract_links(root):
    links = []

    for elem in root.iter():
        if elem.tag.endswith("link"):
            href = elem.attrib.get("href") or elem.attrib.get("{http://www.w3.org/1999/xlink}href")
            rel = elem.attrib.get("rel", "")

            if href and rel in ("alternate", "enclosure", ""):
                links.append(href)

    return links


def extract_entries_dict(root):
    data = {}

    for entry in root.findall(".//{*}entry"):
        title_elem = entry.find("{*}title")
        link_elem = entry.find("{*}link")

        if title_elem is not None and link_elem is not None:
            title = title_elem.text.strip() if title_elem.text else ""
            href = link_elem.attrib.get("href")

            if href and ("atom" in href.lower()):
                data[title] = href

    return data


def download_file(url):
    filename = os.path.join(OUTPUT_DIR, url.split("/")[-1])
    
    if os.path.exists(filename):
        print(f"Alredy exists: {filename}")
        return

    print(f"Downloading ZIP: {url}")
    with requests.get(url, stream=True) as r:
        r.raise_for_status()
        with open(filename, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                f.write(chunk)

def main():
    root = get_xml(BASE_URL)

    data = extract_entries_dict(root)
    
    print(f"0: All Territorial offices")
    for i, title in enumerate(data.keys()):
           print(f"{i+1}: {title}")
    
    choice = int(input("Choose province: "))
    
    province_links =[]
    if choice != 0:
        selected_title = list(data.keys())[choice - 1]
        selected_link = data[selected_title]
        province_links = [selected_link]
    else:
        province_links = [l for l in extract_links(root) if l.endswith(".xml")]
    
    print(f"Provincias: {len(province_links)}")
    
    for prov_url in province_links:
        try:
            prov_root = get_xml(prov_url)
            
            #Division por tipos dada la excepcion en el esquema xml de Alava
            all_links = extract_links(prov_root)

            zip_links = [l for l in all_links if ".zip" in l.lower()]
            xml_links = [l for l in all_links if ".xml" in l.lower()]

            # Catastro Nacional
            if xml_links and not zip_links:
                for xml in xml_links:
                    sub_root = get_xml(xml)
                    sub_links = extract_links(sub_root)
                    zip_links.extend([l for l in sub_links if ".zip" in l.lower()])

            print(f"  -> {len(zip_links)} archivos ZIP")

            for zip_url in zip_links:
                download_file(zip_url)

        except Exception as e:
            print(f"Error con {prov_url}: {e}")

if __name__ == "__main__":
    main()
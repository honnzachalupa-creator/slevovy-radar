import pandas as pd
import xml.etree.ElementTree as ET
import requests

# SEM DOPLNÍTE URL ADRESU XML FEEDU (např. z partnerské sítě nebo obchodu)
url = "SEZNAM_XML_URL_ZDE"

try:
    response = requests.get(url, timeout=30)
    root = ET.fromstring(response.content)

    produkty = []
    # Standardní struktura pro české XML feedy (např. Heureka formát <SHOPITEM>)
    for item in root.findall('.//SHOPITEM'):
        nazev_elem = item.find('PRODUCTNAME')
        zacka_elem = item.find('MANUFACTURER')
        cena_elem = item.find('PRICE_VAT')
        
        nazev = nazev_elem.text if nazev_elem is not None and nazev_elem.text else ""
        zacka = zacka_elem.text if zacka_elem is not None and zacka_elem.text else ""
        
        if cena_elem is not None and cena_elem.text:
            try:
                cena = float(cena_elem.text)
            except ValueError:
                cena = 0
        else:
            cena = 0

        # Kontrola, zda produkt patří značce Tommy Hilfiger
        text_kontrola = (zacka + " " + nazev).lower()
        if "tommy hilfiger" in text_kontrola or "tommy th" in text_kontrola:
            # Původní cena (pokud ji feed obsahuje, jinak ji odhadneme/dopočítáme)
            puvodni_cena_elem = item.find('PRICE_ORIGINAL')
            if puvodni_cena_elem is not None and puvodni_cena_elem.text:
                try:
                    puvodni = float(puvodni_cena_elem.text)
                except ValueError:
                    puvodni = cena * 1.4
            else:
                puvodni = cena * 1.4  # Orientační navýšení pro test

            produkty.append({
                "eshop": "XML Feed",
                "nazev": nazev,
                "zacka": zacka if zacka else "Tommy Hilfiger",
                "puvodni_cena": puvodni,
                "aktualni_cena": cena
            })

    df = pd.DataFrame(produkty)
    if df.empty:
        df = pd.DataFrame(columns=["eshop", "nazev", "zacka", "puvodni_cena", "aktualni_cena"])
        
    df.to_csv("data.csv", index=False)
    print("XML feed úspěšně zpracován a uložena data.csv")

except Exception as e:
    print(f"Chyba při zpracování XML feedu: {e}")
    # Vytvoříme alespoň prázdný soubor, ať aplikace nepadá na chybu chybějícího souboru
    df = pd.DataFrame(columns=["eshop", "nazev", "zacka", "puvodni_cena", "aktualni_cena"])
    df.to_csv("data.csv", index=False)

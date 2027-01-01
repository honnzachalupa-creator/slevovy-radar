import streamlit as st
import pandas as pd

# Nastavení vzhledu stránky
st.set_page_config(page_title="Tommy Hilfiger Slevový Radar", page_icon="🔥", layout="centered")

st.title("🔥 Tommy Hilfiger - Slevový Radar")
st.markdown("Aplikace sleduje největší slevy **větší než 30 %** napříč eshopy.")

# Funkce pro načtení dat (napojení na Google Tabulku nebo výchozí data)
@st.cache_data(ttl=600) # Data se ukládají do paměti na 10 minut, ať je aplikaci svižná
def nacti_data():
    # Sem později vložite odkaz na CSV export z vaší Google Tabulky, např.:
    # url = "https://docs.google.com/spreadsheets/d/1gb19fJwZKK27hvE_hxHZ6IPrrOQGypq3NWsOfMf9G4Y/export?format=csv"
    # return pd.read_csv(url)
    
    # Prozatím zde máme připravená testovací data:
    data_z_eshopu = [
        {"eshop": "Answear", "nazev": "Tričko Tommy Hilfiger Slim Fit", "zacka": "Tommy Hilfiger", "puvodni_cena": 1599, "aktualni_cena": 799},
        {"eshop": "About You", "nazev": "Pánská mikina TH Corporate", "zacka": "TOMMY HILFIGER", "puvodni_cena": 2999, "aktualni_cena": 1499},
        {"eshop": "Zalando", "nazev": "Dámská kabelka Core", "zacka": "Tommy Hilfiger", "puvodni_cena": 3499, "aktualni_cena": 2799},
        {"eshop": "About You", "nazev": "Tepláky Tommy Hilfiger", "zacka": "tommy hilfiger", "puvodni_cena": 2299, "aktualni_cena": 919}, 
        {"eshop": "Zalando", "nazev": "Kšiltovka Essential TH", "zacka": "Tommy Hilfiger", "puvodni_cena": 1199, "aktualni_cena": 899}
    ]
    return pd.DataFrame(data_z_eshopu)

try:
    df = nacti_data()
    
    # 1. Čištění a filtrace značky
    df["zacka_cista"] = df["zacka"].astype(str).str.lower()
    th_data = df[df["zacka_cista"].str.contains("tommy hilfiger")].copy()

    # 2. Výpočet slevy v procentech
    th_data["sleva_procenta"] = (((th_data["puvodni_cena"] - th_data["aktualni_cena"]) / th_data["puvodni_cena"]) * 100).round(0)

    # 3. Filtr: Pouze slevy VĚTŠÍ než 30 %
    th_data = th_data[th_data["sleva_procenta"] > 30]

    # Seřazení od největší slevy
    vysledek = th_data.sort_values(by="sleva_procenta", ascending=False)

    # Interaktivní výběr eshopu
    seznam_eshopu = ["Všechny"]
    if len(vysledek) > 0:
        seznam_eshopu += list(vysledek["eshop"].unique())

    vybrany_eshop = st.selectbox("Filtrovat podle eshopu:", seznam_eshopu)

    if vybrany_eshop != "Všechny":
        vysledek = vysledek[vysledek["eshop"] == vybrany_eshop]

    st.subheader(f"Nalezeno top kousků (slevy > 30%): {len(vysledek)}")
    st.markdown("---")

    # Výpis produktů
    if len(vysledek) == 0:
        st.warning("Žádné produkty s touto vysokou slevou teď nejsou k dispozici.")
    else:
        for index, row in vysledek.iterrows():
            st.markdown(f"### 🏷️ {row['nazev']}")
            st.write(f"**Eshop:** `{row['eshop']}` | **Zlevněno o:** `🔥 {int(row['sleva_procenta'])} %`")
            st.write(f"Původně: ~~{row['puvodni_cena']} Kč~~ | **Nyní: {row['aktualni_cena']} Kč**")
            st.markdown("---")

except Exception as e:
    st.error(f"Při načítání dat nastala chyba: {e}")

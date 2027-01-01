import streamlit as st
import pandas as pd

st.set_page_config(page_title="Tommy Hilfiger Slevový Radar", page_icon="🔥", layout="centered")

st.title("🔥 Tommy Hilfiger - Slevový Radar")
st.markdown("Aplikace sleduje největší slevy **větší než 30 %** (aktualizováno automaticky denně).")

@st.cache_data(ttl=600)
def nacti_data():
    # Čte soubor data.csv, který automaticky generuje denní skript na pozadí
    return pd.read_csv("data.csv")

try:
    df = nacti_data()
    
    if df.empty:
        st.warning("Zatím nejsou k dispozici žádná data.")
    else:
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
        if len(vysledek) > 0 and "eshop" in vysledek.columns:
            seznam_eshopu += list(vysledek["eshop"].dropna().unique())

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
                st.write(f"**Eshop:** `{row.get('eshop', 'Eshop')}` | **Zlevněno o:** `🔥 {int(row['sleva_procenta'])} %`")
                st.write(f"Původně: ~~{row['puvodni_cena']} Kč~~ | **Nyní: {row['aktualni_cena']} Kč**")
                st.markdown("---")

except Exception as e:
    st.error(f"Zatím se nepodařilo načíst data (soubor data.csv se možná ještě nestáhl): {e}")

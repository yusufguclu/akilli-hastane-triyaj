import streamlit as st

st.set_page_config(page_title="Akıllı Hastane & Triyaj", layout="wide")

sayfalar = {
    "Demo": [
        st.Page("sayfalar/senaryo.py", title="Senaryo (Ana Demo)", icon=":material/local_hospital:", default=True),
    ],
    "Modüller": [
        st.Page("sayfalar/peas.py", title="M1 · Ajan & PEAS", icon=":material/smart_toy:"),
        st.Page("sayfalar/arama.py", title="M2 · Arama Laboratuvarı", icon=":material/route:"),
        st.Page("sayfalar/kaynak.py", title="M3 · Kaynak Oyunu", icon=":material/inventory_2:"),
        st.Page("sayfalar/tani.py", title="M4 · Tanı & Açıklama", icon=":material/stethoscope:"),
        st.Page("sayfalar/bulanik.py", title="M5 · Bulanık Triyaj", icon=":material/monitor_heart:"),
    ],
}

sayfa = st.navigation(sayfalar)
st.sidebar.caption("ISE 315 · Yapay Zekaya Giriş")
sayfa.run()

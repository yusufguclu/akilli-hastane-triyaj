import streamlit as st

st.set_page_config(page_title="Akıllı Hastane & Triyaj", layout="wide")

sayfalar = [
    st.Page("sayfalar/senaryo.py", title="Senaryo (Ana Demo)", default=True),
    st.Page("sayfalar/arama.py", title="Arama Laboratuvarı"),
    st.Page("sayfalar/kaynak.py", title="Kaynak Oyunu"),
    st.Page("sayfalar/tani.py", title="Tanı & Açıklama"),
    st.Page("sayfalar/bulanik.py", title="Bulanık Triyaj"),
    st.Page("sayfalar/peas.py", title="Ajan & PEAS"),
]

st.navigation(sayfalar).run()

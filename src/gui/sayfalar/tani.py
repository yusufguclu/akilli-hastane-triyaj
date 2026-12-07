from dataclasses import fields

import streamlit as st

from src.gui.hasta_formu import VITAL_BILGISI, hasta_formu
from src.senaryo import TANI_PROFILLERI, senaryo_uret


def vital_metni(vital):
    parcalar = []
    for ad, (etiket, birim, _) in VITAL_BILGISI.items():
        parcalar.append(f"{etiket} {getattr(vital, ad)} {birim}")
    return ", ".join(parcalar)


def var_olanlar(nesne):
    parcalar = []
    for alan in fields(nesne):
        deger = getattr(nesne, alan.name)
        if deger is True:
            parcalar.append(alan.name)
        elif isinstance(deger, str) and deger != "yok":
            parcalar.append(f"{alan.name}: {deger}")
    return ", ".join(parcalar) or "yok"


def ozet_goster(hasta):
    st.write(f"**Hasta:** {hasta.yas} yaş, {hasta.cinsiyet}, giriş: {hasta.giris_noktasi}")
    st.write(f"**Vital:** {vital_metni(hasta.vital)}")
    st.write(f"**Belirtiler:** {var_olanlar(hasta.belirtiler)} "
             f"(başlangıç: {hasta.belirtiler.belirti_baslangici_saat} saat önce)")
    st.write(f"**Öykü:** {var_olanlar(hasta.oyku)}")


def senaryodan_hasta():
    c1, c2 = st.columns(2)
    tani = c1.selectbox("Tanı", ["rastgele"] + list(TANI_PROFILLERI))
    tohum = c2.number_input("Tohum", min_value=0, value=42, step=1)
    if st.button("Hasta üret"):
        gercek = None if tani == "rastgele" else tani
        hasta, gizli_tetkikler, gercek_tani = senaryo_uret(int(tohum), gercek)
        st.session_state["tani_hasta"] = hasta
        st.session_state["tani_gizli_tetkikler"] = gizli_tetkikler
        st.session_state["tani_gercek_tani"] = gercek_tani
    if "tani_hasta" in st.session_state:
        ozet_goster(st.session_state["tani_hasta"])


st.title("Tanı & Açıklama")

kaynak = st.radio("Hasta kaynağı", ["Senaryodan hasta", "Formdan hasta"], horizontal=True)
if kaynak == "Senaryodan hasta":
    senaryodan_hasta()
else:
    form_hastasi = hasta_formu("tani")
    ozet_goster(form_hastasi)

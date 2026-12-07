from dataclasses import fields

import streamlit as st

from src.gui.hasta_formu import VITAL_BILGISI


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

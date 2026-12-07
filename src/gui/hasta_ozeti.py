from dataclasses import fields
from html import escape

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


KUTU_STILI = "border:1px solid rgba(128,128,128,0.4);border-radius:6px;padding:2px 10px;"
ROZET_STILI = "border:1px solid rgba(128,128,128,0.4);border-radius:12px;padding:1px 9px;font-size:0.85rem;"


def vital_degeri(ad, vital, birim):
    if ad == "agri":
        return f"{vital.agri} / 10"
    return f'{getattr(vital, ad)} <span style="font-weight:400">{escape(birim)}</span>'


def vital_kutusu(ad, etiket, birim, vital):
    return (f'<div style="{KUTU_STILI}"><div style="font-size:0.7rem;opacity:0.65">{escape(etiket)}</div>'
            f'<div style="font-weight:600;font-size:0.9rem">{vital_degeri(ad, vital, birim)}</div></div>')


def var_olan_listesi(nesne):
    parcalar = []
    for alan in fields(nesne):
        deger = getattr(nesne, alan.name)
        if deger is True:
            parcalar.append(alan.name)
        elif isinstance(deger, str) and deger != "yok":
            parcalar.append(f"{alan.name}: {deger}")
    return parcalar


def rozet_satiri(baslik, parcalar):
    rozetler = "".join(f'<span style="{ROZET_STILI}">{escape(p)}</span>' for p in parcalar)
    if not rozetler:
        rozetler = '<span style="opacity:0.65">yok</span>'
    return (f'<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:6px">'
            f'<span style="font-size:0.8rem;opacity:0.65">{baslik}</span>{rozetler}</div>')


def kompakt_ozet_goster(hasta):
    st.markdown(f"**Hasta:** {hasta.yas} yaş · {hasta.cinsiyet} · {hasta.giris_noktasi}")
    kolonlar = st.columns(8)
    for kolon, (ad, (etiket, birim, _)) in zip(kolonlar, VITAL_BILGISI.items()):
        kolon.markdown(vital_kutusu(ad, etiket, birim, hasta.vital), unsafe_allow_html=True)
    st.markdown(rozet_satiri("Belirtiler", var_olan_listesi(hasta.belirtiler))
                + rozet_satiri("Öykü", var_olan_listesi(hasta.oyku)), unsafe_allow_html=True)

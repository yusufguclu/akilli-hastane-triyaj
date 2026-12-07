from dataclasses import fields

import streamlit as st

from src.core.modeller import (
    BELIRTI_SECENEKLERI, GIRIS_NOKTALARI, TETKIK_SECENEKLERI, VITAL_ARALIKLARI,
    Belirtiler, Hasta, Oyku, Tetkikler, VitalBulgular,
)
from src.gui.kalici import kalici

# alan adi: (etiket, birim, varsayilan normal deger)
VITAL_BILGISI = {
    "ates": ("Ateş", "°C", 36.8),
    "nabiz": ("Nabız", "atım/dk", 80),
    "tansiyon_sistolik": ("Sistolik tansiyon", "mmHg", 120),
    "tansiyon_diastolik": ("Diastolik tansiyon", "mmHg", 80),
    "solunum_sayisi": ("Solunum sayısı", "/dk", 16),
    "spo2": ("SpO2", "%", 98),
    "gks": ("Glasgow Koma Skalası", "puan", 15),
    "agri": ("Ağrı", "puan, 0-10", 0),
}

# Sayisal tetkiklerin "yapildi" isaretlenince gelen varsayilan degerleri
TETKIK_VARSAYILAN = {
    "troponin": 0.02, "d_dimer": 0.4, "lokosit": 8.0, "crp": 3.0,
    "laktat": 1.0, "kan_sekeri": 100.0, "hemoglobin": 14.0,
}
YAPILMADI = "yapılmadı"


def vital_sekmesi(on_ek):
    degerler = {}
    for ad, (etiket, birim, varsayilan) in VITAL_BILGISI.items():
        alt, ust = VITAL_ARALIKLARI[ad]
        adim = 0.1 if ad == "ates" else 1
        degerler[ad] = kalici(st.number_input, f"{on_ek}_{ad}", varsayilan, f"{etiket} ({birim})",
                              min_value=alt, max_value=ust, step=adim)
    yas = kalici(st.number_input, f"{on_ek}_yas", 40, "Yaş", min_value=0, max_value=110)
    cinsiyet = kalici(st.selectbox, f"{on_ek}_cinsiyet", "K", "Cinsiyet", ["K", "E"])
    giris = kalici(st.selectbox, f"{on_ek}_giris", GIRIS_NOKTALARI[0], "Giriş noktası", GIRIS_NOKTALARI)
    return VitalBulgular(**degerler), yas, cinsiyet, giris


def belirti_alani(on_ek, alan):
    anahtar = f"{on_ek}_{alan.name}"
    if alan.name in BELIRTI_SECENEKLERI:
        secenekler = BELIRTI_SECENEKLERI[alan.name]
        return kalici(st.selectbox, anahtar, secenekler[0], alan.name, secenekler)
    if alan.type is bool:
        return kalici(st.checkbox, anahtar, False, alan.name)
    return kalici(st.number_input, anahtar, 0, alan.name, min_value=0, max_value=720)


def belirti_sekmesi(on_ek):
    kolonlar = st.columns(3)
    degerler = {}
    for sira, alan in enumerate(fields(Belirtiler)):
        with kolonlar[sira % 3]:
            degerler[alan.name] = belirti_alani(on_ek, alan)
    return Belirtiler(**degerler)


def oyku_sekmesi(on_ek):
    kolonlar = st.columns(3)
    degerler = {}
    for sira, alan in enumerate(fields(Oyku)):
        with kolonlar[sira % 3]:
            degerler[alan.name] = kalici(st.checkbox, f"{on_ek}_{alan.name}", False, alan.name)
    return Oyku(**degerler)


def tetkik_alani(on_ek, alan):
    ad = alan.name
    anahtar = f"{on_ek}_{ad}"
    if ad in TETKIK_SECENEKLERI:
        secim = kalici(st.selectbox, anahtar, YAPILMADI, ad, [YAPILMADI] + TETKIK_SECENEKLERI[ad])
        return None if secim == YAPILMADI else secim
    if kalici(st.checkbox, f"{anahtar}_yapildi", False, f"{ad} yapıldı"):
        return kalici(st.number_input, anahtar, TETKIK_VARSAYILAN[ad], ad, min_value=0.0)
    return None


def tetkik_sekmesi(on_ek):
    kolonlar = st.columns(3)
    degerler = {}
    for sira, alan in enumerate(fields(Tetkikler)):
        with kolonlar[sira % 3]:
            degerler[alan.name] = tetkik_alani(on_ek, alan)
    return Tetkikler(**degerler)


def hasta_formu(anahtar_on_eki):
    sekmeler = st.tabs(["Vital", "Belirtiler", "Öykü", "Tetkikler"])
    with sekmeler[0]:
        vital, yas, cinsiyet, giris = vital_sekmesi(anahtar_on_eki)
    with sekmeler[1]:
        belirtiler = belirti_sekmesi(anahtar_on_eki)
    with sekmeler[2]:
        oyku = oyku_sekmesi(anahtar_on_eki)
    with sekmeler[3]:
        tetkikler = tetkik_sekmesi(anahtar_on_eki)
    return Hasta(id=0, yas=int(yas), cinsiyet=cinsiyet, giris_noktasi=giris,
                 vital=vital, belirtiler=belirtiler, oyku=oyku, tetkikler=tetkikler)

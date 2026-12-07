from dataclasses import fields

import streamlit as st

from src.core.modeller import (
    BELIRTI_SECENEKLERI, GIRIS_NOKTALARI, TETKIK_SECENEKLERI, VITAL_ARALIKLARI,
    Belirtiler, Hasta, Oyku, Tetkikler, VitalBulgular,
)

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
        degerler[ad] = st.number_input(f"{etiket} ({birim})", alt, ust, varsayilan,
                                       step=adim, key=f"{on_ek}_{ad}")
    yas = st.number_input("Yaş", 0, 110, 40, key=f"{on_ek}_yas")
    cinsiyet = st.selectbox("Cinsiyet", ["K", "E"], key=f"{on_ek}_cinsiyet")
    giris = st.selectbox("Giriş noktası", GIRIS_NOKTALARI, key=f"{on_ek}_giris")
    return VitalBulgular(**degerler), yas, cinsiyet, giris


def belirti_alani(on_ek, alan):
    anahtar = f"{on_ek}_{alan.name}"
    if alan.name in BELIRTI_SECENEKLERI:
        return st.selectbox(alan.name, BELIRTI_SECENEKLERI[alan.name], key=anahtar)
    if alan.type is bool:
        return st.checkbox(alan.name, key=anahtar)
    return st.number_input(alan.name, 0, 720, 0, key=anahtar)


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
            degerler[alan.name] = st.checkbox(alan.name, key=f"{on_ek}_{alan.name}")
    return Oyku(**degerler)


def tetkik_alani(on_ek, alan):
    ad = alan.name
    anahtar = f"{on_ek}_{ad}"
    if ad in TETKIK_SECENEKLERI:
        secim = st.selectbox(ad, [YAPILMADI] + TETKIK_SECENEKLERI[ad], key=anahtar)
        return None if secim == YAPILMADI else secim
    if st.checkbox(f"{ad} yapıldı", key=f"{anahtar}_yapildi"):
        return st.number_input(ad, min_value=0.0, value=TETKIK_VARSAYILAN[ad], key=anahtar)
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

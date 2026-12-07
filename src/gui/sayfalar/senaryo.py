import random

import streamlit as st

from src.core.graf import Graf
from src.gui.hasta_formu import hasta_formu
from src.gui.hasta_ozeti import ozet_goster
from src.gui.ornek_veri import eksikleri_doldur
from src.pipeline import hasta_yolculugu
from src.senaryo import TANI_PROFILLERI, hastane_durumu_uret, senaryo_uret

graf_bilgisi = Graf()
kenarlar = graf_bilgisi.kenarlar
KENAR_SECENEKLERI = list(range(len(kenarlar)))


def kenar_metni(sira):
    kenar = kenarlar[sira]
    return f"{kenar['a']} – {kenar['b']} ({kenar['tur']}, {kenar['maliyet']} sn)"


def yeni_tohum():
    st.session_state["senaryo_tohum"] = random.randint(0, 9999)


def rastgele_girdileri_al():
    c1, c2, c3 = st.columns([3, 2, 1], vertical_alignment="bottom")
    tani = c1.selectbox("Tanı", ["rastgele"] + list(TANI_PROFILLERI), key="senaryo_tani")
    tohum = c2.number_input("Tohum", min_value=0, step=1, key="senaryo_tohum")
    c3.button("🎲 Yeni tohum", on_click=yeni_tohum)
    return tani, int(tohum)


def kapali_kenar_ciftleri():
    return [(kenarlar[sira]["a"], kenarlar[sira]["b"]) for sira in st.session_state["senaryo_kapali"]]


def rastgele_calistir(tani, tohum, kapali):
    gercek = None if tani == "rastgele" else tani
    hasta, gizli, gercek_tani = senaryo_uret(tohum, gercek)
    return hasta_yolculugu(hasta, gizli, gercek_tani, hastane_durumu_uret(tohum), kapali)


st.title("Senaryo (Ana Demo)")

st.session_state.setdefault("senaryo_tohum", 42)
st.session_state.setdefault("senaryo_kapali", [])

kaynak = st.radio("Hasta kaynağı", ["Rastgele senaryo", "Formdan hasta"], horizontal=True, key="senaryo_kaynak")
if kaynak == "Rastgele senaryo":
    tani, tohum = rastgele_girdileri_al()
else:
    form_hastasi = hasta_formu("senaryo")

st.multiselect("Kapalı kenarlar", KENAR_SECENEKLERI, format_func=kenar_metni,
               placeholder="Kapatılacak kenarları seç", key="senaryo_kapali")

if st.button("Senaryoyu çalıştır", type="primary"):
    kapali = kapali_kenar_ciftleri()
    if kaynak == "Rastgele senaryo":
        sonuc = rastgele_calistir(tani, tohum, kapali)
    else:
        sonuc = hasta_yolculugu(form_hastasi, kapali_kenarlar=kapali)
    st.session_state["senaryo_doldurulan"] = eksikleri_doldur(sonuc)
    st.session_state["senaryo_sonuc"] = sonuc

sonuc = st.session_state.get("senaryo_sonuc")
if sonuc is not None:
    doldurulan = st.session_state["senaryo_doldurulan"]
    if doldurulan:
        st.warning(f"Pipeline henüz tamamlanmadı: {', '.join(doldurulan)} örnek veridir.")
    st.subheader("Hasta")
    ozet_goster(sonuc.hasta)

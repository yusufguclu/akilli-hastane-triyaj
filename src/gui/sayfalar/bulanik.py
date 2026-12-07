import matplotlib.pyplot as plt
import streamlit as st

from src.core.modeller import Hasta, VitalBulgular, VITAL_ARALIKLARI
from src.fuzzy.bulaniklastirma import GIRIS_KUMELERI, CIKIS_KUMELERI
from src.fuzzy.mamdani import KURALLAR
from src.fuzzy.triyaj import triyaj_yap
from src.gui.cizim import uyelik_grafigi, cikis_grafigi


def kaydirici(etiket, degisken, varsayilan, adim=1):
    alt, ust = VITAL_ARALIKLARI[degisken]
    return st.slider(etiket, alt, ust, varsayilan, step=adim)


def girisleri_al():
    ates = kaydirici("Ateş (°C)", "ates", 36.8, adim=0.1)
    nabiz = kaydirici("Nabız (atım/dk)", "nabiz", 80)
    spo2 = kaydirici("SpO2 (%)", "spo2", 98)
    sistolik = kaydirici("Sistolik tansiyon (mmHg)", "tansiyon_sistolik", 120)
    agri = kaydirici("Ağrı (0-10)", "agri", 2)
    return ates, nabiz, spo2, sistolik, agri


def hasta_olustur(ates, nabiz, spo2, sistolik, agri):
    vital = VitalBulgular(
        ates=ates, nabiz=nabiz, tansiyon_sistolik=sistolik,
        tansiyon_diastolik=80, solunum_sayisi=16, spo2=spo2, gks=15, agri=agri,
    )
    return Hasta(id=0, yas=40, cinsiyet="K", giris_noktasi="ANA_GIRIS", vital=vital)


def renkli_kutu(renk, aciliyet):
    mesaj = f"Triyaj rengi: {renk} (aciliyet {aciliyet:.2f})"
    if renk == "YESIL":
        st.success(mesaj)
    elif renk == "SARI":
        st.warning(mesaj)
    else:
        st.error(mesaj)


def uyelik_tablosu(uyelik_dereceleri):
    satirlar = []
    for degisken, terimler in uyelik_dereceleri.items():
        for terim, derece in terimler.items():
            satirlar.append({"Değişken": degisken, "Terim": terim, "Derece": round(derece, 2)})
    return satirlar


def kural_tablosu(kural_gucleri):
    aciklamalar = {kural["kimlik"]: kural["aciklama"] for kural in KURALLAR}
    satirlar = []
    for kayit in kural_gucleri:
        satirlar.append({
            "Kural": kayit["kural"],
            "Açıklama": aciklamalar[kayit["kural"]],
            "Çıkış terimi": kayit["cikis_terimi"],
            "Güç": round(kayit["guc"], 2),
        })
    return sorted(satirlar, key=lambda satir: satir["Güç"], reverse=True)


def grafigi_goster(fig):
    st.pyplot(fig)
    plt.close(fig)


def uyelik_grafiklerini_goster(degerler):
    kolonlar = st.columns(3)
    for sira, (degisken, deger) in enumerate(degerler.items()):
        with kolonlar[sira % 3]:
            grafigi_goster(uyelik_grafigi(degisken, GIRIS_KUMELERI[degisken], deger))


st.title("Bulanık Triyaj")

sol, sag = st.columns([1, 2])

with sol:
    girisler = girisleri_al()

sonuc = triyaj_yap(hasta_olustur(*girisler))

with sag:
    st.metric("Aciliyet (0-100)", f"{sonuc.aciliyet:.2f}")
    renkli_kutu(sonuc.renk, sonuc.aciliyet)
    st.subheader("Üyelik dereceleri")
    st.dataframe(uyelik_tablosu(sonuc.uyelik_dereceleri), hide_index=True)
    st.subheader("Ateşlenen kurallar")
    st.dataframe(kural_tablosu(sonuc.kural_gucleri), hide_index=True)

st.header("1. Bulanıklaştırma")
degerler = dict(zip(GIRIS_KUMELERI.keys(), girisler))
uyelik_grafiklerini_goster(degerler)

st.header("2-3. Mamdani çıkarımı ve durulaştırma")
grafigi_goster(cikis_grafigi(CIKIS_KUMELERI, sonuc.birlesik_cikis, sonuc.aciliyet))

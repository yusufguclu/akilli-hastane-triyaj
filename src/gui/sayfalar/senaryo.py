import random

import matplotlib.pyplot as plt
import streamlit as st

from src.core.graf import Graf
from src.gui.cizim import harita_ciz
from src.gui.hasta_formu import hasta_formu
from src.gui.hasta_ozeti import ozet_goster
from src.gui.ornek_veri import eksikleri_doldur
from src.gui.ortak import renkli_kutu
from src.pipeline import hasta_yolculugu, tani_dogru_mu, toplam_sure_hesapla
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


def gercek_tani_ac():
    st.session_state["senaryo_gercek_goster"] = True


def daire_numarasi(sira):
    if sira <= 20:
        return chr(0x2460 + sira - 1)
    return f"{sira}."


def bacak_yolu(bacak):
    if bacak.arama is None:
        return []
    return bacak.arama.yol


def bacak_satiri(sira, bacak, kalin):
    maliyet = bacak.arama.maliyet if bacak.arama else 0
    metin = f"{daire_numarasi(sira)} {bacak.nereden} → {bacak.nereye} · {bacak.amac} · {maliyet:g} sn"
    if bacak.bekleme_sn:
        metin += f" (+ bekleme {bacak.bekleme_sn} sn)"
    if kalin:
        return f"- **{metin}**"
    return f"- {metin}"


def bacak_secimi(adet):
    if adet == 1:
        return 1
    return st.slider("Bacak", 1, adet, 1, key=f"senaryo_bacak_{st.session_state['senaryo_no']}")


def harita_goster(sonuc, sira):
    yollar = [bacak_yolu(bacak) for bacak in sonuc.yolculuk[:sira]]
    fig = harita_ciz(graf_bilgisi, yollar[-1], sonuc.kapali_kenarlar, onceki_yollar=yollar[:-1])
    st.pyplot(fig)
    plt.close(fig)


def triyaj_kutusu(triyaj):
    with st.container(border=True):
        st.subheader("Triyaj")
        renkli_kutu(triyaj.renk, triyaj.aciliyet)


def tani_kutusu(tani_gecmisi):
    with st.container(border=True):
        st.subheader("Tanı")
        for sira, tani in enumerate(tani_gecmisi, start=1):
            st.write(f"**{sira}. tur:** {tani.durum} · ön tanılar: {', '.join(tani.on_tanilar) or 'yok'}")
            if tani.istenen_tetkikler:
                istenenler = ", ".join(f"{t.tetkik} ({t.unite})" for t in tani.istenen_tetkikler)
                st.write(f"İstenen tetkikler: {istenenler}")
        son = tani_gecmisi[-1]
        st.write(f"**Hedef ünite:** {son.hedef_unite} · **Son renk:** {son.son_renk}")
        st.caption("Ayrıntılı açıklama için Tanı & Açıklama sayfası")


def kaynak_kutusu(karar):
    with st.container(border=True):
        st.subheader("Kaynak kararı")
        if karar is None:
            st.write("Kaynak gerekmedi.")
            return
        st.write(f"**En iyi hamle:** {karar.en_iyi_hamle}")
        ist = karar.istatistik
        if ist is not None:
            st.write(f"Minimax düğüm: {ist.minimax_dugum_sayisi} · α-β düğüm: {ist.alfabeta_dugum_sayisi} · "
                     f"tasarruf: %{ist.tasarruf_yuzdesi}")


def yolculuk_bolumu(sonuc):
    st.header("Hasta yolculuğu")
    sira = bacak_secimi(len(sonuc.yolculuk))
    satirlar = [bacak_satiri(i, bacak, i == sira) for i, bacak in enumerate(sonuc.yolculuk[:sira], start=1)]
    st.markdown("\n".join(satirlar))

    sol, sag = st.columns([3, 2])
    with sol:
        harita_goster(sonuc, sira)
    with sag:
        triyaj_kutusu(sonuc.triyaj)
        tani_kutusu(sonuc.tani_gecmisi)
        kaynak_kutusu(sonuc.kaynak_karari)


def toplam_sure_goster(sonuc):
    if sonuc.toplam_sure_sn:
        st.metric("Toplam süre", f"{sonuc.toplam_sure_sn} sn")
    else:
        st.metric("Toplam süre", f"{toplam_sure_hesapla(sonuc.yolculuk)} sn")
        st.caption("Bacakların yol maliyeti ve bekleme sürelerinin toplamı (örnek veri).")


def gercek_tani_bolumu(sonuc, doldurulan):
    st.button("Gerçek tanıyı göster", on_click=gercek_tani_ac)
    if not st.session_state["senaryo_gercek_goster"]:
        return
    dogru = sonuc.tani_dogru_mu
    if dogru is None:
        dogru = tani_dogru_mu(sonuc.tani_gecmisi, sonuc.gercek_tani)
    son_tani = sonuc.tani_gecmisi[-1].on_tanilar
    st.write(f"**Gerçek tanı:** {sonuc.gercek_tani}")
    st.write(f"**Sistemin son ön tanısı:** {son_tani[0] if son_tani else 'yok'}")
    st.write(f"**Eşleşti mi:** {'✔' if dogru else '✘'}")
    if "tani_gecmisi" in doldurulan:
        st.caption("Tanı geçmişi örnek veri olduğu için karşılaştırma anlamsızdır.")


st.title("Senaryo (Ana Demo)")

st.session_state.setdefault("senaryo_tohum", 42)
st.session_state.setdefault("senaryo_kapali", [])
st.session_state.setdefault("senaryo_no", 0)
st.session_state.setdefault("senaryo_gercek_goster", False)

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
    st.session_state["senaryo_no"] += 1
    st.session_state["senaryo_gercek_goster"] = False

sonuc = st.session_state.get("senaryo_sonuc")
if sonuc is not None:
    doldurulan = st.session_state["senaryo_doldurulan"]
    if doldurulan:
        st.warning(f"Pipeline henüz tamamlanmadı: {', '.join(doldurulan)} örnek veridir.")
    st.subheader("Hasta")
    ozet_goster(sonuc.hasta)
    yolculuk_bolumu(sonuc)
    toplam_sure_goster(sonuc)
    if sonuc.gercek_tani is not None:
        gercek_tani_bolumu(sonuc, doldurulan)

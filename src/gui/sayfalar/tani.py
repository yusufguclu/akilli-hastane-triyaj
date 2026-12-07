import copy
from dataclasses import fields
from pathlib import Path

import streamlit as st

from src.core.modeller import DURUM_KESIN, DURUM_TETKIK_GEREKLI
from src.fuzzy.triyaj import triyaj_yap
from src.gui.hasta_formu import VITAL_BILGISI, hasta_formu
from src.logic.aciklama import neden
from src.logic.cikarim import tani_koy
from src.logic.olgu_uretici import kural_tabanini_yukle
from src.pipeline import MAX_TETKIK_TURU, siradaki_tetkikler, tani_dogru_mu, tetkikleri_ac
from src.senaryo import TANI_PROFILLERI, senaryo_uret

KURAL_DOSYASI = Path(__file__).resolve().parents[3] / "data" / "kurallar.json"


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
        st.session_state.pop("tani_turlari", None)
        st.session_state["tani_gercek_goster"] = False
    hasta = st.session_state.get("tani_hasta")
    if hasta is not None:
        ozet_goster(hasta)
    return hasta


def tur_yap(hasta):
    triyaj = triyaj_yap(hasta)
    esikler, kurallar = kural_tabanini_yukle(KURAL_DOSYASI)
    return {"triyaj": triyaj, "sonuc": tani_koy(hasta, triyaj, esikler, kurallar)}


def cikarim_yap(hasta, kaynak):
    calisma_hastasi = copy.deepcopy(hasta)
    st.session_state["tani_calisma_hasta"] = calisma_hastasi
    st.session_state["tani_turlari"] = [tur_yap(calisma_hastasi)]
    st.session_state["tani_kaynak"] = kaynak
    st.session_state["tani_cikarim_no"] = st.session_state.get("tani_cikarim_no", 0) + 1
    st.session_state["tani_gercek_goster"] = False


def tetkik_turu_yap():
    hasta = st.session_state["tani_calisma_hasta"]
    turlar = st.session_state["tani_turlari"]
    unite, tetkikler = siradaki_tetkikler(turlar[-1]["sonuc"], hasta)
    bekleme = tetkikleri_ac(hasta, st.session_state["tani_gizli_tetkikler"], tetkikler)
    tur = tur_yap(hasta)
    tur["unite"] = unite
    tur["bekleme_sn"] = bekleme
    tur["acilan"] = {ad: getattr(hasta.tetkikler, ad) for ad in tetkikler}
    turlar.append(tur)


def ozet_sonuc(triyaj, sonuc):
    st.subheader("Özet")
    st.write(f"**Ön tanılar:** {', '.join(sonuc.on_tanilar) or 'yok'}")
    st.write(f"**Hedef ünite:** {sonuc.hedef_unite}")
    st.write(f"**Gereken kaynak:** {', '.join(sonuc.gereken_kaynak) or 'yok'}")
    st.write(f"**Bulanık renk → Son renk:** {triyaj.renk} → {sonuc.son_renk}")
    if triyaj.renk != sonuc.son_renk:
        st.caption("Kural tabanı rengi yükseltti.")
    if sonuc.durum == DURUM_KESIN:
        st.success(f"Durum: {sonuc.durum}")
    else:
        st.warning(f"Durum: {sonuc.durum}")


def tetkik_tablosu(istenen_tetkikler):
    st.subheader("İstenen tetkikler (geri zincirleme ile bulundu)")
    if not istenen_tetkikler:
        st.caption("İstenen tetkik yok.")
        return
    satirlar = [{"Tetkik": t.tetkik, "Ünite": t.unite, "Neden": t.neden} for t in istenen_tetkikler]
    st.dataframe(satirlar, hide_index=True)


def olgu_tablosu(adimlar):
    st.subheader("Olgu üretimi (K0)")
    satirlar = [{"Adım": a.adim, "Açıklama": a.metin} for a in adimlar if a.kural == "K0"]
    st.dataframe(satirlar, hide_index=True)


def catisma_metni(catisma_kumesi):
    metin = ", ".join(catisma_kumesi)
    if len(catisma_kumesi) > 1:
        return f"⚠ {metin}"
    return metin


def kural_zinciri_tablosu(adimlar):
    st.subheader("Kural zinciri")
    satirlar = []
    for adim in adimlar:
        if adim.kural == "K0":
            continue
        satirlar.append({
            "Adım": adim.adim,
            "Kural": adim.kural,
            "Kullanılan olgular": ", ".join(adim.kullanilan_olgular),
            "Üretilen": ", ".join(adim.uretilen),
            "Çatışma kümesi": catisma_metni(adim.catisma_kumesi),
            "Açıklama": adim.metin,
        })
    st.dataframe(satirlar, hide_index=True)


def neden_bolumu(sonuc, anahtar):
    st.subheader("Bu sonuca neden ulaşıldı?")
    olgular = sonuc.turetilen_olgular
    if not olgular:
        st.caption("Türetilen olgu yok.")
        return
    varsayilan = 0
    if sonuc.on_tanilar and sonuc.on_tanilar[0] in olgular:
        varsayilan = olgular.index(sonuc.on_tanilar[0])
    olgu = st.selectbox("Olgu", olgular, index=varsayilan, key=anahtar)
    for sira, metin in enumerate(neden(olgu, sonuc.aciklama), start=1):
        st.write(f"{sira}. {metin}")


def sonuclari_goster(triyaj, sonuc, anahtar):
    ozet_sonuc(triyaj, sonuc)
    tetkik_tablosu(sonuc.istenen_tetkikler)
    st.header("Açıklama (ileri zincirleme)")
    olgu_tablosu(sonuc.aciklama)
    kural_zinciri_tablosu(sonuc.aciklama)
    neden_bolumu(sonuc, anahtar)


def tetkik_bilgisi_goster(tur):
    st.info(f"Tetkikler {tur['unite']} ünitesinde yapıldı. Bekleme süresi: {tur['bekleme_sn']} sn")
    sonuclar = ", ".join(f"{ad} = {deger}" for ad, deger in tur["acilan"].items())
    st.write(f"**Açılan tetkik sonuçları:** {sonuclar}")


def turlari_goster(turlar):
    sekmeler = st.tabs([f"{sira}. tur" for sira in range(1, len(turlar) + 1)])
    cikarim_no = st.session_state["tani_cikarim_no"]
    for sira, (sekme, tur) in enumerate(zip(sekmeler, turlar), start=1):
        with sekme:
            if "acilan" in tur:
                tetkik_bilgisi_goster(tur)
            sonuclari_goster(tur["triyaj"], tur["sonuc"], f"tani_neden_{cikarim_no}_{sira}")


def tetkik_butonu_gerekli_mi(turlar):
    if st.session_state["tani_kaynak"] != "senaryo":
        return False
    if turlar[-1]["sonuc"].durum != DURUM_TETKIK_GEREKLI or len(turlar) - 1 >= MAX_TETKIK_TURU:
        return False
    _, tetkikler = siradaki_tetkikler(turlar[-1]["sonuc"], st.session_state["tani_calisma_hasta"])
    return len(tetkikler) > 0


def gercek_tani_ac():
    st.session_state["tani_gercek_goster"] = True


def gercek_tani_bolumu(turlar):
    st.button("Gerçek tanıyı göster", on_click=gercek_tani_ac)
    if not st.session_state["tani_gercek_goster"]:
        return
    gercek = st.session_state["tani_gercek_tani"]
    son_tani = turlar[-1]["sonuc"].on_tanilar
    sistem = son_tani[0] if son_tani else "yok"
    eslesti = "✔" if tani_dogru_mu([tur["sonuc"] for tur in turlar], gercek) else "✘"
    st.write(f"**Gerçek tanı:** {gercek}")
    st.write(f"**Sistemin son ön tanısı:** {sistem}")
    st.write(f"**Eşleşti mi:** {eslesti}")


st.title("Tanı & Açıklama")

kaynak = st.radio("Hasta kaynağı", ["Senaryodan hasta", "Formdan hasta"], horizontal=True)
if kaynak == "Senaryodan hasta":
    hasta = senaryodan_hasta()
else:
    hasta = hasta_formu("tani")
    ozet_goster(hasta)

if st.button("Çıkarım yap"):
    if hasta is None:
        st.warning("Önce bir hasta üret.")
    else:
        cikarim_yap(hasta, "senaryo" if kaynak == "Senaryodan hasta" else "form")

turlar = st.session_state.get("tani_turlari")
if turlar:
    if tetkik_butonu_gerekli_mi(turlar):
        st.button("Tetkikleri yap ve yeniden çıkarım yap", on_click=tetkik_turu_yap)
    turlari_goster(turlar)
    if st.session_state["tani_kaynak"] == "senaryo":
        gercek_tani_bolumu(turlar)

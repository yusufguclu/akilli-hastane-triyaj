import random

import matplotlib.pyplot as plt
import streamlit as st

from src.adversarial.oyun import PAS
from src.core.graf import Graf
from src.gui.cizim import harita_ciz
from src.gui.hasta_formu import hasta_formu
from src.gui.hasta_ozeti import kompakt_ozet_goster
from src.gui.kalici import deger_yaz, kalici
from src.gui.ornek_veri import eksikleri_doldur
from src.pipeline import hasta_yolculugu, tani_dogru_mu, toplam_sure_hesapla
from src.senaryo import TANI_PROFILLERI, hastane_durumu_uret, senaryo_uret

graf_bilgisi = Graf()
kenarlar = graf_bilgisi.kenarlar
KENAR_SECENEKLERI = list(range(len(kenarlar)))


def kenar_metni(sira):
    kenar = kenarlar[sira]
    return f"{kenar['a']} – {kenar['b']} ({kenar['tur']}, {kenar['maliyet']} sn)"


def yeni_tohum():
    deger_yaz("senaryo_tohum", random.randint(0, 9999))


def rastgele_girdileri_al(kolonlar):
    c1, c2, c3 = kolonlar
    tani = kalici(c1.selectbox, "senaryo_tani", "rastgele", "Tanı", ["rastgele"] + list(TANI_PROFILLERI))
    tohum = kalici(c2.number_input, "senaryo_tohum", 42, "Tohum", min_value=0, step=1)
    c3.button("🎲 Yeni tohum", on_click=yeni_tohum, use_container_width=True)
    return tani, int(tohum)


def kapali_kenar_ciftleri():
    return [(kenarlar[sira]["a"], kenarlar[sira]["b"]) for sira in st.session_state["senaryo_kapali"]]


def rastgele_calistir(tani, tohum, kapali):
    gercek = None if tani == "rastgele" else tani
    hasta, gizli, gercek_tani = senaryo_uret(tohum, gercek)
    return hasta_yolculugu(hasta, gizli, gercek_tani, hastane_durumu_uret(tohum), kapali)


def gercek_tani_ac():
    st.session_state["senaryo_gercek_goster"] = True


def baslik(ad, alan, doldurulan):
    if alan in doldurulan:
        return f"{ad} (örnek)"
    return ad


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
    aciklama = f"{bacak.amac} · {maliyet:g} sn"
    if bacak.bekleme_sn:
        aciklama += f" (+ bekleme {bacak.bekleme_sn} sn)"
    nokta = ":green[●]" if kalin else ":blue[●]"
    return f"- {nokta} **{daire_numarasi(sira)} {bacak.nereden} → {bacak.nereye}** · :gray[{aciklama}]"


def tur_satiri(sira, tani):
    on_tani = ", ".join(tani.on_tanilar) or "yok"
    return f":violet[●] **{sira}. çıkarım turu** · :gray[{tani.durum} · ön tanı: {on_tani}]"


def bacak_secimi(adet):
    if adet == 1:
        return 1
    return kalici(st.slider, f"senaryo_bacak_{st.session_state['senaryo_no']}", 1, "Bacak", 1, adet)


def harita_goster(sonuc, sira):
    yollar = [bacak_yolu(bacak) for bacak in sonuc.yolculuk[:sira]]
    fig = harita_ciz(graf_bilgisi, yollar[-1], sonuc.kapali_kenarlar, onceki_yollar=yollar[:-1])
    st.pyplot(fig)
    plt.close(fig)


RENK_ROZETLERI = {
    "YESIL": ("#15803D", "#FFFFFF", "YEŞİL"),
    "SARI": ("#FACC15", "#111827", "SARI"),
    "KIRMIZI": ("#B91C1C", "#FFFFFF", "KIRMIZI"),
}


def renk_rozeti(renk, yazi):
    zemin, metin, ad = RENK_ROZETLERI[renk]
    return (f'<span style="background:{zemin};color:{metin};border-radius:6px;padding:3px 12px;'
            f'font-weight:700">{ad}{yazi}</span>')


def triyaj_kutusu(triyaj, doldurulan, son_renk=None):
    with st.container(border=True):
        st.markdown("#### " + baslik("Triyaj", "triyaj", doldurulan))
        rozet = renk_rozeti(triyaj.renk, f" · {triyaj.aciliyet:.1f}")
        if son_renk and son_renk != triyaj.renk:
            rozet += " → " + renk_rozeti(son_renk, "")
        st.markdown(rozet, unsafe_allow_html=True)


def tani_kutusu(tani_gecmisi, doldurulan):
    with st.container(border=True):
        st.markdown("#### " + baslik("Tanı", "tani_gecmisi", doldurulan))
        for sira, tani in enumerate(tani_gecmisi, start=1):
            st.write(f"**{sira}. tur:** {tani.durum} · ön tanılar: {', '.join(tani.on_tanilar) or 'yok'}")
            if tani.istenen_tetkikler:
                istenenler = ", ".join(f"{t.tetkik} ({t.unite})" for t in tani.istenen_tetkikler)
                st.write(f"İstenen tetkikler: {istenenler}")
        son = tani_gecmisi[-1]
        st.write(f"**Hedef ünite:** {son.hedef_unite} · **Son renk:** {son.son_renk}")
        st.caption("Ayrıntılı açıklama için Tanı & Açıklama sayfası")


def vaka_adi(vaka_id, hasta_id):
    if vaka_id == hasta_id:
        return "Bu hasta"
    if isinstance(vaka_id, str):
        return f"Planlı operasyon {vaka_id}"
    return f"Acil vaka {vaka_id}"


def hamle_yazisi(hamle, hasta_id):
    if hamle is None:
        return "Hamle yok (oyun başlangıçta bitmiş)"
    if hamle == PAS:
        return "PAS"
    if isinstance(hamle, str):
        return hamle
    return f"{vaka_adi(hamle.id, hasta_id)} (aciliyet {hamle.aciliyet:g}, {' + '.join(hamle.gereken_kaynak)})"


def kaynak_kutusu(karar, hasta_id, doldurulan):
    with st.container(border=True):
        st.markdown("#### " + baslik("Kaynak kararı", "kaynak_karari", doldurulan))
        if karar is None:
            st.write("Kaynak gerekmedi.")
            return
        if "kaynak_karari" not in doldurulan:
            if hasta_id in karar.atamalar:
                st.success("Bu hasta kaynak aldı: " + " + ".join(karar.atamalar[hasta_id]))
            else:
                st.warning("Bu hasta kaynak alamadı; yine de hedef üniteye gönderildi.")
        st.write(f"**İlk hamle:** {hamle_yazisi(karar.en_iyi_hamle, hasta_id)}")
        if karar.atamalar:
            atamalar = " · ".join(f"{vaka_adi(vaka_id, hasta_id)}: {' + '.join(kaynaklar)}"
                                  for vaka_id, kaynaklar in karar.atamalar.items())
            st.write(f"**Oyun sonundaki atamalar:** {atamalar}")
        ist = karar.istatistik
        if ist is not None:
            st.write(f"Minimax düğüm: {ist.minimax_dugum_sayisi} · α-β düğüm: {ist.alfabeta_dugum_sayisi} · "
                     f"tasarruf: %{ist.tasarruf_yuzdesi}")


def zaman_cizelgesi(sonuc, doldurulan):
    st.markdown("#### Hasta yolculuğu")
    sira = bacak_secimi(len(sonuc.yolculuk))
    with st.container(border=True):
        st.markdown("#### " + baslik("Rota", "yolculuk", doldurulan))
        harita_goster(sonuc, sira)
    satirlar = [bacak_satiri(i, bacak, i == sira) for i, bacak in enumerate(sonuc.yolculuk[:sira], start=1)]
    st.markdown("\n".join(satirlar))
    for no, tani in enumerate(sonuc.tani_gecmisi, start=1):
        st.markdown(tur_satiri(no, tani))


def sag_taraf(sonuc, doldurulan):
    triyaj_kutusu(sonuc.triyaj, doldurulan, sonuc.tani_gecmisi[-1].son_renk)
    tani_kutusu(sonuc.tani_gecmisi, doldurulan)
    kaynak_kutusu(sonuc.kaynak_karari, sonuc.hasta.id, doldurulan)


def yolculuk_bolumu(sonuc, doldurulan):
    sol, sag = st.columns([2, 1])
    with sol:
        zaman_cizelgesi(sonuc, doldurulan)
    with sag:
        sag_taraf(sonuc, doldurulan)


def toplam_sure_goster(sonuc):
    if sonuc.toplam_sure_sn:
        st.metric("Toplam süre", f"{sonuc.toplam_sure_sn} sn")
    else:
        st.metric("Toplam süre", f"{toplam_sure_hesapla(sonuc.yolculuk)} sn")
        st.caption("Bacakların yol maliyeti ve bekleme sürelerinin toplamı (örnek veri).")


def alt_satir(sonuc, doldurulan):
    toplam_sure_goster(sonuc)
    if sonuc.gercek_tani is not None:
        gercek_tani_bolumu(sonuc, doldurulan)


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
        st.caption("Sistem tanısı örnek veri olduğu için karşılaştırma anlamlı değil.")


st.title("Senaryo (Ana Demo)")
st.caption("Rastgele bir acil vaka üret; triyaj, tanı, kaynak ve rota adım adım görünsün.")

st.session_state.setdefault("senaryo_no", 0)
st.session_state.setdefault("senaryo_gercek_goster", False)

kaynak = kalici(st.radio, "senaryo_kaynak", "Rastgele senaryo", "Hasta kaynağı",
                ["Rastgele senaryo", "Formdan hasta"], horizontal=True)
if kaynak == "Rastgele senaryo":
    tani, tohum = rastgele_girdileri_al(st.columns([3, 2, 2], vertical_alignment="bottom"))
else:
    form_hastasi = hasta_formu("senaryo")
kapali_kolonu, calistir_kolonu = st.columns([4, 2], vertical_alignment="bottom")

kalici(kapali_kolonu.multiselect, "senaryo_kapali", [], "Kapalı kenarlar", KENAR_SECENEKLERI,
       format_func=kenar_metni, placeholder="Kapatılacak kenarları seç")

if calistir_kolonu.button("Senaryoyu çalıştır", type="primary", use_container_width=True):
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
    kompakt_ozet_goster(sonuc.hasta)
    yolculuk_bolumu(sonuc, doldurulan)
    alt_satir(sonuc, doldurulan)

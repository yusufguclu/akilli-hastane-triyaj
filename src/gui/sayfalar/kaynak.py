import matplotlib.pyplot as plt
import streamlit as st

from src.adversarial.alfabeta import budama_analizi
from src.adversarial.oyun import PAS
from src.core.modeller import AcilVaka, KaynakDurumu, PlanliOperasyon
from src.gui.cizim import dugum_cubuk_grafigi, tasarruf_cizgi_grafigi
from src.gui.kalici import kalici
from src.gui.kiyaslama import kiyaslama_oku
from src.senaryo import hastane_durumu_uret

YBU = "YBU_YATAGI"
AMELIYAT = "AMELIYATHANE+CERRAHI_EKIP"


def kaynak_metni(kaynak_listesi):
    return "+".join(kaynak_listesi)


def kaynak_listesi_yap(metin):
    return metin.split("+")


def buyuk_ornek():
    veri = kiyaslama_oku()["kaynak"]
    acil_vakalar = [AcilVaka(v["id"], float(v["aciliyet"]), v["gereken_kaynak"])
                    for v in veri["acil_vakalar"]]
    planli_operasyonlar = [PlanliOperasyon(v["id"], float(v["oncelik"]), v["gereken_kaynak"])
                           for v in veri["planli_operasyonlar"]]
    return KaynakDurumu(veri["ybu"], veri["ameliyathane"], veri["cerrahi_ekip"],
                        acil_vakalar, planli_operasyonlar)


def hastane_durumunu_sec():
    secim = kalici(st.radio, "kaynak_durum", "Büyük örnek", "Hastane durumu",
                   ["Büyük örnek", "Rastgele (tohumlu)"], horizontal=True)
    if secim == "Büyük örnek":
        return buyuk_ornek(), "buyuk"
    tohum = int(kalici(st.number_input, "kaynak_tohum", 7, "Tohum", min_value=0, step=1))
    return hastane_durumu_uret(tohum), f"rastgele{tohum}"


def acil_satirlari(durum):
    return [{"id": v.id, "aciliyet": v.aciliyet, "gereken_kaynak": kaynak_metni(v.gereken_kaynak)}
            for v in durum.acil_vakalar]


def planli_satirlari(durum):
    return [{"id": v.id, "oncelik": v.oncelik, "gereken_kaynak": kaynak_metni(v.gereken_kaynak)}
            for v in durum.planli_operasyonlar]


def tablo_goster(baslik, satirlar, anahtar):
    st.subheader(baslik)
    secenekler = st.column_config.SelectboxColumn(
        "Gereken kaynak", options=[YBU, AMELIYAT], required=True)
    return st.data_editor(satirlar, num_rows="dynamic", key=anahtar,
                          column_config={"gereken_kaynak": secenekler})


def satir_tam_mi(satir):
    return all(deger is not None for deger in satir.values())


def acil_vakalari_kur(satirlar):
    vakalar = []
    for satir in satirlar:
        if satir_tam_mi(satir):
            vakalar.append(AcilVaka(int(satir["id"]), float(satir["aciliyet"]),
                                    kaynak_listesi_yap(satir["gereken_kaynak"])))
    return vakalar


def planli_operasyonlari_kur(satirlar):
    operasyonlar = []
    for satir in satirlar:
        if satir_tam_mi(satir):
            operasyonlar.append(PlanliOperasyon(str(satir["id"]), float(satir["oncelik"]),
                                                kaynak_listesi_yap(satir["gereken_kaynak"])))
    return operasyonlar


def hamle_metni(hamle):
    if hamle is None:
        return "Hamle yok (oyun başlangıçta bitmiş)"
    if hamle == PAS:
        return "PAS"
    return f"Acil vaka {hamle.id} (aciliyet {hamle.aciliyet}, kaynak {kaynak_metni(hamle.gereken_kaynak)})"


def grafigi_goster(fig):
    st.pyplot(fig)
    plt.close(fig)


def sonuclari_goster(sonuc):
    st.subheader("Sonuç")
    st.write(f"**En iyi hamle:** {hamle_metni(sonuc['en_iyi_hamle'])}")
    st.write(f"**Minimax değeri:** {sonuc['deger']}")
    ayni = "✔" if sonuc["ayni_karar_mi"] else "✘"
    st.write(f"**Minimax ile aynı karar:** {ayni}")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Minimax düğüm sayısı", sonuc["minimax_dugum_sayisi"])
    k2.metric("α-β düğüm sayısı", sonuc["alfabeta_dugum_sayisi"])
    k3.metric("Budanan düğüm", sonuc["budanan_dugum_sayisi"])
    k4.metric("Tasarruf", f"{sonuc['tasarruf_yuzdesi']} %")
    st.caption(f"Süre: Minimax {sonuc['minimax_sure_ms']:.2f} ms, α-β {sonuc['alfabeta_sure_ms']:.2f} ms")


def tasarruf_listesi(durum, sirali):
    return [budama_analizi(durum, derinlik, sirali)["tasarruf_yuzdesi"] for derinlik in range(1, 11)]


st.title("Kaynak Oyunu")
st.caption("MAX = Acil Triyaj Masası, MIN = Planlı Operasyon Yönetimi. "
           "Sıfır toplamlı oyun: fayda = MAX puanı − MIN puanı.")

hastane, anahtar = hastane_durumunu_sec()

s1, s2, s3 = st.columns(3)
ybu = kalici(s1.number_input, f"ybu_{anahtar}", hastane.bos_ybu_yatagi,
             "Boş YBÜ yatağı", min_value=0, max_value=20)
ameliyathane = kalici(s2.number_input, f"ameliyathane_{anahtar}", hastane.bos_ameliyathane,
                      "Boş ameliyathane", min_value=0, max_value=20)
ekip = kalici(s3.number_input, f"ekip_{anahtar}", hastane.musait_cerrahi_ekip,
              "Müsait cerrahi ekip", min_value=0, max_value=20)

t1, t2 = st.columns(2)
with t1:
    acil_satirlar = tablo_goster("Acil vakalar", acil_satirlari(hastane), f"acil_{anahtar}")
with t2:
    planli_satirlar = tablo_goster("Planlı operasyonlar", planli_satirlari(hastane), f"planli_{anahtar}")

durum = KaynakDurumu(int(ybu), int(ameliyathane), int(ekip),
                     acil_vakalari_kur(acil_satirlar), planli_operasyonlari_kur(planli_satirlar))

derinlik = kalici(st.slider, "kaynak_derinlik", kiyaslama_oku()["kaynak"]["derinlik"], "Derinlik sınırı", 1, 10)
sirali = kalici(st.checkbox, "kaynak_sirali", False, "Sıralı hamle (move ordering)")

sirasiz_sonuc = budama_analizi(durum, derinlik, False)
sirali_sonuc = budama_analizi(durum, derinlik, True)
sonuclari_goster(sirali_sonuc if sirali else sirasiz_sonuc)

st.subheader("Karşılaştırma")
g1, g2 = st.columns(2)
with g1:
    grafigi_goster(dugum_cubuk_grafigi(sirasiz_sonuc["minimax_dugum_sayisi"],
                                       sirasiz_sonuc["alfabeta_dugum_sayisi"],
                                       sirali_sonuc["alfabeta_dugum_sayisi"]))
with g2:
    grafigi_goster(tasarruf_cizgi_grafigi(list(range(1, 11)),
                                          tasarruf_listesi(durum, False),
                                          tasarruf_listesi(durum, True)))

import matplotlib.pyplot as plt
import streamlit as st

from src.core.graf import Graf
from src.gui.cizim import harita_ciz, karsilastirma_cubuk_grafikleri
from src.gui.kalici import deger_yaz, gecersizse_sifirla, kalici
from src.gui.kiyaslama import SUTUNLAR, csv_metni, kiyaslama_oku
from src.search.bilgisiz import bfs, dfs, ids, ucs

try:
    from src.search import bilgili
    from src.search.sezgisel import manhattan_sezgisel, sld_sezgisel
except ImportError:
    bilgili = None

BILGISIZ = {"BFS": bfs, "DFS": dfs, "IDS": ids, "UCS": ucs}
BILGILI_FONKSIYON_ADLARI = {"Greedy": "greedy", "A*": "astar"}   # bilgili.py'deki adlar
ALGORITMALAR = ["BFS", "DFS", "IDS", "UCS", "Greedy", "A*"]

graf_bilgisi = Graf()
dugum_idleri = list(graf_bilgisi.dugumler)
kenarlar = graf_bilgisi.kenarlar
KENAR_SECENEKLERI = list(range(len(kenarlar)))


def dugum_metni(dugum_id):
    return f"{graf_bilgisi.dugum(dugum_id)['ad']} ({dugum_id})"


def kenar_metni(sira):
    kenar = kenarlar[sira]
    return f"{kenar['a']} – {kenar['b']} ({kenar['tur']}, {kenar['maliyet']} sn)"


def kenar_secenegi(a, b):
    for secenek in KENAR_SECENEKLERI:
        if {kenarlar[secenek]["a"], kenarlar[secenek]["b"]} == {a, b}:
            return secenek


def asansor_arizasi_ekle():
    secenek = kenar_secenegi("ASN_A_K1", "ASN_A_K2")
    secili = st.session_state["arama_kapali"]
    if secenek not in secili:
        deger_yaz("arama_kapali", secili + [secenek])


def bilgili_fonksiyon(algoritma):
    if bilgili is None:
        return None
    return getattr(bilgili, BILGILI_FONKSIYON_ADLARI[algoritma], None)


def bilgili_calistir(ad, graf, baslangic, hedef, sezgisel):
    if sezgisel == "SLD":
        h = sld_sezgisel(graf, hedef)
    else:
        h = manhattan_sezgisel(graf, hedef)
    sonuc = bilgili_fonksiyon(ad)(graf, baslangic, hedef, h)
    sonuc.sezgisel = sezgisel
    return sonuc


def algoritma_secimi():
    secilenler = []
    kolonlar = st.columns(len(ALGORITMALAR))
    for kolon, ad in zip(kolonlar, ALGORITMALAR):
        hazir = ad in BILGISIZ or bilgili_fonksiyon(ad) is not None
        with kolon:
            if kalici(st.checkbox, f"algo_{ad}", hazir, ad, disabled=not hazir):
                secilenler.append(ad)
            if not hazir:
                st.caption("Rol 4'ün modülü bekleniyor")
    return secilenler


def yeni_graf(kapali_siralar):
    graf = Graf()
    for sira in kapali_siralar:
        graf.kenar_kapat(kenarlar[sira]["a"], kenarlar[sira]["b"])
    return graf


def algoritma_calistir(ad, baslangic, hedef, sezgisel, kapali_siralar):
    graf = yeni_graf(kapali_siralar)
    if ad in BILGISIZ:
        return BILGISIZ[ad](graf, baslangic, hedef)
    return bilgili_calistir(ad, graf, baslangic, hedef, sezgisel)


def tablo_satirlari(sonuclar):
    satirlar = []
    for sonuc in sonuclar:
        satirlar.append({
            "Algoritma": sonuc.algoritma,
            "Bulundu": "Evet" if sonuc.bulundu else "Hayır",
            "Yol uzunluğu (düğüm)": len(sonuc.yol),
            "Maliyet (sn)": sonuc.maliyet if sonuc.bulundu else None,
            "Genişletilen düğüm": sonuc.genisletilen_dugum_sayisi,
            "Süre (ms)": round(sonuc.sure_ms, 3),
            "Yol": " → ".join(sonuc.yol),
        })
    return satirlar


def grafikleri_goster(sonuclar):
    fig = karsilastirma_cubuk_grafikleri(
        [s.algoritma for s in sonuclar],
        [s.maliyet for s in sonuclar],
        [s.genisletilen_dugum_sayisi for s in sonuclar],
    )
    st.pyplot(fig)
    plt.close(fig)


def haritayi_goster(sonuclar):
    st.subheader("Harita")
    adlar = [sonuc.algoritma for sonuc in sonuclar]
    gecersizse_sifirla("arama_harita_algoritma", adlar)
    secilen = kalici(st.selectbox, "arama_harita_algoritma", adlar[0],
                     "Haritada yolu gösterilecek algoritma", adlar)
    sonuc = sonuclar[adlar.index(secilen)]
    if not sonuc.bulundu:
        st.warning("Bu algoritma yol bulamadı.")
    fig = harita_ciz(graf_bilgisi, sonuc.yol, st.session_state["arama_sonuc_kapali"])
    st.pyplot(fig)
    plt.close(fig)


def eleman_metni(eleman):
    if eleman.h is None:
        return f"{eleman.dugum}({eleman.g:g})"
    f = eleman.f if eleman.f is not None else eleman.g + eleman.h
    return f"{eleman.dugum} {eleman.g:g} + {eleman.h:g} = {f:g}"


def liste_metni(elemanlar):
    if not elemanlar:
        return "-"
    return ", ".join(eleman_metni(eleman) for eleman in elemanlar)


def adim_tablosu(adimlar):
    satirlar = []
    for sira, adim in enumerate(adimlar, start=1):
        satirlar.append({
            "Adım": sira,
            "Genişletilen": adim.genisletilen,
            "OPEN": liste_metni(adim.open_list),
            "CLOSED": ", ".join(adim.closed_list),
        })
    return satirlar


def adim_secimi(adet, ad):
    if adet == 1:
        return 1
    anahtar = f"arama_adim_{st.session_state['arama_no']}_{ad}_{adet}"
    return kalici(st.slider, anahtar, 1, "Adım", 1, adet)


def adim_adim_goster(sonuclar):
    st.subheader("Adım adım")
    adlar = [sonuc.algoritma for sonuc in sonuclar]
    gecersizse_sifirla("arama_adim_algoritma", adlar)
    secilen = kalici(st.selectbox, "arama_adim_algoritma", adlar[0], "Algoritma", adlar)
    adimlar = sonuclar[adlar.index(secilen)].adimlar
    if not adimlar:
        st.info("Bu algoritma için adım kaydı yok.")
        return

    sira = adim_secimi(len(adimlar), secilen)
    adim = adimlar[sira - 1]
    st.write(f"**Genişletilen:** {adim.genisletilen}")
    st.write(f"**OPEN:** {liste_metni(adim.open_list)}")
    st.write(f"**CLOSED:** {', '.join(adim.closed_list)}")

    with st.expander("Tüm adımlar"):
        st.dataframe(adim_tablosu(adimlar), hide_index=True)


def kullanilabilir_algoritmalar():
    return [ad for ad in ALGORITMALAR if ad in BILGISIZ or bilgili_fonksiyon(ad) is not None]


def rota_calistir(rota, ad, sezgisel):
    graf = Graf()
    for a, b in rota["kapali_kenarlar"]:
        graf.kenar_kapat(a, b)
    if ad in BILGISIZ:
        return BILGISIZ[ad](graf, rota["baslangic"], rota["hedef"])
    return bilgili_calistir(ad, graf, rota["baslangic"], rota["hedef"], sezgisel)


def kiyaslama_satirlari(sezgisel):
    satirlar = []
    for rota in kiyaslama_oku()["rotalar"]:
        for ad in kullanilabilir_algoritmalar():
            sonuc = rota_calistir(rota, ad, sezgisel)
            satirlar.append({
                SUTUNLAR[0]: rota["ad"],
                SUTUNLAR[1]: ad,
                SUTUNLAR[2]: sonuc.maliyet if sonuc.bulundu else None,
                SUTUNLAR[3]: sonuc.genisletilen_dugum_sayisi,
                SUTUNLAR[4]: round(sonuc.sure_ms, 3),
            })
    return satirlar


def kiyaslama_bolumu(sezgisel):
    with st.expander("Kıyaslama setini çalıştır"):
        if st.button("Kıyaslamayı çalıştır"):
            st.session_state["kiyaslama_satirlari"] = kiyaslama_satirlari(sezgisel)
        satirlar = st.session_state.get("kiyaslama_satirlari")
        if satirlar:
            st.dataframe(satirlar, hide_index=True)
            st.download_button("CSV olarak indir", csv_metni(satirlar).encode("utf-8-sig"),
                               file_name="kiyaslama.csv", mime="text/csv")


st.title("Arama Laboratuvarı")

st.session_state.setdefault("arama_no", 0)

k1, k2 = st.columns(2)
baslangic = kalici(k1.selectbox, "arama_baslangic", "AMBULANS_RAMPASI", "Başlangıç",
                   dugum_idleri, format_func=dugum_metni)
hedef = kalici(k2.selectbox, "arama_hedef", "AMELIYATHANE", "Hedef",
               dugum_idleri, format_func=dugum_metni)

kalici(st.multiselect, "arama_kapali", [], "Kapalı kenarlar", KENAR_SECENEKLERI,
       format_func=kenar_metni, placeholder="Kapatılacak kenarları seç")
st.button("Örnek: A asansörü arızalı", on_click=asansor_arizasi_ekle)

sezgisel = kalici(st.selectbox, "arama_sezgisel", "MANHATTAN",
                  "Sezgisel (yalnızca Greedy ve A* kullanır)", ["MANHATTAN", "SLD"])

secilenler = algoritma_secimi()

if st.button("Çalıştır", type="primary"):
    st.session_state["arama_no"] += 1
    st.session_state["arama_sonuclari"] = [
        algoritma_calistir(ad, baslangic, hedef, sezgisel, st.session_state["arama_kapali"])
        for ad in secilenler
    ]
    st.session_state["arama_sonuc_kapali"] = [
        (kenarlar[sira]["a"], kenarlar[sira]["b"]) for sira in st.session_state["arama_kapali"]
    ]

sonuclar = st.session_state.get("arama_sonuclari")
if sonuclar:
    st.subheader("Karşılaştırma")
    st.dataframe(tablo_satirlari(sonuclar), hide_index=True)
    grafikleri_goster(sonuclar)
    haritayi_goster(sonuclar)
    adim_adim_goster(sonuclar)

kiyaslama_bolumu(sezgisel)

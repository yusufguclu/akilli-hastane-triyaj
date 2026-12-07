import matplotlib.pyplot as plt
import streamlit as st

from src.core.graf import Graf
from src.gui.cizim import harita_ciz, karsilastirma_cubuk_grafikleri
from src.search.bilgisiz import bfs, dfs, ids, ucs

try:
    from src.search import bilgili
except ImportError:
    bilgili = None

BILGISIZ = {"BFS": bfs, "DFS": dfs, "IDS": ids, "UCS": ucs}
BILGILI_FONKSIYON_ADLARI = {"Greedy": "greedy", "A*": "astar"}   # bilgili.py'deki adlar
ALGORITMALAR = ["BFS", "DFS", "IDS", "UCS", "Greedy", "A*"]

graf_bilgisi = Graf()
dugum_idleri = list(graf_bilgisi.dugumler)
kenarlar = graf_bilgisi.kenarlar


def dugum_metni(dugum_id):
    return f"{graf_bilgisi.dugum(dugum_id)['ad']} ({dugum_id})"


def kenar_metni(sira):
    kenar = kenarlar[sira]
    return f"{kenar['a']} – {kenar['b']} ({kenar['tur']}, {kenar['maliyet']} sn)"


def kenar_sirasi(a, b):
    for sira, kenar in enumerate(kenarlar):
        if {kenar["a"], kenar["b"]} == {a, b}:
            return sira


def asansor_arizasi_ekle():
    sira = kenar_sirasi("ASN_A_K1", "ASN_A_K2")
    secili = st.session_state["kapali_secim"]
    if sira not in secili:
        st.session_state["kapali_secim"] = secili + [sira]


def bilgili_fonksiyon(algoritma):
    if bilgili is None:
        return None
    return getattr(bilgili, BILGILI_FONKSIYON_ADLARI[algoritma], None)


def algoritma_secimi():
    secilenler = []
    kolonlar = st.columns(len(ALGORITMALAR))
    for kolon, ad in zip(kolonlar, ALGORITMALAR):
        hazir = ad in BILGISIZ or bilgili_fonksiyon(ad) is not None
        with kolon:
            if st.checkbox(ad, value=hazir, disabled=not hazir, key=f"algo_{ad}"):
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
    return bilgili_fonksiyon(ad)(graf, baslangic, hedef, sezgisel)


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
    secilen = st.selectbox("Haritada yolu gösterilecek algoritma", adlar)
    sonuc = sonuclar[adlar.index(secilen)]
    if not sonuc.bulundu:
        st.warning("Bu algoritma yol bulamadı.")
    fig = harita_ciz(graf_bilgisi, sonuc.yol, st.session_state["arama_kapali"])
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
    return st.slider("Adım", 1, adet, 1, key=f"adim_{ad}_{adet}")


def adim_adim_goster(sonuclar):
    st.subheader("Adım adım")
    adlar = [sonuc.algoritma for sonuc in sonuclar]
    secilen = st.selectbox("Algoritma", adlar, key="adim_algoritma")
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


st.title("Arama Laboratuvarı")

st.session_state.setdefault("kapali_secim", [])

k1, k2 = st.columns(2)
baslangic = k1.selectbox("Başlangıç", dugum_idleri, format_func=dugum_metni,
                         index=dugum_idleri.index("AMBULANS_RAMPASI"))
hedef = k2.selectbox("Hedef", dugum_idleri, format_func=dugum_metni,
                     index=dugum_idleri.index("AMELIYATHANE"))

st.multiselect("Kapalı kenarlar", range(len(kenarlar)), format_func=kenar_metni, key="kapali_secim")
st.button("Örnek: A asansörü arızalı", on_click=asansor_arizasi_ekle)

sezgisel = st.selectbox("Sezgisel (yalnızca Greedy ve A* kullanır)", ["MANHATTAN", "SLD"])

secilenler = algoritma_secimi()

if st.button("Çalıştır", type="primary"):
    st.session_state["arama_sonuclari"] = [
        algoritma_calistir(ad, baslangic, hedef, sezgisel, st.session_state["kapali_secim"])
        for ad in secilenler
    ]
    st.session_state["arama_kapali"] = [
        (kenarlar[sira]["a"], kenarlar[sira]["b"]) for sira in st.session_state["kapali_secim"]
    ]

sonuclar = st.session_state.get("arama_sonuclari")
if sonuclar:
    st.subheader("Karşılaştırma")
    st.dataframe(tablo_satirlari(sonuclar), hide_index=True)
    grafikleri_goster(sonuclar)
    haritayi_goster(sonuclar)
    adim_adim_goster(sonuclar)

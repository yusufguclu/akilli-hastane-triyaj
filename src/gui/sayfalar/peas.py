from pathlib import Path

import streamlit as st

PEAS_DOSYASI = Path(__file__).resolve().parents[3] / "docs" / "PEAS.md"


def bolumlere_ayir(metin):
    bolumler = {}
    baslik = None
    for satir in metin.splitlines():
        if satir.startswith("## "):
            baslik = satir[3:].strip()
            bolumler[baslik] = []
        elif baslik is not None:
            bolumler[baslik].append(satir)
    return {baslik: "\n".join(satirlar) for baslik, satirlar in bolumler.items()}


st.title("Ajan & PEAS")

if not PEAS_DOSYASI.exists():
    st.error(f"PEAS belgesi bulunamadı: {PEAS_DOSYASI}")
else:
    bolumler = bolumlere_ayir(PEAS_DOSYASI.read_text(encoding="utf-8"))
    if not bolumler:
        st.warning("PEAS belgesinde '## ' ile başlayan bölüm yok.")
    else:
        sekmeler = st.tabs(list(bolumler))
        for sekme, govde in zip(sekmeler, bolumler.values()):
            with sekme:
                st.markdown(govde)

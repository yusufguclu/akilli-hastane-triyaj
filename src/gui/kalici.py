import streamlit as st


def kaydet(ad):
    st.session_state[ad] = st.session_state["_" + ad]


def deger_yaz(ad, deger):
    st.session_state[ad] = deger
    st.session_state["_" + ad] = deger


def kalici(widget, ad, varsayilan, *parametreler, **ayarlar):
    st.session_state.setdefault(ad, varsayilan)
    st.session_state["_" + ad] = st.session_state[ad]
    return widget(*parametreler, key="_" + ad, on_change=kaydet, args=(ad,), **ayarlar)


def gecersizse_sifirla(ad, secenekler):
    if st.session_state.get(ad) not in secenekler:
        st.session_state.pop(ad, None)

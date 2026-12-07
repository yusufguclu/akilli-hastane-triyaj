import streamlit as st


def renkli_kutu(renk, aciliyet):
    mesaj = f"Triyaj rengi: {renk} (aciliyet {aciliyet:.2f})"
    if renk == "YESIL":
        st.success(mesaj)
    elif renk == "SARI":
        st.warning(mesaj)
    else:
        st.error(mesaj)

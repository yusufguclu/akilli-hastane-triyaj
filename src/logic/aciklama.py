
def neden(olgu, adimlar):
    aranan_olgular = {olgu}
    aciklamalar = []

    for adim in reversed(adimlar):
        bulunanlar = aranan_olgular.intersection(adim.uretilen)

        if not bulunanlar:
            continue

        kosullar = ", ".join(adim.kullanilan_olgular)
        sonuclar = ", ".join(adim.uretilen)

        aciklamalar.append(
            f"{adim.kural}: {kosullar} -> {sonuclar}. {adim.metin}"
        )

        aranan_olgular.difference_update(bulunanlar)

        for kosul in adim.kullanilan_olgular:
            if not kosul.startswith("!"):
                aranan_olgular.add(kosul)

    return aciklamalar


def nasil(olgu, adimlar):
    aciklamalar = []

    for adim in adimlar:
        kosullar = ", ".join(adim.kullanilan_olgular)
        sonuclar = ", ".join(adim.uretilen)

        metin = (
            f"Adim {adim.adim}: {adim.kural} | "
            f"{kosullar} -> {sonuclar}. {adim.metin}"
        )

        if len(adim.catisma_kumesi) > 1:
            adaylar = ", ".join(adim.catisma_kumesi)
            metin += (
                f" Catisma kumesi: {adaylar}. "
                f"Secilen kural: {adim.kural}."
            )

        aciklamalar.append(metin)

    return aciklamalar

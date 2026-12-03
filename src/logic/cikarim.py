from src.core.modeller import CikarimAdimi
def catisma_coz(catisma_kumesi):
    if not catisma_kumesi:
        return None

    secilen = catisma_kumesi[0]

    for kural in catisma_kumesi:
        if kural["oncelik"] > secilen["oncelik"]:
            secilen = kural

        elif kural["oncelik"] == secilen["oncelik"]:
            if len(kural["kosullar"]) > len(secilen["kosullar"]):
                secilen = kural

    return secilen

def kosullar_saglandi(kosullar, calisma_alani):
    for kosul in kosullar:
        if kosul.startswith("!"):
            if kosul[1:] in calisma_alani:
                return False
        elif kosul not in calisma_alani:
            return False

    return True


def ileri_zincirleme(olgular, kurallar):
    calisma_alani = set(olgular)
    ateslenen_kurallar = set()
    adimlar = []

    while True:
        catisma_kumesi = []

        for kural in kurallar:
            if kural["id"] in ateslenen_kurallar:
                continue

            if not kosullar_saglandi(kural["kosullar"], calisma_alani):
                continue

            if set(kural["sonuclar"]).issubset(calisma_alani):
                continue

            catisma_kumesi.append(kural)

        if not catisma_kumesi:
            break

        secilen = catisma_coz(catisma_kumesi)
        uretilen = []

        for sonuc in secilen["sonuclar"]:
            if sonuc not in calisma_alani:
                calisma_alani.add(sonuc)
                uretilen.append(sonuc)

        ateslenen_kurallar.add(secilen["id"])

        adimlar.append(CikarimAdimi(
            adim=len(adimlar) + 1,
            kural=secilen["id"],
            kullanilan_olgular=list(secilen["kosullar"]),
            uretilen=uretilen,
            catisma_kumesi=[k["id"] for k in catisma_kumesi],
            metin=secilen["aciklama"]
        ))

    return calisma_alani, adimlar

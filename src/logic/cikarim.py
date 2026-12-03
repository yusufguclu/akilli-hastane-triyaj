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

def geri_zincirleme(hipotez, olgular, kurallar, eksikler):

    def kanitla(hedef, ziyaret_edilenler):
        if hedef in olgular:
            return True, [], []

        if hedef.startswith("!"):
            olgu = hedef[1:]

            if olgu in olgular:
                return False, [], []

            if olgu in eksikler:
                return None, [eksikler[olgu]], []

            return True, [], []

        if hedef in ziyaret_edilenler:
            return False, [], []

        ziyaret_edilenler = ziyaret_edilenler | {hedef}
        bekleyen = None

        if hedef in eksikler:
            bekleyen = (None, [eksikler[hedef]], [])

        for kural in kurallar:
            if hedef not in kural["sonuclar"]:
                continue

            tetkikler = []
            kanitlar = []
            basarisiz = False

            for kosul in kural["kosullar"]:
                sonuc, eksik, alt_kanitlar = kanitla(
                    kosul, ziyaret_edilenler
                )

                if sonuc is False:
                    basarisiz = True
                    break

                for tetkik in eksik:
                    if tetkik not in tetkikler:
                        tetkikler.append(tetkik)

                kanitlar.extend(alt_kanitlar)

            if basarisiz:
                continue

            if tetkikler:
                if bekleyen is None or len(tetkikler) < len(bekleyen[1]):
                    bekleyen = (None, tetkikler, kanitlar)
                continue

            kanitlar.append(kural)
            return True, [], kanitlar

        if bekleyen is not None:
            return bekleyen

        return False, [], []

    sonuc, eksik_tetkikler, kanitlar = kanitla(hipotez, set())

    adimlar = []
    kaydedilenler = set()

    for kural in kanitlar:
        if kural["id"] in kaydedilenler:
            continue

        adimlar.append(CikarimAdimi(
            adim=len(adimlar) + 1,
            kural=kural["id"],
            kullanilan_olgular=list(kural["kosullar"]),
            uretilen=list(kural["sonuclar"]),
            metin=kural["aciklama"]
        ))

        kaydedilenler.add(kural["id"])

    return sonuc, eksik_tetkikler, adimlar

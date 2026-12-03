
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

from src.core.modeller import (
    CikarimAdimi,
    RENKLER,
    TaniSonucu,
    IstenenTetkik,
    TETKIK_BILGISI,
    DURUM_KESIN,
    DURUM_TETKIK_GEREKLI
)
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
            metin=secilen["aciklama"] + " " + secim_gerekcesi(
    secilen, catisma_kumesi
)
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

def on_tanilari_bul(kurallar, adimlar):
    ateslenenler = []

    for adim in adimlar:
        ateslenenler.append(adim.kural)

    tani_kurallari = []

    for kural in kurallar:
        if kural["katman"] == 2 and kural["id"] in ateslenenler:
            tani_kurallari.append(kural)

    on_tanilar = []

    while tani_kurallari:
        secilen = catisma_coz(tani_kurallari)

        for sonuc in secilen["sonuclar"]:
            if sonuc not in on_tanilar:
                on_tanilar.append(sonuc)

        tani_kurallari.remove(secilen)

    return on_tanilar


def karar_olgularini_ayir(olgular, ilk_renk):
    hedefler = []
    gereken_kaynak = []
    son_renk = ilk_renk

    for olgu in sorted(olgular):
        if olgu.startswith("hedef="):
            hedefler.append(olgu.split("=")[1])

        elif olgu.startswith("kaynak="):
            gereken_kaynak.append(olgu.split("=")[1])

        elif olgu.startswith("renk="):
            renk = olgu.split("=")[1]

            if RENKLER.index(renk) > RENKLER.index(son_renk):
                son_renk = renk

    return hedefler, gereken_kaynak, son_renk



def tani_sonucu_olustur(calisma_alani, adimlar, kurallar,
                       triyaj, durum, istenen_tetkikler):

    on_tanilar = on_tanilari_bul(kurallar, adimlar)

    hedefler, kaynaklar, son_renk = karar_olgularini_ayir(
        calisma_alani, triyaj.renk
    )

    karar_kurallari = []
    ateslenenler = []

    for adim in adimlar:
        ateslenenler.append(adim.kural)

    for kural in kurallar:
        if kural["katman"] == 3 and kural["id"] in ateslenenler:
            for sonuc in kural["sonuclar"]:
                if sonuc.startswith("hedef="):
                    karar_kurallari.append(kural)
                    break

    hedef_unite = None
    gereken_kaynak = []

    if karar_kurallari:
        secilen = catisma_coz(karar_kurallari)

        for sonuc in secilen["sonuclar"]:
            if sonuc.startswith("hedef="):
                hedef_unite = sonuc.split("=")[1]

            elif sonuc.startswith("kaynak="):
                gereken_kaynak.append(sonuc.split("=")[1])

    return TaniSonucu(
        durum=durum,
        on_tanilar=on_tanilar,
        hedef_unite=hedef_unite,
        gereken_kaynak=gereken_kaynak,
        son_renk=son_renk,
        turetilen_olgular=sorted(calisma_alani),
        aciklama=adimlar,
        istenen_tetkikler=istenen_tetkikler
    )



def tetkik_isteklerini_bul(tetkikler, on_tanilar,
                          olgular, esikler, kurallar):
    tetkik_olgulari = {}
    eksikler = {}

    for esik in esikler:
        if esik["grup"] == "tetkikler":
            olgu = esik["olgu"]
            tetkik = esik["alan"]

            tetkik_olgulari[olgu] = tetkik

            if getattr(tetkikler, tetkik) is None:
                eksikler[olgu] = tetkik

    istenenler = []

    for tani in on_tanilar:
        bekleyen = None

        for kural in kurallar:
            if tani not in kural["sonuclar"]:
                continue

            tetkik_kosulu = False

            for kosul in kural["kosullar"]:
                if tetkige_bagli_mi(kosul, tetkik_olgulari, kurallar, set()):
                    tetkik_kosulu = True

            if not tetkik_kosulu:
                continue

            gerekli = []
            basarisiz = False

            for kosul in kural["kosullar"]:
                sonuc, eksik, adimlar = geri_zincirleme(
                    kosul, olgular, kurallar, eksikler
                )

                if sonuc is False:
                    basarisiz = True
                    break

                for tetkik in eksik:
                    if tetkik not in gerekli:
                        gerekli.append(tetkik)

            if basarisiz:
                continue

            if not gerekli:
                bekleyen = []
                break

            if bekleyen is None or len(gerekli) < len(bekleyen):
                bekleyen = gerekli

        if bekleyen:
            for tetkik in bekleyen:
                if tetkik not in [i.tetkik for i in istenenler]:
                    istenenler.append(IstenenTetkik(
                        tetkik=tetkik,
                        unite=TETKIK_BILGISI[tetkik]["unite"],
                        neden=f"{tani} degerlendirmesi icin"
                    ))

    return istenenler


def tani_koy_olgularla(olgular, triyaj, tetkikler,
                       esikler, kurallar):
    calisma_alani, adimlar = ileri_zincirleme(
        olgular, kurallar
    )

    on_tanilar = on_tanilari_bul(kurallar, adimlar)

    hedefler, kaynaklar, son_renk = karar_olgularini_ayir(
        calisma_alani, triyaj.renk
    )

    istenen_tetkikler = []

    if son_renk == "KIRMIZI" and "kirmizi_bayrak" in calisma_alani:
        durum = DURUM_KESIN
    else:
        istenen_tetkikler = tetkik_isteklerini_bul(
            tetkikler, on_tanilar,
            calisma_alani, esikler, kurallar
        )

        if istenen_tetkikler:
            durum = DURUM_TETKIK_GEREKLI
        else:
            durum = DURUM_KESIN

    return tani_sonucu_olustur(
        calisma_alani, adimlar, kurallar,
        triyaj, durum, istenen_tetkikler
    )


def tani_koy(hasta, triyaj, esikler, kurallar):
    from src.logic.olgu_uretici import olgulari_uret

    olgular, aciklamalar = olgulari_uret(
        hasta, triyaj, esikler
    )

    sonuc = tani_koy_olgularla(
        olgular, triyaj, hasta.tetkikler,
        esikler, kurallar
    )

    ilk_adimlar = []

    for metin in aciklamalar:
        olgu = metin.split(" -> ")[-1].strip()
        uretilen = []

        if olgu in olgular:
            uretilen.append(olgu)

        ilk_adimlar.append(CikarimAdimi(
            adim=0,
            kural="K0",
            uretilen=uretilen,
            metin=metin
        ))

    sonuc.aciklama = ilk_adimlar + sonuc.aciklama

    for i, adim in enumerate(sonuc.aciklama):
        adim.adim = i + 1

    return sonuc

def secim_gerekcesi(secilen, catisma_kumesi):
    if len(catisma_kumesi) == 1:
        return "Tek uygun kural."

    digerleri = []

    for kural in catisma_kumesi:
        if kural["id"] != secilen["id"]:
            digerleri.append(kural)

    ikinci = catisma_coz(digerleri)

    if secilen["oncelik"] > ikinci["oncelik"]:
        return "Yuksek oncelik nedeniyle secildi."

    if len(secilen["kosullar"]) > len(ikinci["kosullar"]):
        return "Ozgulluk nedeniyle secildi."

    return "Bilgi tabanindaki sira nedeniyle secildi."



def tetkige_bagli_mi(olgu, tetkik_olgulari,
                     kurallar, ziyaret_edilenler):
    olgu = olgu.lstrip("!")

    if olgu in tetkik_olgulari:
        return True

    if olgu in ziyaret_edilenler:
        return False

    ziyaret_edilenler = ziyaret_edilenler | {olgu}

    for kural in kurallar:
        if olgu in kural["sonuclar"]:
            for kosul in kural["kosullar"]:
                if tetkige_bagli_mi(
                    kosul, tetkik_olgulari,
                    kurallar, ziyaret_edilenler
                ):
                    return True

    return False

from src.core.modeller import Belirtiler, Hasta, VitalBulgular
from src.logic.olgu_uretici import kural_tabanini_yukle, olgulari_uret

DOSYA = "data/kurallar.json"


def slayt_hastasi():
    vital = VitalBulgular(ates=36.8, nabiz=80, tansiyon_sistolik=160, tansiyon_diastolik=100,
                          solunum_sayisi=16, spo2=97, gks=15, agri=7)
    belirtiler = Belirtiler(gogus_agrisi="baski", nefes_darligi=True)
    return Hasta(id=1, yas=55, cinsiyet="E", giris_noktasi="ANA_GIRIS", vital=vital, belirtiler=belirtiler)


def test_slayt_ornegi_olgulari():
    esikler, kurallar = kural_tabanini_yukle(DOSYA)
    olgular, aciklamalar = olgulari_uret(slayt_hastasi(), None, esikler)
    assert olgular == {"yas_50_ustu", "tansiyon_yuksek", "gogus_agrisi_baski", "nefes_darligi"}
    assert "yas 55 > 50 -> yas_50_ustu" in aciklamalar


def test_yapilmamis_tetkik_olgu_uretmez():
    esikler, kurallar = kural_tabanini_yukle(DOSYA)
    olgular, aciklamalar = olgulari_uret(slayt_hastasi(), None, esikler)
    assert "troponin_yuksek" not in olgular


def test_tetkik_yapilinca_olgu_uretilir():
    esikler, kurallar = kural_tabanini_yukle(DOSYA)
    hasta = slayt_hastasi()
    hasta.tetkikler.troponin = 0.9
    olgular, aciklamalar = olgulari_uret(hasta, None, esikler)
    assert "troponin_yuksek" in olgular


def test_kural_kosullari_tanimli():
    esikler, kurallar = kural_tabanini_yukle(DOSYA)
    bilinen = set()
    for esik in esikler:
        bilinen.add(esik["olgu"])
    for kural in kurallar:
        for sonuc in kural["sonuclar"]:
            bilinen.add(sonuc)
    for kural in kurallar:
        for kosul in kural["kosullar"]:
            ad = kosul.lstrip("!")
            assert ad in bilinen, kural["id"] + " bilinmeyen kosul: " + kosul


def test_her_taninin_karar_kurali_var():
    esikler, kurallar = kural_tabanini_yukle(DOSYA)
    tanilar = set()
    kararli = set()
    for kural in kurallar:
        if kural["katman"] == 2:
            tanilar.add(kural["sonuclar"][0])
        if kural["katman"] == 3:
            kararli.add(kural["kosullar"][0])
    assert len(tanilar) == 21
    assert tanilar == kararli

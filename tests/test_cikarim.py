

from src.logic.cikarim import (
    catisma_coz,
    ileri_zincirleme,
    geri_zincirleme,
    on_tanilari_bul,
    karar_olgularini_ayir,
    tani_sonucu_olustur,
    tani_koy_olgularla
)
from src.logic.aciklama import neden, nasil
from src.core.modeller import (
    CikarimAdimi,
    TriyajSonucu,
    Tetkikler
)




def test_oncelik():
    k1 = {"id": "K1", "oncelik": 50, "kosullar": ["A", "B"]}
    k2 = {"id": "K2", "oncelik": 90, "kosullar": ["A"]}

    assert catisma_coz([k1, k2]) == k2


def test_ozgulluk():
    k1 = {"id": "K1", "oncelik": 80, "kosullar": ["A"]}
    k2 = {"id": "K2", "oncelik": 80, "kosullar": ["A", "B"]}

    assert catisma_coz([k1, k2]) == k2


def test_kural_sirasi():
    k1 = {"id": "K1", "oncelik": 80, "kosullar": ["A"]}
    k2 = {"id": "K2", "oncelik": 80, "kosullar": ["B"]}

    assert catisma_coz([k1, k2]) == k1


def test_bos_catisma_kumesi():
    assert catisma_coz([]) is None


def test_ileri_zincirleme():
    olgular = {"A", "B"}

    kurallar = [
        {
            "id": "K1",
            "kosullar": ["A", "B"],
            "sonuclar": ["D"],
            "oncelik": 50,
            "aciklama": "A ve B varsa D"
        },
        {
            "id": "K2",
            "kosullar": ["B"],
            "sonuclar": ["C"],
            "oncelik": 50,
            "aciklama": "B varsa C"
        },
        {
            "id": "K3",
            "kosullar": ["C", "D"],
            "sonuclar": ["E"],
            "oncelik": 50,
            "aciklama": "C ve D varsa E"
        }
    ]

    calisma_alani, adimlar = ileri_zincirleme(olgular, kurallar)

    assert calisma_alani == {"A", "B", "C", "D", "E"}
    assert len(adimlar) == 3
    assert adimlar[0].kural == "K1"
    assert adimlar[0].catisma_kumesi == ["K1", "K2"]


def test_olumsuz_kosul():
    kurallar = [
        {
            "id": "K1",
            "kosullar": ["A", "!B"],
            "sonuclar": ["C"],
            "oncelik": 50,
            "aciklama": "A varsa ve B yoksa C"
        }
    ]

    calisma_alani, adimlar = ileri_zincirleme({"A"}, kurallar)
    assert "C" in calisma_alani

    calisma_alani, adimlar = ileri_zincirleme({"A", "B"}, kurallar)
    assert "C" not in calisma_alani


def test_tekrar_atesleme():
    kurallar = [
        {
            "id": "K1",
            "kosullar": ["A"],
            "sonuclar": ["B"],
            "oncelik": 50,
            "aciklama": "A varsa B"
        },
        {
            "id": "K2",
            "kosullar": ["B"],
            "sonuclar": ["A"],
            "oncelik": 50,
            "aciklama": "B varsa A"
        }
    ]

    calisma_alani, adimlar = ileri_zincirleme({"A"}, kurallar)

    assert calisma_alani == {"A", "B"}
    assert len(adimlar) == 1

def test_geri_zincirleme():
    kurallar = [
        {
            "id": "K1",
            "kosullar": ["A"],
            "sonuclar": ["B"],
            "oncelik": 50,
            "aciklama": "A varsa B"
        },
        {
            "id": "K2",
            "kosullar": ["B"],
            "sonuclar": ["C"],
            "oncelik": 50,
            "aciklama": "B varsa C"
        }
    ]

    sonuc, eksikler, adimlar = geri_zincirleme(
        "C", {"A"}, kurallar, {}
    )

    assert sonuc is True
    assert eksikler == []
    assert len(adimlar) == 2


def test_geri_zincirleme_kanitlanamaz():
    sonuc, eksikler, adimlar = geri_zincirleme(
        "B", {"A"}, [], {}
    )

    assert sonuc is False
    assert eksikler == []


def test_eksik_tetkik():
    kurallar = [
        {
            "id": "K1",
            "kosullar": ["gogus_agrisi_baski", "troponin_yuksek"],
            "sonuclar": ["akut_mi_suphesi"],
            "oncelik": 90,
            "aciklama": "Kalp krizi suphe kurali"
        }
    ]

    sonuc, eksikler, adimlar = geri_zincirleme(
        "akut_mi_suphesi",
        {"gogus_agrisi_baski"},
        kurallar,
        {"troponin_yuksek": "troponin"}
    )

    assert sonuc is None
    assert eksikler == ["troponin"]


def test_geri_zincirleme_dongu():
    kurallar = [
        {
            "id": "K1",
            "kosullar": ["A"],
            "sonuclar": ["B"],
            "oncelik": 50,
            "aciklama": "A varsa B"
        },
        {
            "id": "K2",
            "kosullar": ["B"],
            "sonuclar": ["A"],
            "oncelik": 50,
            "aciklama": "B varsa A"
        }
    ]

    sonuc, eksikler, adimlar = geri_zincirleme(
        "B", set(), kurallar, {}
    )

    assert sonuc is False

def test_neden():
    adimlar = [
        CikarimAdimi(
            adim=1,
            kural="K1",
            kullanilan_olgular=["A"],
            uretilen=["B"]
        ),
        CikarimAdimi(
            adim=2,
            kural="K2",
            kullanilan_olgular=["B"],
            uretilen=["C"]
        ),
        CikarimAdimi(
            adim=3,
            kural="K3",
            kullanilan_olgular=["A"],
            uretilen=["D"]
        )
    ]

    aciklamalar = neden("C", adimlar)

    assert len(aciklamalar) == 2
    assert "K2" in aciklamalar[0]
    assert "K1" in aciklamalar[1]


def test_nasil():
    adimlar = [
        CikarimAdimi(
            adim=1,
            kural="K1",
            kullanilan_olgular=["A"],
            uretilen=["B"],
            catisma_kumesi=["K1", "K2"]
        ),
        CikarimAdimi(
            adim=2,
            kural="K2",
            kullanilan_olgular=["B"],
            uretilen=["C"]
        )
    ]

    aciklamalar = nasil("C", adimlar)

    assert len(aciklamalar) == 2
    assert "K1" in aciklamalar[0]
    assert "K2" in aciklamalar[1]
    assert "Catisma kumesi" in aciklamalar[0]


def test_bos_aciklama():
    assert neden("A", []) == []
    assert nasil("A", []) == []



def test_on_tani_siralamasi():
    kurallar = [
        {
            "id": "K2-01",
            "katman": 2,
            "kosullar": ["A"],
            "sonuclar": ["tani_a"],
            "oncelik": 50,
            "aciklama": "Tani A"
        },
        {
            "id": "K2-02",
            "katman": 2,
            "kosullar": ["B"],
            "sonuclar": ["tani_b"],
            "oncelik": 90,
            "aciklama": "Tani B"
        }
    ]

    olgular, adimlar = ileri_zincirleme({"A", "B"}, kurallar)

    assert on_tanilari_bul(kurallar, adimlar) == [
        "tani_b", "tani_a"
    ]


def test_karar_olgulari():
    olgular = {
        "sepsis_suphesi",
        "hedef=YBU",
        "kaynak=YBU_YATAGI",
        "renk=KIRMIZI"
    }

    hedefler, kaynaklar, renk = karar_olgularini_ayir(
        olgular, "SARI"
    )

    assert hedefler == ["YBU"]
    assert kaynaklar == ["YBU_YATAGI"]
    assert renk == "KIRMIZI"


def test_renk_dusurulmez():
    hedefler, kaynaklar, renk = karar_olgularini_ayir(
        {"renk=YESIL"}, "KIRMIZI"
    )

    assert renk == "KIRMIZI"



def test_tani_sonucu():
    kurallar = [
        {
            "id": "K2-01",
            "katman": 2,
            "kosullar": ["A"],
            "sonuclar": ["tani_a"],
            "oncelik": 80,
            "aciklama": "On tani olusturuldu"
        },
        {
            "id": "K3-01",
            "katman": 3,
            "kosullar": ["tani_a"],
            "sonuclar": [
                "hedef=YBU",
                "kaynak=YBU_YATAGI",
                "renk=KIRMIZI"
            ],
            "oncelik": 90,
            "aciklama": "Yonlendirme karari"
        }
    ]

    olgular, adimlar = ileri_zincirleme({"A"}, kurallar)

    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_sonucu_olustur(
        olgular, adimlar, kurallar,
        triyaj, "KESIN", []
    )

    assert sonuc.on_tanilar == ["tani_a"]
    assert sonuc.hedef_unite == "YBU"
    assert sonuc.gereken_kaynak == ["YBU_YATAGI"]
    assert sonuc.son_renk == "KIRMIZI"
    assert sonuc.durum == "KESIN"
    assert len(sonuc.aciklama) == 2


def test_tani_bulunamadi():
    triyaj = TriyajSonucu(aciliyet=30, renk="YESIL")

    sonuc = tani_sonucu_olustur(
        {"A"}, [], [], triyaj, "TETKIK_GEREKLI", []
    )

    assert sonuc.on_tanilar == []
    assert sonuc.hedef_unite is None
    assert sonuc.gereken_kaynak == []
    assert sonuc.son_renk == "YESIL"



def ornek_tani_verileri():
    esikler = [
        {
            "olgu": "troponin_yuksek",
            "grup": "tetkikler",
            "alan": "troponin",
            "operator": ">",
            "deger": 0.04
        }
    ]

    kurallar = [
        {
            "id": "K2-01",
            "katman": 2,
            "kosullar": ["A"],
            "sonuclar": ["tani_a"],
            "oncelik": 50,
            "aciklama": "On tani"
        },
        {
            "id": "K2-02",
            "katman": 2,
            "kosullar": ["A", "troponin_yuksek"],
            "sonuclar": ["tani_a"],
            "oncelik": 80,
            "aciklama": "Tetkik ile degerlendirme"
        }
    ]

    return esikler, kurallar


def test_tani_koy_eksik_tetkik():
    esikler, kurallar = ornek_tani_verileri()
    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_koy_olgularla(
        {"A"}, triyaj, Tetkikler(),
        esikler, kurallar
    )

    assert sonuc.durum == "TETKIK_GEREKLI"
    assert sonuc.istenen_tetkikler[0].tetkik == "troponin"
    assert sonuc.istenen_tetkikler[0].unite == "LABORATUVAR"


def test_tani_koy_tetkik_tamamlandi():
    esikler, kurallar = ornek_tani_verileri()
    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_koy_olgularla(
        {"A", "troponin_yuksek"},
        triyaj, Tetkikler(troponin=0.08),
        esikler, kurallar
    )

    assert sonuc.durum == "KESIN"
    assert sonuc.istenen_tetkikler == []


def test_hayati_tehdit_tetkik_beklemez():
    esikler, kurallar = ornek_tani_verileri()
    triyaj = TriyajSonucu(aciliyet=90, renk="KIRMIZI")

    sonuc = tani_koy_olgularla(
        {"A", "kirmizi_bayrak"},
        triyaj, Tetkikler(),
        esikler, kurallar
    )

    assert sonuc.durum == "KESIN"
    assert sonuc.istenen_tetkikler == []


def slayt_kurallari():
    return [
        {
            "id": "K1",
            "katman": 2,
            "kosullar": ["yas_50_ustu", "tansiyon_yuksek"],
            "sonuclar": ["akut_mi_suphesi"],
            "oncelik": 50,
            "aciklama": "Kalp krizi riski"
        },
        {
            "id": "K2",
            "katman": 3,
            "kosullar": [
                "gogus_agrisi_baski", "nefes_darligi"
            ],
            "sonuclar": ["acil_mudahale"],
            "oncelik": 90,
            "aciklama": "Risk artisi ve acil mudahale"
        }
    ]


def test_slayt_ileri_zincirleme():
    olgular = {
        "yas_50_ustu",
        "tansiyon_yuksek",
        "gogus_agrisi_baski",
        "nefes_darligi"
    }

    calisma_alani, adimlar = ileri_zincirleme(
        olgular, slayt_kurallari()
    )

    assert "akut_mi_suphesi" in calisma_alani
    assert "acil_mudahale" in calisma_alani
    assert len(adimlar) == 2


def test_slayt_geri_zincirleme():
    olgular = {"yas_50_ustu", "tansiyon_yuksek"}

    sonuc, eksikler, adimlar = geri_zincirleme(
        "akut_mi_suphesi", olgular,
        slayt_kurallari(), {}
    )

    assert sonuc is True
    assert eksikler == []
    assert adimlar[0].kural == "K1"


def test_secim_gerekcesi():
    olgular = {
        "yas_50_ustu",
        "tansiyon_yuksek",
        "gogus_agrisi_baski",
        "nefes_darligi"
    }

    calisma_alani, adimlar = ileri_zincirleme(
        olgular, slayt_kurallari()
    )

    assert adimlar[0].kural == "K2"
    assert "Yuksek oncelik" in adimlar[0].metin
    assert adimlar[0].catisma_kumesi == ["K1", "K2"]



def test_dolayli_eksik_tetkik():
    esikler, kurallar = ornek_tani_verileri()

    kurallar[1]["kosullar"] = ["A", "laboratuvar_bulgusu"]

    kurallar.append({
        "id": "K1-01",
        "katman": 1,
        "kosullar": ["troponin_yuksek"],
        "sonuclar": ["laboratuvar_bulgusu"],
        "oncelik": 50,
        "aciklama": "Laboratuvar bulgusu"
    })

    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_koy_olgularla(
        {"A"}, triyaj, Tetkikler(),
        esikler, kurallar
    )

    assert sonuc.durum == "TETKIK_GEREKLI"
    assert sonuc.istenen_tetkikler[0].tetkik == "troponin"


def test_gereksiz_tetkik_istenmez():
    esikler, kurallar = ornek_tani_verileri()

    kurallar[1]["kosullar"].append("B")

    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_koy_olgularla(
        {"A"}, triyaj, Tetkikler(),
        esikler, kurallar
    )

    assert sonuc.istenen_tetkikler == []



def test_ilk_uretilen_karar():
    kurallar = [
        {
            "id": "K2-01",
            "katman": 2,
            "kosullar": ["A"],
            "sonuclar": ["tani_a"],
            "oncelik": 50,
            "aciklama": "Ilk tani"
        },
        {
            "id": "K3-01",
            "katman": 3,
            "kosullar": ["tani_a"],
            "sonuclar": ["hedef=ACIL", "renk=SARI"],
            "oncelik": 50,
            "aciklama": "Ilk karar"
        },
        {
            "id": "K1-01",
            "katman": 1,
            "kosullar": ["A"],
            "sonuclar": ["B"],
            "oncelik": 10,
            "aciklama": "Yeni olgu"
        },
        {
            "id": "K2-02",
            "katman": 2,
            "kosullar": ["B"],
            "sonuclar": ["tani_b"],
            "oncelik": 90,
            "aciklama": "Ikinci tani"
        },
        {
            "id": "K3-02",
            "katman": 3,
            "kosullar": ["tani_b"],
            "sonuclar": ["hedef=YBU", "renk=SARI"],
            "oncelik": 90,
            "aciklama": "Ikinci karar"
        }
    ]

    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_koy_olgularla(
        {"A"}, triyaj, Tetkikler(), [], kurallar
    )

    assert sonuc.on_tanilar == ["tani_a", "tani_b"]
    assert sonuc.hedef_unite == "ACIL"



def entegrasyon_verileri():
    import pytest
    from pathlib import Path
    from src.core.modeller import Hasta, VitalBulgular, Belirtiler

    dosya = Path(__file__).resolve().parents[1] / "data" / "kurallar.json"

    if not dosya.exists():
        pytest.skip("Rol 7 kural tabani henuz eklenmedi")

    uretici = pytest.importorskip("src.logic.olgu_uretici")

    esikler, kurallar = uretici.kural_tabanini_yukle(dosya)

    hasta = Hasta(
        id=1,
        yas=55,
        cinsiyet="E",
        giris_noktasi="ANA_GIRIS",
        vital=VitalBulgular(
            ates=36.8,
            nabiz=85,
            tansiyon_sistolik=150,
            tansiyon_diastolik=85,
            solunum_sayisi=18,
            spo2=98,
            gks=15,
            agri=6
        ),
        belirtiler=Belirtiler(
            gogus_agrisi="baski",
            nefes_darligi=True
        )
    )

    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    return hasta, triyaj, esikler, kurallar


def test_gercek_kural_tabani():
    from src.logic.cikarim import tani_koy

    hasta, triyaj, esikler, kurallar = entegrasyon_verileri()

    sonuc = tani_koy(hasta, triyaj, esikler, kurallar)

    assert sonuc.on_tanilar[0] == "akut_mi_suphesi"
    assert sonuc.hedef_unite == "ANJIYO"
    assert sonuc.son_renk == "KIRMIZI"
    assert sonuc.durum == "TETKIK_GEREKLI"
    assert sonuc.istenen_tetkikler[0].tetkik == "troponin"


def test_gercek_tetkik_sonrasi():
    from src.logic.cikarim import tani_koy

    hasta, triyaj, esikler, kurallar = entegrasyon_verileri()

    hasta.tetkikler.troponin = 0.08

    sonuc = tani_koy(hasta, triyaj, esikler, kurallar)

    assert sonuc.on_tanilar[0] == "akut_mi_suphesi"
    assert sonuc.durum == "KESIN"
    assert sonuc.istenen_tetkikler == []


def test_gercek_kirmizi_bayrak():
    from src.logic.cikarim import tani_koy

    hasta, triyaj, esikler, kurallar = entegrasyon_verileri()

    hasta.vital.spo2 = 92

    sonuc = tani_koy(hasta, triyaj, esikler, kurallar)

    assert "kirmizi_bayrak" in sonuc.turetilen_olgular
    assert sonuc.son_renk == "KIRMIZI"
    assert sonuc.durum == "KESIN"
    assert sonuc.istenen_tetkikler == []



def test_ilk_tani_icin_tetkik():
    esikler, kurallar = ornek_tani_verileri()

    kurallar.append({
        "id": "K2-03",
        "katman": 2,
        "kosullar": ["A"],
        "sonuclar": ["tani_b"],
        "oncelik": 100,
        "aciklama": "Birinci on tani"
    })

    triyaj = TriyajSonucu(aciliyet=60, renk="SARI")

    sonuc = tani_koy_olgularla(
        {"A"}, triyaj, Tetkikler(),
        esikler, kurallar
    )

    assert sonuc.on_tanilar == ["tani_b", "tani_a"]
    assert sonuc.istenen_tetkikler == []


from src.logic.cikarim import catisma_coz, ileri_zincirleme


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

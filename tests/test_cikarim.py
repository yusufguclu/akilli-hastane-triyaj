
from src.logic.cikarim import catisma_coz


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


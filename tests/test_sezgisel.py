"""Sezgisel fonksiyon testleri (hastane grafi uzerinde)."""

import json
import math

from src.core.graf import Graf
from src.core.modeller import UNITELER
from src.search.sezgisel import (
    en_hizli_kat_gecisi,
    kabul_edilebilir_mi,
    manhattan_sezgisel,
    robot_max_hiz,
    sld_sezgisel,
)


def test_robot_max_hiz_ve_kat_gecisi():
    graf = Graf()
    assert math.isclose(robot_max_hiz(graf), 10 / 15)
    assert en_hizli_kat_gecisi(graf) == 25


def test_hedefte_sezgisel_sifir():
    graf = Graf()
    assert manhattan_sezgisel(graf, "POLIKLINIK")("POLIKLINIK") == 0
    assert sld_sezgisel(graf, "POLIKLINIK")("POLIKLINIK") == 0


def test_ayni_kat_elle_hesap():
    # AMBULANS_RAMPASI (10, 0) -> POLIKLINIK (60, 5), gercek en ucuz maliyet 88 sn
    graf = Graf()
    h_man = manhattan_sezgisel(graf, "POLIKLINIK")("AMBULANS_RAMPASI")
    h_sld = sld_sezgisel(graf, "POLIKLINIK")("AMBULANS_RAMPASI")
    assert math.isclose(h_man, 82.5)
    assert math.isclose(h_sld, math.sqrt(50 ** 2 + 5 ** 2) * 1.5)
    assert h_sld <= h_man <= 88


def test_kat_farki_elle_hesap():
    # AMBULANS_RAMPASI (10, 0, kat 0) -> ANJIYO (10, 5, kat 2), gercek en ucuz maliyet 88 sn
    graf = Graf()
    h_sld = sld_sezgisel(graf, "ANJIYO")("AMBULANS_RAMPASI")
    assert math.isclose(h_sld, 5 * 1.5 + 2 * 25)
    assert h_sld <= 88


def test_hastane_grafinda_iki_sezgisel_de_kabul_edilebilir():
    graf = Graf()
    for hedef in UNITELER:
        assert kabul_edilebilir_mi(graf, hedef, sld_sezgisel(graf, hedef))
        assert kabul_edilebilir_mi(graf, hedef, manhattan_sezgisel(graf, hedef))


def capraz_kenarli_graf(dosya_yolu):
    # P-Q capraz kenari 14.1 m'yi 22 sn'de gider. Manhattan bu yolu 20 m sanar.
    veri = {
        "maliyet_birimi": "saniye",
        "dugumler": [
            {"id": "P", "kat": 0, "x": 0, "y": 0},
            {"id": "R", "kat": 0, "x": 10, "y": 0},
            {"id": "Q", "kat": 0, "x": 10, "y": 10},
        ],
        "kenarlar": [
            {"a": "P", "b": "R", "maliyet": 15, "aktif": True},
            {"a": "R", "b": "Q", "maliyet": 15, "aktif": True},
            {"a": "P", "b": "Q", "maliyet": 22, "aktif": True},
        ],
    }
    with open(dosya_yolu, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya)
    return Graf(dosya_yolu)


def test_capraz_kenarda_manhattan_asar_sld_asmaz(tmp_path):
    graf = capraz_kenarli_graf(tmp_path / "capraz.json")
    h_man = manhattan_sezgisel(graf, "Q")
    h_sld = sld_sezgisel(graf, "Q")
    assert math.isclose(h_man("P"), 30)
    assert h_sld("P") <= 22
    assert kabul_edilebilir_mi(graf, "Q", h_man) is False
    assert kabul_edilebilir_mi(graf, "Q", h_sld) is True

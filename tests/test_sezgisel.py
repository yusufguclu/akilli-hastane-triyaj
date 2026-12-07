"""Sezgisel fonksiyon testleri (hastane grafi uzerinde)."""

import math

from src.core.graf import Graf
from src.search.sezgisel import (
    en_hizli_kat_gecisi,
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

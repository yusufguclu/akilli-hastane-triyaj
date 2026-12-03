from dataclasses import fields

from src.core.modeller import (
    BELIRTI_SECENEKLERI, GIRIS_NOKTALARI, TETKIK_SECENEKLERI, VITAL_ARALIKLARI, Oyku, Tetkikler,
)
from src.senaryo import NORMAL_TETKIK, NORMAL_VITAL, TANI_PROFILLERI, senaryo_uret

TOHUMLAR = range(30)


def test_21_tani_var():
    assert len(TANI_PROFILLERI) == 21


def test_ayni_tohum_ayni_senaryo():
    assert senaryo_uret(tohum=7) == senaryo_uret(tohum=7)


def test_istenen_tani_uretilir():
    _, _, tani = senaryo_uret(tohum=1, tani="inme_suphesi")
    assert tani == "inme_suphesi"


def test_profil_anahtarlari_gecerli():
    oyku_alanlari = {f.name for f in fields(Oyku)}
    for tani, profil in TANI_PROFILLERI.items():
        assert set(profil.get("vital", {})) <= set(NORMAL_VITAL), tani
        assert set(profil.get("tetkikler", {})) <= set(NORMAL_TETKIK), tani
        assert set(profil.get("oyku", [])) <= oyku_alanlari, tani
        for ad, deger in profil.get("belirtiler", {}).items():
            if ad in BELIRTI_SECENEKLERI:
                assert deger in BELIRTI_SECENEKLERI[ad], (tani, ad)


def test_normal_tetkik_tum_alanlari_kapsar():
    assert set(NORMAL_TETKIK) == {f.name for f in fields(Tetkikler)}


def test_vitaller_gecerli_aralikta():
    for tani in TANI_PROFILLERI:
        for tohum in TOHUMLAR:
            hasta, _, _ = senaryo_uret(tohum=tohum, tani=tani)
            for ad, (alt, ust) in VITAL_ARALIKLARI.items():
                assert alt <= getattr(hasta.vital, ad) <= ust, (tani, ad)
            assert hasta.vital.tansiyon_diastolik < hasta.vital.tansiyon_sistolik
            assert hasta.giris_noktasi in GIRIS_NOKTALARI


def test_tetkikler_gizli_ve_eksiksiz():
    for tani in TANI_PROFILLERI:
        hasta, gizli, _ = senaryo_uret(tohum=3, tani=tani)
        for f in fields(Tetkikler):
            assert getattr(hasta.tetkikler, f.name) is None
            assert getattr(gizli, f.name) is not None
        for ad, secenekler in TETKIK_SECENEKLERI.items():
            assert getattr(gizli, ad) in secenekler, (tani, ad)

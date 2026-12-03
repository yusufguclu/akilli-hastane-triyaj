"""Ortak veri tiplerinin (sözleşmenin) kendi içinde tutarlı olduğunu kontrol eder."""

from dataclasses import fields

from src.core.modeller import (
    BELIRTI_SECENEKLERI, TETKIK_BILGISI, TETKIK_SECENEKLERI, UNITELER, VITAL_ARALIKLARI,
    Belirtiler, Hasta, Tetkikler, VitalBulgular, aciliyetten_renk, tetkik_alanlari,
)


def ornek_hasta():
    vital = VitalBulgular(ates=38.7, nabiz=115, tansiyon_sistolik=95, tansiyon_diastolik=60,
                          solunum_sayisi=24, spo2=93, gks=15, agri=6)
    return Hasta(id=1, yas=58, cinsiyet="E", giris_noktasi="AMBULANS_RAMPASI", vital=vital)


def test_hasta_varsayilanlari():
    hasta = ornek_hasta()
    assert hasta.belirtiler.gogus_agrisi == "yok"
    assert hasta.oyku.diyabet is False
    assert hasta.tetkikler.troponin is None


def test_iki_hasta_ayni_nesneyi_paylasmaz():
    a = ornek_hasta()
    b = ornek_hasta()
    a.tetkikler.troponin = 0.9
    assert b.tetkikler.troponin is None


def test_tetkik_bilgisi_tetkikler_sinifiyla_ayni():
    assert sorted(tetkik_alanlari()) == sorted(TETKIK_BILGISI.keys())


def test_tetkik_uniteleri_gecerli():
    for bilgi in TETKIK_BILGISI.values():
        assert bilgi["unite"] in UNITELER


def test_vital_araliklari_tum_alanlari_kapsar():
    assert sorted(f.name for f in fields(VitalBulgular)) == sorted(VITAL_ARALIKLARI.keys())


def test_secenekli_belirtilerin_varsayilani_ilk_secenek():
    varsayilan = Belirtiler()
    for alan, secenekler in BELIRTI_SECENEKLERI.items():
        assert getattr(varsayilan, alan) == secenekler[0]


def test_tetkik_secenekleri_metin_alanlarini_kapsar():
    metin_alanlari = [f.name for f in fields(Tetkikler) if f.type == str | None]
    assert sorted(metin_alanlari) == sorted(TETKIK_SECENEKLERI.keys())


def test_aciliyetten_renk_esikleri():
    assert aciliyetten_renk(0) == "YESIL"
    assert aciliyetten_renk(39.9) == "YESIL"
    assert aciliyetten_renk(40) == "SARI"
    assert aciliyetten_renk(69.9) == "SARI"
    assert aciliyetten_renk(70) == "KIRMIZI"
    assert aciliyetten_renk(100) == "KIRMIZI"

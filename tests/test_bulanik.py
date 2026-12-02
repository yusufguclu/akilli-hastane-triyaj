"""Modül 5 — bulanık triyaj testleri (hocanın Hafta 11 örnekleri + centroid + senaryolar)."""

from src.core.modeller import Hasta, VitalBulgular
from src.fuzzy.bulaniklastirma import bulaniklastir
from src.fuzzy.durulastirma import VARSAYILAN_ACILIYET, centroid
from src.fuzzy.mamdani import birlestir, kural_gucu, kurallari_isle
from src.fuzzy.triyaj import triyaj_yap
from src.fuzzy.uyelik import ucgen, yamuk


def hasta_olustur(ates, nabiz, spo2, tansiyon, agri):
    vital = VitalBulgular(ates=ates, nabiz=nabiz, tansiyon_sistolik=tansiyon, tansiyon_diastolik=70,
                          solunum_sayisi=16, spo2=spo2, gks=15, agri=agri)
    return Hasta(id=1, yas=40, cinsiyet="E", giris_noktasi="ANA_GIRIS", vital=vital)


# --- Hafta 11 slayt / ödev örnekleri ---

def test_klima_odevi_sicaklik():
    # Sıcaklık 27 °C, Ilımlı [15, 25, 35] -> 0.8
    assert abs(ucgen(27, 15, 25, 35) - 0.8) < 1e-9


def test_klima_odevi_nem():
    # Nem %65, Orta [20, 50, 80] -> 0.5
    assert abs(ucgen(65, 20, 50, 80) - 0.5) < 1e-9


def test_klima_odevi_kural_gucu():
    # "Ilımlı VE Orta -> Fan Orta" kuralının gücü min(0.8, 0.5) = 0.5
    uyelikler = {"sicaklik": {"ilimli": 0.8}, "nem": {"orta": 0.5}}
    kural = {"kimlik": "K", "kosullar": {"sicaklik": "ilimli", "nem": "orta"}, "cikis": "orta"}
    assert kural_gucu(kural, uyelikler) == 0.5


def test_hava_sicakligi_ornegi():
    # 22 °C, ılık 15-25 arası artan -> (22 - 15) / (25 - 15) = 0.7
    assert abs(ucgen(22, 15, 25, 35) - 0.7) < 1e-9


# --- Üyelik fonksiyonlarının kenar durumları ---

def test_ucgen_tepe_ve_disari():
    assert ucgen(25, 15, 25, 35) == 1.0
    assert ucgen(15, 15, 25, 35) == 0.0
    assert ucgen(40, 15, 25, 35) == 0.0


def test_yamuk_kenar_kumede_sifira_bolme_yok():
    # a == b: sol kenar yok, evrenin başı 1 olmalı
    assert yamuk(34, 34, 34, 37.0, 37.8) == 1.0
    # c == d: sağ kenar yok, evrenin sonu 1 olmalı
    assert yamuk(42, 38.3, 39.5, 42, 42) == 1.0


def test_derste_elle_hesaplanan_ates_38_5():
    ates = bulaniklastir(hasta_olustur(38.5, 75, 98, 120, 1))["ates"]
    assert ates["normal"] == 0.0
    assert abs(ates["hafif"] - 0.375) < 1e-9       # (38.8 - 38.5) / (38.8 - 38.0)
    assert abs(ates["yuksek"] - 0.2 / 1.2) < 1e-9  # (38.5 - 38.3) / (39.5 - 38.3)


# --- Centroid ---

def test_centroid_simetri():
    # Yalnızca simetrik üçgen "orta" [30, 50, 70] kesilerek ateşlenirse centroid tam 50 olmalı
    birlesik = birlestir([{"kural": "T", "guc": 0.6, "cikis_terimi": "orta"}])
    assert abs(centroid(birlesik) - 50.0) < 1e-9


def test_centroid_hic_kural_yoksa_varsayilan():
    birlesik = birlestir([])
    assert centroid(birlesik) == VARSAYILAN_ACILIYET


def test_birlesik_cikis_0_100_arasi_101_nokta():
    birlesik = birlestir([{"kural": "T", "guc": 1.0, "cikis_terimi": "dusuk"}])
    assert len(birlesik) == 101
    assert birlesik[0] == (0, 1.0)


# --- Kural tabanının kapsaması: her girişte en az bir kural ateşlenmeli ---

def test_kural_tabani_tum_araligi_kapsar():
    for ates in [34, 36, 37.5, 38, 38.5, 39, 42]:
        for nabiz in [30, 55, 70, 100, 150, 200]:
            for spo2 in [70, 88, 90, 92, 94, 100]:
                for tansiyon in [60, 95, 120, 140, 240]:
                    for agri in [0, 3.5, 5, 6.5, 10]:
                        uyelikler = bulaniklastir(hasta_olustur(ates, nabiz, spo2, tansiyon, agri))
                        assert kurallari_isle(uyelikler), (ates, nabiz, spo2, tansiyon, agri)


# --- Klinik senaryolar (uçtan uca) ---

def test_saglikli_hasta_yesil():
    sonuc = triyaj_yap(hasta_olustur(36.8, 75, 98, 120, 1))
    assert sonuc.renk == "YESIL"


def test_sok_hastasi_kirmizi():
    # Düşük tansiyon + taşikardi
    sonuc = triyaj_yap(hasta_olustur(36.8, 130, 94, 80, 2))
    assert sonuc.renk == "KIRMIZI"


def test_kritik_oksijen_kirmizi():
    sonuc = triyaj_yap(hasta_olustur(37.0, 100, 84, 120, 2))
    assert sonuc.renk == "KIRMIZI"


def test_tek_anormal_bulgu_sari():
    # Sadece orta şiddette ağrı, diğer her şey normal
    sonuc = triyaj_yap(hasta_olustur(36.8, 85, 98, 125, 5))
    assert sonuc.renk == "SARI"


def test_triyaj_sonucu_alanlari_dolu():
    sonuc = triyaj_yap(hasta_olustur(38.7, 115, 93, 95, 6))
    assert 0 <= sonuc.aciliyet <= 100
    assert set(sonuc.uyelik_dereceleri.keys()) == {"ates", "nabiz", "spo2", "tansiyon_sistolik", "agri"}
    assert all(k["guc"] > 0 for k in sonuc.kural_gucleri)
    assert len(sonuc.birlesik_cikis) == 101

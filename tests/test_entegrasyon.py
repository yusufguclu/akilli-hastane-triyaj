import json
from pathlib import Path

import pytest

from src.adversarial.alfabeta import budama_analizi
from src.core.graf import Graf
from src.core.modeller import (
    DURUM_KESIN, DURUM_TETKIK_GEREKLI, RENKLER, AcilVaka, KaynakDurumu, PlanliOperasyon,
    SenaryoSonucu,
)
from src.fuzzy.triyaj import triyaj_yap
from src.logic.cikarim import tani_koy
from src.logic.olgu_uretici import kural_tabanini_yukle
from src.pipeline import MAX_TETKIK_TURU, hasta_yolculugu, siradaki_tetkikler, tetkikleri_ac
from src.search.bilgisiz import ucs
from src.senaryo import hastane_durumu_uret, senaryo_uret

KOK = Path(__file__).resolve().parents[1]
with open(KOK / "data" / "kiyaslama.json", encoding="utf-8") as dosya:
    KIYASLAMA = json.load(dosya)
ESIKLER, KURALLAR = kural_tabanini_yukle(KOK / "data" / "kurallar.json")

HASTALAR = KIYASLAMA["hastalar"]
ROTALAR = KIYASLAMA["rotalar"]
KAPALI_ROTALAR = [rota for rota in ROTALAR if rota["kapali_kenarlar"]]


def kapali_graf(kapali_kenarlar):
    graf = Graf()
    for a, b in kapali_kenarlar:
        graf.kenar_kapat(a, b)
    return graf


def ucs_calistir(rota, kapali_kenarlar):
    return ucs(kapali_graf(kapali_kenarlar), rota["baslangic"], rota["hedef"])


def kaynak_durumu_oku():
    veri = KIYASLAMA["kaynak"]
    acil = [AcilVaka(v["id"], float(v["aciliyet"]), v["gereken_kaynak"]) for v in veri["acil_vakalar"]]
    planli = [PlanliOperasyon(v["id"], float(v["oncelik"]), v["gereken_kaynak"])
              for v in veri["planli_operasyonlar"]]
    return KaynakDurumu(veri["ybu"], veri["ameliyathane"], veri["cerrahi_ekip"], acil, planli)


def tani_dongusunu_calistir(hasta, gizli):
    triyaj = triyaj_yap(hasta)
    tani = tani_koy(hasta, triyaj, ESIKLER, KURALLAR)
    for _ in range(MAX_TETKIK_TURU):
        if tani.durum != DURUM_TETKIK_GEREKLI:
            break
        _, tetkikler = siradaki_tetkikler(tani, hasta)
        tetkikleri_ac(hasta, gizli, tetkikler)
        tani = tani_koy(hasta, triyaj, ESIKLER, KURALLAR)
    return triyaj, tani


@pytest.mark.parametrize("kayit", HASTALAR, ids=lambda kayit: kayit["tani"])
def test_triyaj_aciliyeti_0_ile_100_arasinda_ve_renk_gecerli(kayit):
    hasta, _, _ = senaryo_uret(kayit["tohum"], kayit["tani"])
    triyaj = triyaj_yap(hasta)
    assert 0 <= triyaj.aciliyet <= 100
    assert triyaj.renk in RENKLER


@pytest.mark.parametrize("kayit", HASTALAR, ids=lambda kayit: kayit["tani"])
def test_senaryo_triyaj_tani_tetkik_dongusu_gercek_tanida_kesinlesir(kayit):
    hasta, gizli, gercek_tani = senaryo_uret(kayit["tohum"], kayit["tani"])
    _, tani = tani_dongusunu_calistir(hasta, gizli)
    assert tani.durum == DURUM_KESIN
    assert tani.on_tanilar[0] == gercek_tani


@pytest.mark.parametrize("rota", ROTALAR, ids=lambda rota: rota["ad"])
def test_ucs_yolu_baslangictan_hedefe_ulasir(rota):
    sonuc = ucs_calistir(rota, rota["kapali_kenarlar"])
    assert sonuc.bulundu
    assert sonuc.yol[0] == rota["baslangic"]
    assert sonuc.yol[-1] == rota["hedef"]


@pytest.mark.parametrize("rota", ROTALAR, ids=lambda rota: rota["ad"])
def test_ucs_yolu_kapali_kenari_kullanmaz(rota):
    sonuc = ucs_calistir(rota, rota["kapali_kenarlar"])
    kullanilan = {frozenset(cift) for cift in zip(sonuc.yol, sonuc.yol[1:])}
    for a, b in rota["kapali_kenarlar"]:
        assert frozenset((a, b)) not in kullanilan


@pytest.mark.parametrize("rota", KAPALI_ROTALAR, ids=lambda rota: rota["ad"])
def test_kapali_kenarli_rotanin_maliyeti_acik_halinden_kucuk_degil(rota):
    kapali = ucs_calistir(rota, rota["kapali_kenarlar"])
    acik = ucs_calistir(rota, [])
    assert kapali.maliyet >= acik.maliyet


def test_kaynak_oyununda_alfabeta_minimax_ile_ayni_karari_daha_az_dugumle_verir():
    sonuc = budama_analizi(kaynak_durumu_oku(), KIYASLAMA["kaynak"]["derinlik"])
    assert sonuc["ayni_karar_mi"] is True
    assert sonuc["alfabeta_dugum_sayisi"] < sonuc["minimax_dugum_sayisi"]


@pytest.mark.parametrize("kayit", HASTALAR, ids=lambda kayit: kayit["tani"])
def test_hasta_yolculugu_senaryo_sonucu_ve_dogru_gercek_tani_dondurur(kayit):
    hasta, gizli, gercek_tani = senaryo_uret(kayit["tohum"], kayit["tani"])
    hastane = hastane_durumu_uret(kayit["tohum"])
    sonuc = hasta_yolculugu(hasta, gizli, gercek_tani, hastane)
    assert isinstance(sonuc, SenaryoSonucu)
    assert sonuc.gercek_tani == kayit["tani"]

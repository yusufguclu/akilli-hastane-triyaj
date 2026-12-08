"""Hasta yolculuğu: modülleri sırayla çağıran hedef tabanlı koordinatör ajan."""

from pathlib import Path

from src.adversarial.alfabeta import budama_analizi, en_iyi_hamle_alfabeta
from src.adversarial.degerlendirme import statik_degerlendirme
from src.adversarial.oyun import PAS, baslangic_durumu, bitti_mi, uygula
from src.core.graf import Graf
from src.core.modeller import (
    DURUM_TETKIK_GEREKLI, KIRMIZI_ESIGI, SARI_ESIGI, TETKIK_BILGISI, AcilVaka,
    BudamaIstatistigi, KaynakDurumu, KaynakKarari, SenaryoSonucu, YolculukBacagi,
)
from src.fuzzy.triyaj import triyaj_yap
from src.logic.cikarim import tani_koy
from src.logic.olgu_uretici import kural_tabanini_yukle
from src.search.bilgili import astar
from src.search.sezgisel import sld_sezgisel
from src.senaryo import hastane_durumu_uret

KURAL_DOSYASI = Path(__file__).resolve().parents[1] / "data" / "kurallar.json"
MAX_TETKIK_TURU = 2
DERINLIK_SINIRI = 6
TRIYAJ_MASASI_OLAN_GIRISLER = ["ANA_GIRIS"]


def siradaki_tetkikler(tani, hasta):
    """Henüz yapılmamış ilk istenen tetkiğin ünitesini ve o ünitede yapılacak tüm eksik tetkikleri döndürür."""
    eksikler = []
    for istenen in tani.istenen_tetkikler:
        ad = istenen.tetkik
        if getattr(hasta.tetkikler, ad) is None and ad not in eksikler:
            eksikler.append(ad)
    if not eksikler:
        return None, []

    unite = TETKIK_BILGISI[eksikler[0]]["unite"]
    ayni_unitedekiler = []
    for ad in eksikler:
        if TETKIK_BILGISI[ad]["unite"] == unite:
            ayni_unitedekiler.append(ad)
    return unite, ayni_unitedekiler


def tetkikleri_ac(hasta, gizli_tetkikler, tetkikler):
    """Gizli sonuçları hastaya yazar ve bekleme süresini (sn) döndürür.

    Aynı ünitedeki tetkikler aynı anda yapılır; bekleme en uzun süren tetkik kadardır.
    """
    bekleme = 0
    for ad in tetkikler:
        if gizli_tetkikler is not None:
            setattr(hasta.tetkikler, ad, getattr(gizli_tetkikler, ad))
        bekleme = max(bekleme, TETKIK_BILGISI[ad]["sure_sn"])
    return bekleme


def oyun_aciliyeti(triyaj, tani):
    """Kural tabanı rengi yükselttiyse aciliyet en az o rengin eşiğine çekilir; hiç düşürülmez."""
    aciliyet = triyaj.aciliyet
    if tani.son_renk == "KIRMIZI":
        aciliyet = max(aciliyet, KIRMIZI_ESIGI)
    elif tani.son_renk == "SARI":
        aciliyet = max(aciliyet, SARI_ESIGI)
    return aciliyet


def kaynak_durumu_olustur(hastane, hasta, aciliyet, gereken_kaynak):
    yeni_vaka = AcilVaka(id=hasta.id, aciliyet=aciliyet, gereken_kaynak=list(gereken_kaynak))
    return KaynakDurumu(
        bos_ybu_yatagi=hastane.bos_ybu_yatagi,
        bos_ameliyathane=hastane.bos_ameliyathane,
        musait_cerrahi_ekip=hastane.musait_cerrahi_ekip,
        acil_vakalar=hastane.acil_vakalar + [yeni_vaka],
        planli_operasyonlar=list(hastane.planli_operasyonlar),
    )


def toplam_sure_hesapla(yolculuk):
    toplam = 0.0
    for bacak in yolculuk:
        if bacak.arama is not None and bacak.arama.bulundu:
            toplam += bacak.arama.maliyet
        toplam += bacak.bekleme_sn
    return round(toplam)


def tani_dogru_mu(tani_gecmisi, gercek_tani):
    """Son çıkarım turunun birinci ön tanısı gerçek tanıyla aynı mı? Gerçek tanı bilinmiyorsa None."""
    if gercek_tani is None:
        return None
    if not tani_gecmisi or not tani_gecmisi[-1].on_tanilar:
        return False
    return tani_gecmisi[-1].on_tanilar[0] == gercek_tani


def bacak_ekle(sonuc, graf, nereden, nereye, amac, bekleme_sn=0):
    """A* (SLD) ile rotayı bulur, yolculuğa ekler ve hastanın yeni konumunu döndürür."""
    arama = astar(graf, nereden, nereye, sld_sezgisel(graf, nereye))
    arama.sezgisel = "SLD"
    sonuc.yolculuk.append(YolculukBacagi(nereden, nereye, amac, arama, bekleme_sn))
    if arama.bulundu:
        return nereye
    return nereden


def triyaj_yeri(giris_noktasi):
    """Ana girişte triyaj masası vardır; ambulans ve helikopterle gelen hasta doğrudan acilde muayene edilir."""
    if giris_noktasi in TRIYAJ_MASASI_OLAN_GIRISLER:
        return giris_noktasi
    return "ACIL"


def son_hedef(tani):
    """Tanı yoksa: YESIL polikliniğe gider, SARI/KIRMIZI acilde gözlemde kalır."""
    if tani.hedef_unite is not None:
        return tani.hedef_unite
    if tani.son_renk == "YESIL":
        return "POLIKLINIK"
    return "ACIL"


def oyunu_oyna(kaynak_durumu):
    """İki taraf da her sırada α-β'nın en iyi hamlesini oynar; oyun bitene kadarki atamalar."""
    durum = baslangic_durumu(kaynak_durumu)
    atamalar = {}
    while not bitti_mi(durum):
        hamle = en_iyi_hamle_alfabeta(durum, DERINLIK_SINIRI, statik_degerlendirme, sirali=True)[0]
        if hamle != PAS:
            atamalar[hamle.id] = list(hamle.gereken_kaynak)
        durum = uygula(durum, hamle)
    return atamalar


def kaynak_karari_ver(hastane, hasta, aciliyet, gereken_kaynak):
    durum = kaynak_durumu_olustur(hastane, hasta, aciliyet, gereken_kaynak)
    analiz = budama_analizi(durum, DERINLIK_SINIRI, sirali=True)
    atamalar = oyunu_oyna(durum)

    istatistik = BudamaIstatistigi(
        minimax_dugum_sayisi=analiz["minimax_dugum_sayisi"],
        alfabeta_dugum_sayisi=analiz["alfabeta_dugum_sayisi"],
        budanan_dugum_sayisi=analiz["budanan_dugum_sayisi"],
        tasarruf_yuzdesi=analiz["tasarruf_yuzdesi"],
        derinlik_siniri=DERINLIK_SINIRI,
    )
    return KaynakKarari(atamalar=atamalar, en_iyi_hamle=analiz["en_iyi_hamle"],
                        minimax_degeri=analiz["deger"], istatistik=istatistik)


def hasta_yolculugu(hasta, gizli_tetkikler=None, gercek_tani=None,
                    hastane=None, kapali_kenarlar=None):
    """Hastayı girişten son üniteye kadar götürür ve SenaryoSonucu döndürür.

    gizli_tetkikler ve gercek_tani yalnızca senaryo üretecinden gelir; GUI formunda None kalır.
    hastane: yeni hasta gelmeden önceki KaynakDurumu (None ise hastane_durumu_uret()).
    kapali_kenarlar: [(dugum_a, dugum_b), ...]
    """
    if hastane is None:
        hastane = hastane_durumu_uret()
    kapali = list(kapali_kenarlar or [])
    graf = Graf()
    for a, b in kapali:
        graf.kenar_kapat(a, b)
    esikler, kurallar = kural_tabanini_yukle(KURAL_DOSYASI)

    sonuc = SenaryoSonucu(hasta=hasta, kapali_kenarlar=kapali, gercek_tani=gercek_tani)
    konum = bacak_ekle(sonuc, graf, hasta.giris_noktasi, triyaj_yeri(hasta.giris_noktasi),
                       "triyaj ve ilk çıkarım")

    sonuc.triyaj = triyaj_yap(hasta)
    tani = tani_koy(hasta, sonuc.triyaj, esikler, kurallar)
    sonuc.tani_gecmisi.append(tani)

    if konum != "ACIL" and tani.son_renk != "YESIL":
        konum = bacak_ekle(sonuc, graf, konum, "ACIL", "acil servise sevk")

    tur = 0
    while tani.durum == DURUM_TETKIK_GEREKLI and tur < MAX_TETKIK_TURU:
        unite, tetkikler = siradaki_tetkikler(tani, hasta)
        # Gizli sonuç yoksa (GUI formu) tetkik yapılsa da yeni bilgi gelmez.
        if unite is None or gizli_tetkikler is None:
            break
        bekleme = tetkikleri_ac(hasta, gizli_tetkikler, tetkikler)
        konum = bacak_ekle(sonuc, graf, konum, unite, ", ".join(tetkikler) + " tetkiki", bekleme)
        tani = tani_koy(hasta, sonuc.triyaj, esikler, kurallar)
        sonuc.tani_gecmisi.append(tani)
        tur += 1

    if tani.gereken_kaynak:
        aciliyet = oyun_aciliyeti(sonuc.triyaj, tani)
        sonuc.kaynak_karari = kaynak_karari_ver(hastane, hasta, aciliyet, tani.gereken_kaynak)

    bacak_ekle(sonuc, graf, konum, son_hedef(tani), "tedavi")

    sonuc.toplam_sure_sn = toplam_sure_hesapla(sonuc.yolculuk)
    sonuc.tani_dogru_mu = tani_dogru_mu(sonuc.tani_gecmisi, gercek_tani)
    return sonuc

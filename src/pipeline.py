"""Hasta yolculuğu: modülleri sırayla çağıran hedef tabanlı koordinatör ajan."""

from src.core.modeller import (
    KIRMIZI_ESIGI, SARI_ESIGI, TETKIK_BILGISI, AcilVaka, KaynakDurumu,
)

MAX_TETKIK_TURU = 2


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

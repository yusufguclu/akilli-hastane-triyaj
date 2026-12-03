"""
Üyelik fonksiyonları (Modül 5 — bulanık triyaj).

Gösterim hocanın ödevindeki gibi: üçgen [a, b, c], yamuk [a, b, c, d].
Hafta 11, "üyelik derecesi hesaplama" slaytları.
"""


def ucgen(x, a, b, c):
    """
    Üçgen üyelik fonksiyonu. a'da 0, b'de 1 (tepe), c'de tekrar 0.
    Hafta 11, üçgen üyelik fonksiyonu slaytı.

    Örnek (klima ödevi): ucgen(27, 15, 25, 35) = (35 - 27) / (35 - 25) = 0.8
    """
    # Kümenin tamamen dışında
    if x <= a or x >= c:
        return 0.0
    # Yükselen kenar: a'dan b'ye doğru 0'dan 1'e çıkar
    if x <= b:
        return (x - a) / (b - a)
    # İnen kenar: b'den c'ye doğru 1'den 0'a iner
    return (c - x) / (c - b)


def yamuk(x, a, b, c, d):
    """
    Yamuk üyelik fonksiyonu. a'dan b'ye yükselir, b ile c arası 1, c'den d'ye iner.
    Hafta 11, yamuk üyelik fonksiyonu slaytı.

    a == b ise sol kenar yoktur (küme evrenin başından itibaren 1), c == d ise sağ kenar yoktur.
    Sıfıra bölmeyi önlemek için önce düz kısmı kontrol ederiz.
    """
    # Düz tepe: üyelik tam 1
    if b <= x <= c:
        return 1.0
    # Kümenin tamamen dışında
    if x < a or x > d:
        return 0.0
    # Yükselen kenar (buraya gelindiyse a < b'dir, bölme güvenli)
    if x < b:
        return (x - a) / (b - a)
    # İnen kenar (buraya gelindiyse c < d'dir, bölme güvenli)
    return (d - x) / (d - c)


def uyelik_hesapla(x, noktalar):
    """
    Nokta listesine bakarak doğru fonksiyonu çağırır:
    3 nokta -> üçgen, 4 nokta -> yamuk.
    """
    if len(noktalar) == 3:
        a, b, c = noktalar
        return ucgen(x, a, b, c)
    a, b, c, d = noktalar
    return yamuk(x, a, b, c, d)

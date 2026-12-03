"""
Durulaştırma — centroid (ağırlık merkezi) yöntemi (Modül 5).

Ayrık toplamla: aciliyet = Σ(x · μ(x)) / Σ μ(x),  x = 0, 1, ..., 100
Birleşik çıkış kümesini bir levha gibi düşünürsek, centroid onun dengede durduğu noktadır.
Hafta 12, durulaştırma / centroid slaytı.
"""

# Hiçbir kural ateşlenmezse (Σμ = 0) bölme tanımsızdır. Bu durumda "orta" aciliyeti döndürürüz:
# hasta YESIL ile gözden kaçmasın, ama boş yere KIRMIZI alarm da verilmesin; SARI'da bir hekim bakar.
# Not: Kural tabanı tüm giriş aralığını kapsadığı için normalde bu duruma düşülmez (bkz. testler).
VARSAYILAN_ACILIYET = 50.0


def centroid(birlesik):
    """birlesik: [(x, mu), ...]. Dönüş: 0-100 arası keskin aciliyet değeri."""
    pay = 0.0      # Σ x · μ(x)
    payda = 0.0    # Σ μ(x)
    for x, mu in birlesik:
        pay += x * mu
        payda += mu
    if payda == 0:
        return VARSAYILAN_ACILIYET
    return pay / payda

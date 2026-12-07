import matplotlib.pyplot as plt


def koseler(noktalar):
    if len(noktalar) == 3:
        a, b, c = noktalar
        return [(a, 0), (b, 1), (c, 0)]
    a, b, c, d = noktalar
    sonuc = [(b, 1), (c, 1)]
    if a != b:
        sonuc.insert(0, (a, 0))
    if c != d:
        sonuc.append((d, 0))
    return sonuc


def terimi_ciz(ax, terim, noktalar, **stil):
    koordinatlar = koseler(noktalar)
    x_listesi = [x for x, y in koordinatlar]
    y_listesi = [y for x, y in koordinatlar]
    ax.plot(x_listesi, y_listesi, label=terim, **stil)


def uyelik_grafigi(degisken_adi, kumeler, deger):
    fig, ax = plt.subplots(figsize=(5, 2.5))
    for terim, noktalar in kumeler.items():
        terimi_ciz(ax, terim, noktalar)
    ax.axvline(deger, color="red", linestyle="--")
    ax.set_ylim(0, 1.05)
    ax.set_title(f"{degisken_adi} = {deger}")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def cikis_grafigi(cikis_kumeleri, birlesik_cikis, aciliyet):
    fig, ax = plt.subplots(figsize=(8, 3))
    for terim, noktalar in cikis_kumeleri.items():
        terimi_ciz(ax, terim, noktalar, linestyle="--", linewidth=0.8)
    x_listesi = [x for x, mu in birlesik_cikis]
    mu_listesi = [mu for x, mu in birlesik_cikis]
    ax.fill_between(x_listesi, mu_listesi, alpha=0.4, color="orange", label="birleşik çıkış")
    ax.axvline(aciliyet, color="black", linewidth=2, label=f"centroid = {aciliyet}")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Aciliyet")
    ax.legend(fontsize=8)
    fig.tight_layout()
    return fig


def dugum_cubuk_grafigi(minimax, alfabeta_sirasiz, alfabeta_sirali):
    fig, ax = plt.subplots(figsize=(5, 3))
    adlar = ["Minimax", "α-β (sırasız)", "α-β (sıralı)"]
    cubuklar = ax.bar(adlar, [minimax, alfabeta_sirasiz, alfabeta_sirali])
    ax.bar_label(cubuklar)
    ax.set_ylabel("Düğüm sayısı")
    ax.set_title("Aynı derinlikte ziyaret edilen düğümler")
    fig.tight_layout()
    return fig


def tasarruf_cizgi_grafigi(derinlikler, sirasiz_tasarruf, sirali_tasarruf):
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.plot(derinlikler, sirasiz_tasarruf, marker="o", label="sırasız")
    ax.plot(derinlikler, sirali_tasarruf, marker="o", label="sıralı")
    ax.set_xlabel("Derinlik sınırı")
    ax.set_ylabel("Tasarruf (%)")
    ax.set_title("Derinliğe göre budama tasarrufu")
    ax.legend()
    fig.tight_layout()
    return fig


def karsilastirma_cubuk_grafikleri(algoritmalar, maliyetler, dugum_sayilari):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3))
    ax1.bar(algoritmalar, maliyetler)
    ax1.set_title("Yol maliyeti (sn)")
    ax2.bar(algoritmalar, dugum_sayilari)
    ax2.set_title("Genişletilen düğüm sayısı")
    fig.tight_layout()
    return fig

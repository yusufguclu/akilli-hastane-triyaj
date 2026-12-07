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

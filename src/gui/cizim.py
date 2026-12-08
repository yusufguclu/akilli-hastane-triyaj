import matplotlib.pyplot as plt
import streamlit as st

ACIK_RENKLER = {"arka_plan": "#EEF2F7", "yazi": "#111827", "cizgi": "#6B7280",
                "vurgu": "#1E3A8A", "yol": "#C026D3"}
KOYU_RENKLER = {"arka_plan": "#0B1220", "yazi": "#E2E8F0", "cizgi": "#94A3B8",
                "vurgu": "#60A5FA", "yol": "#F472B6"}


def tema_renkleri():
    if st.context.theme.type == "dark":
        return KOYU_RENKLER
    return ACIK_RENKLER


def temayi_uygula(fig, ax):
    renk = tema_renkleri()
    fig.patch.set_facecolor(renk["arka_plan"])
    ax.set_facecolor(renk["arka_plan"])
    ax.tick_params(colors=renk["yazi"])
    for yazi in (ax.title, ax.xaxis.label, ax.yaxis.label):
        yazi.set_color(renk["yazi"])
    for kenar in ax.spines.values():
        kenar.set_color(renk["cizgi"])
    if ax.get_legend():
        ax.get_legend().get_frame().set_facecolor(renk["arka_plan"])
        ax.get_legend().get_frame().set_edgecolor(renk["cizgi"])
        for yazi in ax.get_legend().get_texts():
            yazi.set_color(renk["yazi"])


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
    temayi_uygula(fig, ax)
    fig.tight_layout()
    return fig


def cikis_grafigi(cikis_kumeleri, birlesik_cikis, aciliyet):
    fig, ax = plt.subplots(figsize=(8, 3))
    for terim, noktalar in cikis_kumeleri.items():
        terimi_ciz(ax, terim, noktalar, linestyle="--", linewidth=0.8)
    x_listesi = [x for x, mu in birlesik_cikis]
    mu_listesi = [mu for x, mu in birlesik_cikis]
    ax.fill_between(x_listesi, mu_listesi, alpha=0.4, color="orange", label="birleşik çıkış")
    ax.axvline(aciliyet, color=tema_renkleri()["yazi"], linewidth=2, label=f"centroid = {aciliyet}")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Aciliyet")
    ax.legend(fontsize=8)
    temayi_uygula(fig, ax)
    fig.tight_layout()
    return fig


def dugum_cubuk_grafigi(minimax, alfabeta_sirasiz, alfabeta_sirali):
    fig, ax = plt.subplots(figsize=(5, 3))
    adlar = ["Minimax", "α-β (sırasız)", "α-β (sıralı)"]
    cubuklar = ax.bar(adlar, [minimax, alfabeta_sirasiz, alfabeta_sirali], color=tema_renkleri()["vurgu"])
    ax.bar_label(cubuklar, color=tema_renkleri()["yazi"])
    ax.set_ylabel("Düğüm sayısı")
    ax.set_title("Aynı derinlikte ziyaret edilen düğümler")
    temayi_uygula(fig, ax)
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
    temayi_uygula(fig, ax)
    fig.tight_layout()
    return fig


def karsilastirma_cubuk_grafikleri(algoritmalar, maliyetler, dugum_sayilari):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3))
    ax1.bar(algoritmalar, maliyetler, color=tema_renkleri()["vurgu"])
    ax1.set_title("Yol maliyeti (sn)")
    ax2.bar(algoritmalar, dugum_sayilari, color=tema_renkleri()["vurgu"])
    ax2.set_title("Genişletilen düğüm sayısı")
    temayi_uygula(fig, ax1)
    temayi_uygula(fig, ax2)
    fig.tight_layout()
    return fig


KAT_ARALIGI = 25
EGIM = 0.6
KENAR_STILLERI = {
    "koridor": {"color": "gray", "linewidth": 1},
    "asansor": {"color": "tab:blue", "linestyle": "--", "linewidth": 1.5},
    "merdiven": {"color": "tab:green", "linestyle": "--", "linewidth": 1.5},
    "kopru": {"color": "tab:orange", "linewidth": 2.5},
}


def harita_noktasi(dugum):
    return dugum["x"] + dugum["y"] * EGIM, dugum["y"] + dugum["kat"] * KAT_ARALIGI


def kenari_ciz(ax, graf, kenar, kapali_mi):
    x1, y1 = harita_noktasi(graf.dugum(kenar["a"]))
    x2, y2 = harita_noktasi(graf.dugum(kenar["b"]))
    if kapali_mi:
        ax.plot([x1, x2], [y1, y2], color="red", linestyle="--", linewidth=3.5, zorder=9)
        ax.plot((x1 + x2) / 2, (y1 + y2) / 2, "X", color="red", markersize=16,
                markeredgecolor="white", zorder=10)
    else:
        stil = dict(KENAR_STILLERI[kenar["tur"]])
        if kenar["tur"] == "koridor":
            stil["color"] = tema_renkleri()["cizgi"]
        ax.plot([x1, x2], [y1, y2], zorder=1, **stil)


def dugumu_ciz(ax, dugum_id, dugum):
    renk = tema_renkleri()
    x, y = harita_noktasi(dugum)
    if dugum["tur"] in ("unite", "giris"):
        ax.plot(x, y, "o", color=renk["vurgu"], markersize=11, zorder=4)
        ax.text(x, y + 2.2, dugum_id, fontsize=12, ha="center", color=renk["yazi"], zorder=9)
    else:
        ax.plot(x, y, "o", color=renk["cizgi"], markersize=4, zorder=4)


def yolu_ciz(ax, graf, yol):
    noktalar = [harita_noktasi(graf.dugum(dugum_id)) for dugum_id in yol]
    ax.plot([x for x, y in noktalar], [y for x, y in noktalar],
            color=tema_renkleri()["yol"], linewidth=4, alpha=0.8, zorder=7)
    ax.plot(*noktalar[0], "o", color="limegreen", markersize=16, zorder=8)
    ax.plot(*noktalar[-1], "o", color="red", markersize=16, zorder=8)


def zemin_ciz(graf, kapali_kenarlar):
    kapali_kume = {frozenset(cift) for cift in kapali_kenarlar}
    fig, ax = plt.subplots(figsize=(12, 7))
    fig.patch.set_facecolor(tema_renkleri()["arka_plan"])

    for kenar in graf.kenarlar:
        kapali_mi = frozenset((kenar["a"], kenar["b"])) in kapali_kume
        kenari_ciz(ax, graf, kenar, kapali_mi)
    for dugum_id, dugum in graf.dugumler.items():
        dugumu_ciz(ax, dugum_id, dugum)

    katlar = sorted({dugum["kat"] for dugum in graf.dugumler.values()})
    for kat in katlar:
        ax.text(-5, kat * KAT_ARALIGI + 7.5, f"Kat {kat}", fontsize=16, ha="right", va="center",
                color=tema_renkleri()["yazi"])
    return fig, ax


def bitir(fig, ax):
    ax.set_xlim(-14, 86)
    ax.axis("off")
    fig.tight_layout()
    return fig


def harita_ciz(graf, yol, kapali_kenarlar):
    fig, ax = zemin_ciz(graf, kapali_kenarlar)
    if yol:
        yolu_ciz(ax, graf, yol)
    return bitir(fig, ax)


BACAK_RENKLERI = ["#EC4899", "#22D3EE", "#A855F7", "#FACC15", "#84CC16"]


def bacak_rengi(sira):
    return BACAK_RENKLERI[(sira - 1) % len(BACAK_RENKLERI)]


def numara_rozeti(ax, x, y, sira):
    ax.text(x, y, str(sira), fontsize=11, fontweight="bold", color="white", ha="center", va="center",
            zorder=12, bbox=dict(boxstyle="circle,pad=0.3", facecolor=bacak_rengi(sira), edgecolor="white"))


def yolculuk_haritasi(graf, yollar, kapali_kenarlar):
    """yollar: her bacağın düğüm listesi; tek düğümlü bacakta hasta aynı ünitede kalır."""
    fig, ax = zemin_ciz(graf, kapali_kenarlar)
    rozet_sayisi = {}
    for sira, yol in enumerate(yollar, start=1):
        renk = bacak_rengi(sira)
        kayma = (sira - (len(yollar) + 1) / 2) * 1.0
        noktalar = [harita_noktasi(graf.dugum(dugum_id)) for dugum_id in yol]
        if len(noktalar) > 1:
            ax.plot([x + kayma for x, y in noktalar], [y + kayma for x, y in noktalar],
                    color=renk, linewidth=4, alpha=0.9, zorder=7, label=f"{sira}. {yol[0]} → {yol[-1]}")
        else:
            ax.plot(*noktalar[0], "o", markersize=26, markerfacecolor="none", markeredgecolor=renk,
                    markeredgewidth=3, zorder=7, label=f"{sira}. {yol[0]} (aynı ünitede)")
        x, y = noktalar[-1]
        onceki = rozet_sayisi.get(yol[-1], 0)
        rozet_sayisi[yol[-1]] = onceki + 1
        numara_rozeti(ax, x + 3.5 + onceki * 3.5, y + 0.5, sira)

    if yollar:
        ax.plot(*harita_noktasi(graf.dugum(yollar[0][0])), "o", color="limegreen", markersize=16, zorder=8)
        ax.plot(*harita_noktasi(graf.dugum(yollar[-1][-1])), "o", color="red", markersize=16, zorder=8)
        renk = tema_renkleri()
        gosterge = ax.legend(loc="upper right", fontsize=11, facecolor=renk["arka_plan"],
                             edgecolor=renk["cizgi"], labelcolor=renk["yazi"])
        gosterge.set_zorder(13)
    return bitir(fig, ax)

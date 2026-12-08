"""Teknik rapordaki ölçüm tablolarını yeniden üretir.

Çalıştırma: .venv\\Scripts\\python -m scripts.rapor_olcumleri
"""

import json
import statistics
from pathlib import Path

from src.adversarial.alfabeta import budama_analizi
from src.core.graf import Graf
from src.core.modeller import AcilVaka, KaynakDurumu, PlanliOperasyon
from src.pipeline import DERINLIK_SINIRI, hasta_yolculugu, kaynak_durumu_olustur, oyun_aciliyeti
from src.search.bilgili import astar, greedy
from src.search.bilgisiz import bfs, dfs, ids, ucs
from src.search.sezgisel import kabul_edilebilir_mi, manhattan_sezgisel, sld_sezgisel
from src.senaryo import TANI_PROFILLERI, hastane_durumu_uret, senaryo_uret

KIYASLAMA = Path(__file__).resolve().parents[1] / "data" / "kiyaslama.json"
TEKRAR = 50


def algoritmalar(graf, hedef):
    hs = sld_sezgisel(graf, hedef)
    hm = manhattan_sezgisel(graf, hedef)
    return {
        "BFS": lambda s: bfs(graf, s, hedef),
        "DFS": lambda s: dfs(graf, s, hedef),
        "IDS": lambda s: ids(graf, s, hedef),
        "UCS": lambda s: ucs(graf, s, hedef),
        "Greedy-SLD": lambda s: greedy(graf, s, hedef, hs),
        "A*-SLD": lambda s: astar(graf, s, hedef, hs),
        "Greedy-Manhattan": lambda s: greedy(graf, s, hedef, hm),
        "A*-Manhattan": lambda s: astar(graf, s, hedef, hm),
    }


def kiyaslama_rotalari(kiyaslama):
    for rota in kiyaslama["rotalar"]:
        graf = Graf()
        for a, b in rota["kapali_kenarlar"]:
            graf.kenar_kapat(a, b)
        print(f"\n{rota['ad']}")
        for ad, calistir in algoritmalar(graf, rota["hedef"]).items():
            sureler = []
            for _ in range(TEKRAR):
                sonuc = calistir(rota["baslangic"])
                sureler.append(sonuc.sure_ms)
            print(f"  {ad:17} maliyet={sonuc.maliyet:g} genisletilen={sonuc.genisletilen_dugum_sayisi} "
                  f"sure_ms={statistics.median(sureler):.3f}")


def tum_ciftler():
    graf = Graf()
    toplam_genisletilen = {}
    optimal = {}
    maliyet_orani = {}
    cift = 0
    for hedef in graf.dugumler:
        calistiricilar = algoritmalar(graf, hedef)
        for baslangic in graf.dugumler:
            if baslangic == hedef:
                continue
            cift += 1
            sonuclar = {ad: calistir(baslangic) for ad, calistir in calistiricilar.items()}
            en_iyi = sonuclar["UCS"].maliyet
            for ad, sonuc in sonuclar.items():
                toplam_genisletilen[ad] = toplam_genisletilen.get(ad, 0) + sonuc.genisletilen_dugum_sayisi
                optimal[ad] = optimal.get(ad, 0) + (sonuc.maliyet == en_iyi)
                maliyet_orani[ad] = maliyet_orani.get(ad, 0) + sonuc.maliyet / en_iyi
    print(f"\nTüm düğüm çiftleri ({cift})")
    for ad in toplam_genisletilen:
        print(f"  {ad:17} ort_genisletilen={toplam_genisletilen[ad] / cift:.2f} "
              f"optimal=%{100 * optimal[ad] / cift:.1f} ort_maliyet_orani={maliyet_orani[ad] / cift:.3f}")
    for ad, uret in (("SLD", sld_sezgisel), ("Manhattan", manhattan_sezgisel)):
        uygun = all(kabul_edilebilir_mi(graf, hedef, uret(graf, hedef)) for hedef in graf.dugumler)
        print(f"  {ad} tüm hedefler için kabul edilebilir: {uygun}")


def budama_tablosu(kiyaslama):
    k = kiyaslama["kaynak"]
    durum = KaynakDurumu(
        bos_ybu_yatagi=k["ybu"],
        bos_ameliyathane=k["ameliyathane"],
        musait_cerrahi_ekip=k["cerrahi_ekip"],
        acil_vakalar=[AcilVaka(v["id"], float(v["aciliyet"]), v["gereken_kaynak"]) for v in k["acil_vakalar"]],
        planli_operasyonlar=[PlanliOperasyon(v["id"], float(v["oncelik"]), v["gereken_kaynak"])
                             for v in k["planli_operasyonlar"]],
    )
    print("\nBudama (kıyaslama kaynak durumu)")
    for derinlik in range(2, 9):
        for sirali in (False, True):
            a = budama_analizi(durum, derinlik, sirali=sirali)
            print(f"  derinlik={derinlik} sirali={sirali} minimax={a['minimax_dugum_sayisi']} "
                  f"alfabeta={a['alfabeta_dugum_sayisi']} budanan_dal={a['budanan_dal_sayisi']} "
                  f"tasarruf=%{a['tasarruf_yuzdesi']} deger={a['deger']:g}")


def uctan_uca(tohum_sayisi=5):
    dogru = 0
    toplam = 0
    tasarruflar = {False: [], True: []}
    for tani in TANI_PROFILLERI:
        for tohum in range(tohum_sayisi):
            hasta, gizli, gercek = senaryo_uret(tohum, tani)
            hastane = hastane_durumu_uret(tohum)
            sonuc = hasta_yolculugu(hasta, gizli, gercek, hastane)
            toplam += 1
            dogru += bool(sonuc.tani_dogru_mu)
            son = sonuc.tani_gecmisi[-1]
            if sonuc.kaynak_karari is None:
                continue
            durum = kaynak_durumu_olustur(hastane, hasta, oyun_aciliyeti(sonuc.triyaj, son), son.gereken_kaynak)
            for sirali in (False, True):
                tasarruflar[sirali].append(budama_analizi(durum, DERINLIK_SINIRI, sirali)["tasarruf_yuzdesi"])
    print(f"\nUçtan uca: {dogru}/{toplam} doğru tanı")
    for sirali, liste in tasarruflar.items():
        print(f"  sirali={sirali}: {len(liste)} oyun, ort tasarruf %{statistics.mean(liste):.1f}, "
              f"en az %{min(liste)}, en çok %{max(liste)}")


if __name__ == "__main__":
    kiyaslama = json.loads(KIYASLAMA.read_text(encoding="utf-8"))
    kiyaslama_rotalari(kiyaslama)
    tum_ciftler()
    budama_tablosu(kiyaslama)
    uctan_uca()

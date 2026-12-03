# Rol 6 — α-β Budama & Analiz

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim |
|---|---|
| α-β budama | `src/adversarial/alfabeta.py` |
| Statik değerlendirme fonksiyonu e(p) | `src/adversarial/degerlendirme.py` |
| Budama analizi: aynı ağaçta Minimax vs α-β düğüm sayısı, budanan düğüm, yüzde tasarruf | `KaynakKarari.istatistik` + rapor tablosu |
| Slayt testleri | `tests/test_alfabeta.py` |

İlgili slaytlar: **Hafta 6** slayt 30–51 (statik değerlendirme, α-β prosedürü, arama etkinliği, sıralamanın önemi).

## 2. Alınmış kararlar

- **Aynı oyun, aynı ağaç, aynı derinlik:** Rol 5'in `oyun.py`'si kullanılır; karşılaştırma adil olmalı.
- α: MAX'ın şu ana kadar garanti ettiği en iyi değer. β: MIN'in garanti ettiği en iyi (en düşük) değer. α ≥ β → budama.
- **Statik değerlendirme e(p)** — hocanın tic-tac-toe e(p)'si ("MAX için hâlâ tamamlanabilir hat − MIN için") mantığıyla:
  e(p) = (şu ana kadarki fayda) + (MAX'ın kalan kaynaklarla hâlâ atayabileceği en değerli vakalar) − (MIN'in aynısı).
  Kesin formül Rol 5 ile birlikte belirlenir; raporda gerekçesi yazılır.
- **Bonus analiz:** Hamleler e(p)'ye göre **sıralı** (MAX için azalan, MIN için artan) ve **sırasız** üretilip budama oranı karşılaştırılır (Hafta 6 slayt 43).

## 3. Arayüz

```python
alfabeta(durum, derinlik, alpha, beta, max_mi, degerlendir, sayac) -> float
en_iyi_hamle_alfabeta(durum, derinlik_siniri, degerlendir, sirali=False) -> (hamle, deger, ziyaret_edilen, budanan)
statik_degerlendirme(durum) -> float
budama_analizi(kaynak_durumu, derinlik_siniri) -> dict
    # {"minimax_dugum_sayisi", "alfabeta_dugum_sayisi", "budanan_dugum_sayisi", "tasarruf_yuzdesi", "ayni_karar_mi"}
```

`ayni_karar_mi` her zaman `True` olmalı: budama sonucu değiştirmez (Hafta 6 slayt 42). Bunu test edin.

## 4. Slayt testleri

- Ağaç `[[3, 12, 8], [2, 4, 6], [14, 5, 2]]` (MAX kök): değer **3**; α-β ikinci dalda 2'yi görünce 4 ve 6'yı **budar** → 7 yaprak ziyaret (Minimax'ta 9).
- Hafta 6 slayt 41 örneği (A = 3, B budanır, C = 3, D ve E budanır) — slayt görselinden ağacı çıkarıp test edin.
- Mükemmel sıralı ağaç örneği (slayt 51) ile sıralamanın etkisi.

## 5. Savunmada sorulabilecek sorular

- α ve β neyi temsil eder? Hangi düğümde hangisi güncellenir?
- Budama neden sonucu değiştirmez?
- En iyi durumda α-β kaç düğüme bakar? (O(b^(m/2)) — "aynı sürede iki kat derine")
- Hamle sıralaması neden budamayı etkiler? Sizin sonuçlarınızda fark ne kadar?
- Statik değerlendirme fonksiyonunuz neden makul? Sıfıra yakın değer ne anlama gelir? (Hafta 6 slayt 18)

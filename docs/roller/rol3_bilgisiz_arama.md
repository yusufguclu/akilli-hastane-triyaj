# Rol 3 — Bilgisiz Arama Algoritmaları

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim | Puan |
|---|---|---|
| BFS, DFS, IDS, UCS | `src/search/bilgisiz.py` | Modül 2 (25 puan, Rol 4 ile ortak) |
| Slayt testleri | `tests/test_bilgisiz.py` | |
| Karşılaştırma tablosuna katkı (maliyet, süre, genişletilen düğüm) | rapor | |

İlgili slaytlar: **Hafta 3** (problem formülasyonu), **Hafta 4** (bilgisiz arama — tamamı).

## 2. Alınmış kararlar

- **DFS ve IDS'nin ikisi de** yazılır (PDF "veya" diyor; ikisi birlikte DFS'nin optimal olmamasını ve IDS'nin çözümünü gösterir).
- **Graf araması:** `closed_list` tutulur (hastane haritasında döngüler var).
- **Hedef testi düğüm genişletilirken** (OPEN'dan çıkarılınca) yapılır. Hocanın tablolarındaki "genişletilen düğüm sayısı (hedef dahil)" sayımıyla birebir uyum için. UCS'de bu zorunludur (Hafta 4 "Önemli!" slaytı).
- **UCS:** öncelik kuyruğu (`heapq`) + **iyileştirme**: OPEN'daki bir düğüme daha ucuz yol bulunursa maliyet ve ata güncellenir (Hafta 4 slayt 17–25).
- **Eşitlik:** Eşit maliyette önce eklenen önce çıkar (`(maliyet, sira_no, dugum)` üçlüsüyle). Sonuçlar her çalıştırmada aynı olur.
- Algoritmalar grafın ne olduğunu bilmez; sadece `graf.komsular(dugum_id)` → `[(komsu_id, maliyet), ...]` çağırır.
  Bu sayede aynı kod hastane haritasında, şehir ağında (yedek plan) ve testteki slayt grafında çalışır.

## 3. Arayüz (sözleşme)

```python
bfs(graf, baslangic, hedef) -> AramaSonucu
dfs(graf, baslangic, hedef) -> AramaSonucu
ids(graf, baslangic, hedef, max_derinlik=50) -> AramaSonucu
ucs(graf, baslangic, hedef) -> AramaSonucu
```

`AramaSonucu` alanları `src/core/modeller.py`'de: `algoritma, bulundu, yol, maliyet, genisletilen_dugum_sayisi, sure_ms, adimlar`.
`adimlar` her genişletmede `AramaAdimi(genisletilen, open_list, closed_list)` kaydı tutar — GUI slayttaki OPEN/CLOSED tablosunu buradan çizer.
`open_list` elemanları `ListeElemani(dugum, g, ata)` (UCS'de slayttaki `A(1)` gösterimi için `g` ve `f = g` doldurulur), `closed_list` elemanları düğüm kimlikleridir.

**Başlangıç = hedef** durumunda: `bulundu=True`, `yol=[baslangic]`, `maliyet=0`, `genisletilen_dugum_sayisi=1` (ör. hasta zaten ACIL'deyken ACIL'de yapılan EKG istenirse).

## 4. Slayt testleri (beklenen sonuçlar)

**Test grafı — Hafta 4, slayt 9 (yönlü):** S→A 1, S→B 5, S→C 8, A→D 3, A→E 7, A→G 9, B→G 4, C→G 5

| Algoritma | Yol | Maliyet | Genişletilen (hedef dahil) |
|---|---|---|---|
| BFS | S A G | 10 | 7 (S A B C D E G) |
| DFS | S A G | 10 | 5 (S A D E G) |
| UCS | S B G | 9 | 7 (S A D B C E G) |
| IDS | S A G | 10 | derinlik 2'de bulunur |

**UCS iyileştirme testi — Hafta 4, slayt 18–25:** S–A 1, A–B 1, S–C 5, B–C 1, B–G 100, C–D 5, D–E 5, E–F 5, F–G 5.
Beklenen: C'nin maliyeti 5 → 3 (ata S → B), G'nin maliyeti 102 → 23 güncellenir; yol S A B C D E F G, maliyet **23**.

Testte slayt grafı için `komsular()` metodu olan küçük bir yardımcı sınıf yeterlidir (algoritma sadece bunu çağırır).

**Dikkat — slayttaki BFS tablosu ile bizim OPEN listemiz farklı görünecek, bu bir hata değil:**
Slayt **ağaç araması** gösteriyor; G'ye üç farklı yoldan ulaşıldığı için OPEN'da `G G' G"` diye üç kopya var.
Biz **graf araması** yapıyoruz (CLOSED + OPEN'da zaten olan düğüm tekrar eklenmez), bu yüzden OPEN'da tek G görünür.
Bulunan yol, maliyet ve genişletilen düğüm sayısı (7) yine slaytla aynıdır. Bu farkı savunmada açıklayabilmelisiniz.

## 5. Kiminle çalışırsın

- **Rol 2:** Graf formatı ve `komsular()` arayüzü.
- **Rol 4:** Aynı `AramaSonucu` tipi ve aynı adım kaydı biçimi — altı algoritma (BFS, DFS, IDS, UCS, Greedy, A*) tek tabloda karşılaştırılacak.
- **Rol 10:** OPEN/CLOSED tablosunun GUI'de gösterimi.

## 6. Savunmada sorulabilecek sorular

- BFS neden kuyruk (FIFO), DFS neden yığın (LIFO) kullanır?
- CLOSED listesi olmasaydı hastane haritasında ne olurdu?
- UCS'de hedef kuyruğa eklenince neden durmuyoruz? (Hafta 4 "Önemli!" slaytı)
- UCS'nin "iyileştirme" adımı ne yapıyor? Slayttaki C düğümünü anlat.
- BFS hangi koşulda optimaldir? Hastane haritasında neden optimal değil?
- IDS neden aynı düğümleri tekrar genişletir, buna rağmen neden tercih edilir?
- Zaman/bellek karmaşıklıkları: O(b^d), O(b^m), O(bm), O(b^(C*/ε)) ne anlama geliyor?

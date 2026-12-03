# Rol 4 — Bilgili (Sezgisel) Arama Algoritmaları

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim |
|---|---|
| Greedy Best-First, A* | `src/search/bilgili.py` |
| Sezgisel fonksiyonlar h(n): Manhattan ve kuş uçuşu (SLD) | `src/search/sezgisel.py` |
| Kabul edilebilirlik (admissible) kontrolü | `tests/test_sezgisel.py` |
| Slayt testleri | `tests/test_bilgili.py` |

İlgili slaytlar: **Hafta 5** (bilgili arama — Greedy, A*, optimallik, yol silme, 8-puzzle sezgiselleri).

## 2. Alınmış kararlar

- Greedy: f(n) = h(n). A*: f(n) = g(n) + h(n).
- Graf araması + **yol silme** (Hafta 5 slayt 32, 39): bir düğüme daha ucuz yol bulunursa eskisi atılır.
- Hedef testi genişletmede (Rol 3 ile aynı). Eşitlikte önce eklenen önce.
- IDA* ve SMA* **yazılmaz** (PDF zorunlu tutmuyor).
- Sezgisel, algoritmaya **fonksiyon olarak** verilir: `h(dugum_id) -> float`. Böylece slayttaki tablo sezgiseli de, hastanedeki koordinat sezgiseli de aynı A* koduyla çalışır.
- Hastane maliyeti **saniye** olduğu için sezgisel de saniye döndürür (bkz. Rol 2 notu, Bölüm 5):
  - h_Manhattan = (|Δx| + |Δy|) / robot_max_hiz + |Δkat| × en_hizli_kat_gecisi
  - h_SLD = √(Δx² + Δy²) / robot_max_hiz + |Δkat| × en_hizli_kat_gecisi
- **Not:** Manhattan, koridorlar eksenlere paralelse kabul edilebilirdir; çapraz kenar varsa gerçek maliyeti aşabilir. Bunu bir testle kontrol et ve raporda tartış (puan getirir).

## 3. Arayüz

```python
greedy(graf, baslangic, hedef, h) -> AramaSonucu
astar(graf, baslangic, hedef, h) -> AramaSonucu

manhattan_sezgisel(graf, hedef) -> fonksiyon   # h(dugum_id) döndürür
sld_sezgisel(graf, hedef) -> fonksiyon
kabul_edilebilir_mi(graf, hedef, h) -> bool    # her düğüm için h(n) <= gerçek en ucuz maliyet (UCS ile)
```

`AramaSonucu.adimlar` kaydında `open_list` elemanları `ListeElemani(dugum, g, h, f, ata)` olarak tutulur
(GUI'de slayttaki "A 3 + 10.4 = 13.4" gösterimi → `g=3, h=10.4, f=13.4`). Greedy'de `f = h`, A*'da `f = g + h`.

**Başlangıç = hedef** durumunda: `bulundu=True`, `yol=[baslangic]`, `maliyet=0`, `genisletilen_dugum_sayisi=1`.

## 4. Slayt testleri (beklenen sonuçlar)

**Test grafı — Hafta 5, slayt 27–28 (yönsüz):**
S–A 3, S–D 4, A–B 4, A–D 5, B–C 4, B–E 5, D–E 2, E–F 4, F–G 3
h: S 11.0, A 10.4, B 6.7, C 4.0, D 8.9, E 6.9, F 3.0, G 0

| Algoritma | Yol | Maliyet | Genişletme sırası |
|---|---|---|---|
| A* | S D E F G | 13 | S(11) → D(12.9) → E(12.9) → F(13.0) → G(13.0) — A(13.4) açılmaz |
| Greedy | S D E F G | 13 | S → D(8.9) → E(6.9) → F(3.0) → G(0) |

(Bu grafta ikisi aynı yolu buluyor; hastane haritasında Greedy'nin optimal olmadığı bir başlangıç-hedef çifti bulup raporda gösterin.)

## 5. Kiminle çalışırsın

- **Rol 2:** Düğüm koordinatları, kat bilgisi, kenar maliyetlerinin sezgiselle uyumu.
- **Rol 3:** Aynı `AramaSonucu` biçimi; UCS ile kabul edilebilirlik kontrolü.

## 6. Savunmada sorulabilecek sorular

- Greedy neden optimal değil, neden döngüye girebilir? (Hafta 5 Iasi–Neamt örneği)
- A*'ın optimal olması için h(n) hangi koşulu sağlamalı? Neden?
- Manhattan ile SLD arasındaki fark ne? Hangisi daha "bilgili", hangisi her zaman kabul edilebilir?
- h(n) = 0 olursa A* neye dönüşür?
- Yol silme ne işe yarar? Genişletilen düğüm sayısını nasıl azaltır?
- Kat farkını sezgisele nasıl kattınız ve neden kabul edilebilir kalıyor?

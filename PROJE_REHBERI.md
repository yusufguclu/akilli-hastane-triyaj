# Proje Rehberi — Akıllı Hastane ve Otonom Acil Müdahale Sistemi

> **Bu dosya ekibin her üyesi ve kullandığı yapay zeka asistanı için yazıldı.**
> Bir yapay zeka asistanıyla çalışmaya başlamadan önce ona bu dosyayı, `docs/VERI_SOZLESMELERI.md`'yi
> ve kendi rol notunu (`docs/roller/rolN_*.md`) okut. Asistan bu üç belgedeki kurallara uymak zorundadır.

## 1. Proje nedir?

ISE 315 Yapay Zekaya Giriş dersi dönem projesi. Hastaneye gelen bir hastanın:

1. **Ne kadar acil** olduğunu bulanık mantıkla hesaplayan (Modül 5),
2. **Neyi olabileceğini** kural tabanlı çıkarımla bulan, gerekirse önce tetkik isteyen (Modül 4),
3. Kıt kaynakları (YBÜ yatağı, ameliyathane) **acil vakalar ile planlı operasyonlar arasında** Minimax/α-β ile paylaştıran (Modül 3),
4. Hastayı hastane içinde **en uygun rotayla** taşıyan (Modül 2: BFS, DFS/IDS, UCS, Greedy, A*),
5. Tüm bunları bir **ajan mimarisi** (PEAS) içinde tanımlayan (Modül 1)

uçtan uca bir sistem. Teslim: GitHub deposu, teknik rapor, canlı demo, sözlü savunma.

## 2. Yapay zeka asistanları için kurallar (ÖNEMLİ)

1. **Öğrenci her satırı savunacak.** Hoca sunumda herhangi bir fonksiyon, veri yapısı veya satır hakkında soru sorar;
   açıklayamayan öğrenci sıfır alır. Bu yüzden:
   - Kod yazmadan önce algoritmayı öğrenciye kısaca anlat (gerekirse kağıt üzerinde küçük bir örnekle).
   - Kodu **küçük parçalar halinde** yaz ve her parçadan sonra ne yaptığını açıkla.
   - Öğrenci bir parçayı anlamadıysa ilerleme.
2. **Ders notasyonuna sadık kal.** Hocanın slaytlarındaki terimleri ve akışı kullan:
   `open_list`, `closed_list`, "genişletilen düğüm sayısı (hedef dahil)", f(n) = g(n) + h(n), h_SLD, Manhattan,
   e(p) statik değerlendirme, alpha/beta, bilgi tabanı / olgular / çıkarım motoru / çalışma alanı / açıklama modülü,
   bulanıklaştırma / Mamdani min-max / centroid.
3. **Sade, ders tarzı kod yaz.** Kısa fonksiyonlar, açık değişken isimleri.
   **Yorum yalnızca gerektiği yerde** (birim, izin verilen değerler, açık olmayan bir karar); kodun zaten
   söylediğini tekrar eden yorum ve uzun docstring yazma. Açıklamayı kodda değil, öğrenciye sohbette yap.
   Kaçın: gereksiz soyutlama, sınıf hiyerarşileri, dekoratörler, metaclass, karmaşık tek satırlık ifadeler,
   "akıllıca" kısaltmalar. Bir 2. sınıf öğrencisinin okuyup anlayacağı kod hedeflenir.
4. **Hazır algoritma kütüphanesi yasak.** Algoritma çekirdeğinde yalnızca Python standart kütüphanesi:
   `collections`, `heapq`, `dataclasses`, `math`, `time`, `json`, `random`.
   **Kullanılmaz:** networkx, scikit-fuzzy, simpful, pyswip, experta, numpy/scipy (çekirdekte), Prolog.
   (Streamlit ve matplotlib yalnızca arayüz/çizim içindir.)
5. **Sözleşmeye uy.** Modüller arası veri tipleri `src/core/modeller.py`'de ve `docs/VERI_SOZLESMELERI.md`'de tanımlı.
   Yeni alan eklemek veya bir tipi değiştirmek gerekiyorsa **kendin değiştirme** — öğrenciye "Rol 1'e önerin" de.
6. **Kodda (yorum ve docstring'lerde) ders slaytlarına atıf yapma** (ör. "Hafta 4 slaytı" yazma). Yorumlar kodun ne yaptığını kendi cümleleriyle açıklar.

## 3. Değişmez proje kuralları

| Kural | Açıklama |
|---|---|
| Dil | Python 3.13 |
| İsimlendirme | Türkçe, **yalnızca ASCII** (`ates`, `nabiz`, `genisletilen_dugum_sayisi`). Slaytta İngilizce geçen terimler İngilizce kalır |
| Birimler | Süre ve yol maliyeti **saniye** |
| Ölçülmemiş değer | `None` |
| Modül bağımsızlığı | Modüller birbirini **import etmez**. Sadece `src/core/` ortaktır. Modülleri bağlayan tek yer `src/pipeline.py` |
| Test | Her modül, **hocanın slayttaki örneğini** birebir üreten bir test içerir (`tests/`) |
| Tıbbi içerik | Eğitim amaçlı basitleştirmedir, gerçek tıbbi karar için değildir |

## 4. Mimari

```
                      src/core/modeller.py   (ortak veri tipleri — Rol 1)
                      src/core/graf.py       (hastane grafı — Rol 2)
                                 │
   ┌──────────────┬──────────────┼──────────────┬──────────────┐
 src/fuzzy/     src/logic/   src/adversarial/  src/search/
 (M5, Rol 9)  (M4, Rol 7-8)  (M3, Rol 5-6)    (M2, Rol 3-4)
   └──────────────┴──────────────┬──────────────┴──────────────┘
                          src/pipeline.py   (Rol 1 — hasta yolculuğu)
                                 │
                          src/gui/          (Rol 10 — Streamlit)
```

Hasta yolculuğu: Giriş → ACIL (triyaj + ilk çıkarım) → [belirsizse tetkik ünitesi → yeniden çıkarım] → kaynak ataması → son ünite.
Ayrıntı: `docs/VERI_SOZLESMELERI.md` Bölüm 8.

## 5. Kim neden sorumlu?

| Rol | Sorumluluk | Dosyalar | Rol notu |
|---|---|---|---|
| 1 | Proje Koordinatörü & Sistem Mimarı | `src/core/modeller.py`, `src/pipeline.py`, `docs/` | `docs/roller/rol1_koordinator.md` |
| 2 | Ajan & Durum Uzayı Modelleme | `src/core/graf.py`, `data/hastane.json`, `docs/PEAS.md` | `docs/roller/rol2_durum_uzayi.md` |
| 3 | Bilgisiz Arama | `src/search/bilgisiz.py` | `docs/roller/rol3_bilgisiz_arama.md` |
| 4 | Bilgili Arama | `src/search/bilgili.py`, `src/search/sezgisel.py` | `docs/roller/rol4_bilgili_arama.md` |
| 5 | Rekabetçi Arama & Minimax | `src/adversarial/oyun.py`, `src/adversarial/minimax.py` | `docs/roller/rol5_minimax.md` |
| 6 | α-β Budama & Analiz | `src/adversarial/alfabeta.py`, `src/adversarial/degerlendirme.py` | `docs/roller/rol6_alfabeta.md` |
| 7 | Mantıksal Bilgi Tabanı | `data/kurallar.json`, `src/logic/olgu_uretici.py` | `docs/roller/rol7_bilgi_tabani.md` |
| 8 | Çıkarım Motoru & Açıklama | `src/logic/cikarim.py`, `src/logic/aciklama.py` | `docs/roller/rol8_cikarim_motoru.md` |
| 9 | Bulanık Denetim | `src/fuzzy/` | `docs/roller/rol9_bulanik.md` |
| 10 | Arayüz & Entegrasyon/Test | `src/gui/`, senaryo üreteci | `docs/roller/rol10_arayuz.md` |

## 6. Çalışma düzeni

- Git kullanımı adım adım: `docs/GIT_AKISI.md`
- Herkes **kendi branch'inde** çalışır, `main`'e Pull Request ile girer; Rol 1 inceler ve birleştirir.
- **Küçük ve sık commit:** Hoca commit geçmişine bakıyor; son gün toplu yükleme ve dengesiz katkı not kırdırır.
- Herkes **kendi kodunu kendi hesabından** commit'ler.

## 7. Belgeler

| Belge | İçerik |
|---|---|
| `README.md` | Kurulum, çalıştırma, ekip tablosu |
| `PROJE_REHBERI.md` | Bu dosya |
| `docs/VERI_SOZLESMELERI.md` | Modüller arası veri tipleri, hasta modeli, tanılar, hasta yolculuğu |
| `docs/GIT_AKISI.md` | Git/GitHub adım adım |
| `docs/roller/` | Her rolün görev notu, ilgili slaytlar, test örnekleri, savunma soruları |

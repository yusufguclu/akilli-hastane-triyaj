# Akıllı Hastane ve Otonom Acil Müdahale Sistemi
## (Smart Hospital & Triage AI) — Proje Teknik Raporu

**Ders:** ISE 315 Yapay Zekaya Giriş — Dönem Projesi
**Depo:** <https://github.com/yusufguclu/akilli-hastane-triyaj>
**Dil / araçlar:** Python 3.13, Streamlit (arayüz), matplotlib (çizim), pytest (test)

---

## İçindekiler

1. [Giriş](#1-giriş)
2. [Ekip ve Rol Matrisi](#2-ekip-ve-rol-matrisi)
3. [Sistem Mimarisi ve Veri Akışı](#3-sistem-mimarisi-ve-veri-akışı)
4. [Modül 1 — Ajan Mimarisi ve PEAS](#4-modül-1--ajan-mimarisi-ve-peas)
5. [Modül 2 — Durum Uzayı ve Navigasyon Arama Motoru](#5-modül-2--durum-uzayı-ve-navigasyon-arama-motoru)
6. [Modül 3 — Kaynak Dağıtımı: Minimax ve α-β Budama](#6-modül-3--kaynak-dağıtımı-minimax-ve-α-β-budama)
7. [Modül 4 — Kural Tabanlı Karar Destek ve Çıkarım Motoru](#7-modül-4--kural-tabanlı-karar-destek-ve-çıkarım-motoru)
8. [Modül 5 — Bulanık Triyaj](#8-modül-5--bulanık-triyaj)
9. [Uçtan Uca Örnek: Bir Hastanın Yolculuğu](#9-uçtan-uca-örnek-bir-hastanın-yolculuğu)
10. [Arayüz (GUI)](#10-arayüz-gui)
11. [Test ve Doğrulama](#11-test-ve-doğrulama)
12. [Sınırlılıklar ve Geliştirme Önerileri](#12-sınırlılıklar-ve-geliştirme-önerileri)
13. [Sonuç](#13-sonuç)
- [Ek A — Kurulum ve Çalıştırma](#ek-a--kurulum-ve-çalıştırma)
- [Ek B — Ölçümlerin Yeniden Üretilmesi](#ek-b--ölçümlerin-yeniden-üretilmesi)

---

## 1. Giriş

### 1.1 Problem

Bir hastanenin acil servisine aynı anda farklı ağırlıkta hastalar gelir. Personel her hasta için birkaç kararı hızlıca
vermek zorundadır:

1. **Ne kadar acil?** Vital bulgular kesin sınırlarla ayrılmaz; 37,9 °C ateş "normal" ile "hafif ateş" arasındadır.
2. **Tanı ne olabilir, hangi tetkik gerekir?** Belirtiler, öykü ve tahlil sonuçlarından ön tanıya varılır. Bilgi
   eksikse doğru tetkik istenir.
3. **Kıt kaynak kime verilir?** Yoğun bakım yatağı, ameliyathane ve cerrahi ekip sınırlıdır. Acil vakalar ile planlı
   operasyonlar aynı kaynaklar için yarışır.
4. **Hasta nereye, hangi yoldan götürülür?** Hastane çok katlı ve çok bloklu bir yapıdır. Asansör arızası gibi durumlar
   rotayı değiştirir.

### 1.2 Amaç ve kapsam

Bu proje, yukarıdaki dört kararı derste işlenen yapay zekâ yöntemleriyle veren **uçtan uca bir sistem** kurar.
Her karar bir modüle karşılık gelir; modüller tek bir koordinatör ajan tarafından sırayla çağrılır:

| Karar | Modül | Yöntem |
|---|---|---|
| Aciliyet | M5 — Bulanık triyaj | Üçgen/yamuk üyelik, Mamdani min-max, centroid |
| Ön tanı, tetkik, hedef ünite | M4 — Kural tabanlı çıkarım | İleri ve geri zincirleme, çakışma çözümü, açıklama modülü |
| Kaynak paylaşımı | M3 — Rekabetçi karar | Minimax, α-β budama, statik değerlendirme |
| Rota | M2 — Arama | BFS, DFS, IDS, UCS, Greedy Best-First, A* (SLD ve Manhattan) |
| Bütünün tasarımı | M1 — Ajan mimarisi | PEAS, ortam karakterizasyonu |

Tüm algoritmaların veri yapıları ve çekirdekleri sıfırdan yazılmıştır. Hazır arama, oyun, mantık ya da bulanık mantık
kütüphanesi kullanılmamıştır; yalnızca Python standart kütüphanesi (`heapq`, `collections.deque`, `math`, `json`) ve
arayüz için Streamlit/matplotlib kullanılmıştır.

> Sistem eğitim amaçlı bir simülasyondur. Kural tabanı ve eşikler basitleştirilmiştir; gerçek tıbbi karar için
> kullanılamaz.

---

## 2. Ekip ve Rol Matrisi

| No | Rol / Sorumluluk Alanı | Ad Soyad | Öğrenci No | Sorumlu olduğu dosyalar |
|---|---|---|---|---|
| 1 | Proje Koordinatörü & Sistem Mimarı | _(doldurulacak)_ | _(doldurulacak)_ | `src/core/modeller.py`, `src/pipeline.py`, `src/senaryo.py`, `docs/VERI_SOZLESMELERI.md` |
| 2 | Ajan & Durum Uzayı Modelleme Uzmanı | _(doldurulacak)_ | _(doldurulacak)_ | `docs/PEAS.md`, `data/hastane.json`, `src/core/graf.py` |
| 3 | Bilgisiz Arama Algoritmaları Sorumlusu | _(doldurulacak)_ | _(doldurulacak)_ | `src/search/bilgisiz.py` |
| 4 | Bilgili Arama Algoritmaları Sorumlusu | _(doldurulacak)_ | _(doldurulacak)_ | `src/search/bilgili.py`, `src/search/sezgisel.py` |
| 5 | Rekabetçi Arama & Minimax Sorumlusu | Natnael Nigussu Tilahun | _(doldurulacak)_ | `src/adversarial/oyun.py`, `src/adversarial/minimax.py` |
| 6 | α-β Budama & Analiz Sorumlusu | İsmail Alpak | _(doldurulacak)_ | `src/adversarial/alfabeta.py`, `src/adversarial/degerlendirme.py` |
| 7 | Mantıksal Bilgi Tabanı Mühendisi | _(doldurulacak)_ | _(doldurulacak)_ | `data/kurallar.json`, `src/logic/olgu_uretici.py`, `docs/TANI_TABLOSU.md` |
| 8 | Çıkarım Motoru & Açıklama Modülü Sorumlusu | Yusuf Alperen Sekitaş | _(doldurulacak)_ | `src/logic/cikarim.py`, `src/logic/aciklama.py` |
| 9 | Bulanık Denetim & Matematiksel Modelleme | _(doldurulacak)_ | _(doldurulacak)_ | `src/fuzzy/` |
| 10 | Arayüz (GUI) & Entegrasyon / Test Sorumlusu | Elif Nisa Tosun | B241200044 | `src/gui/`, `data/kiyaslama.json`, `tests/test_entegrasyon.py` |

Her rol kendi dalında (`rol<N>/<konu>`) çalışmış, değişiklikler pull request ve koordinatör incelemesiyle `main` dalına
birleştirilmiştir. `main` dalı korumalıdır (birleştirme için en az bir onay gerekir).

---

## 3. Sistem Mimarisi ve Veri Akışı

### 3.1 Katmanlar ve klasör yapısı

```
src/core/         ortak veri tipleri (modeller.py) ve hastane grafı (graf.py)
src/search/       M2 — bilgisiz ve bilgili arama, sezgisel fonksiyonlar
src/adversarial/  M3 — kaynak paylaşım oyunu, minimax, alfa-beta, statik değerlendirme
src/logic/        M4 — olgu üretici, çıkarım motoru, açıklama modülü
src/fuzzy/        M5 — üyelik, bulanıklaştırma, Mamdani, durulaştırma, triyaj
src/senaryo.py    gizli gerçek tanılı rastgele hasta ve hastane yükü üreteci
src/pipeline.py   hasta yolculuğu: modülleri sırayla çağıran koordinatör ajan
src/gui/          Streamlit arayüzü (algoritma içermez, yalnızca çağırır)
data/             hastane haritası, kural tabanı, kıyaslama senaryoları (JSON)
tests/            birim, entegrasyon ve arayüz testleri
```

### 3.2 Tasarım ilkesi: modüller birbirini tanımaz

Mimarinin temel kuralı şudur: **arama, oyun, mantık ve bulanık modülleri birbirini `import` etmez.** Modüller yalnızca
iki şeyi paylaşır:

- **Ortak veri tipleri** (`src/core/modeller.py`): `Hasta`, `TriyajSonucu`, `TaniSonucu`, `KaynakDurumu`,
  `AramaSonucu`, `SenaryoSonucu` gibi `dataclass`'lar. Her modülün girdisi ve çıktısı bu tiplerle tanımlanmıştır.
  Sözleşmeler `docs/VERI_SOZLESMELERI.md` dosyasında sürümlü olarak tutulur.
- **Tek bağlayıcı** (`src/pipeline.py`): Modülleri doğru sırayla çağıran ve birinin çıktısını diğerine giren yalnızca
  bu dosyadır.

Bu kuralın üç faydası olmuştur:

1. **Paralel geliştirme.** On kişi aynı anda, birbirinin kodunu beklemeden çalışabilmiştir. Bir modül hazır değilken
   arayüz, `modeller.py`'deki tiplerle üretilen örnek verilerle geliştirilmiştir.
2. **Bağımsız test.** Her modül, diğerleri olmadan kendi testleriyle doğrulanabilir.
3. **Değiştirilebilirlik.** Örneğin pipeline'ın kullandığı sezgisel (SLD) tek satırda değiştirilebilir; arama kodu
   etkilenmez. Arama kodu grafa da bağımlı değildir: `komsular(dugum)` sağlayan her graf (ör. şehir ambulans ağı)
   üzerinde çalışır.

### 3.3 Hasta yolculuğu (koordinatör ajan)

Giriş noktası:

```python
hasta_yolculugu(hasta, gizli_tetkikler=None, gercek_tani=None, hastane=None, kapali_kenarlar=None) -> SenaryoSonucu
```

```mermaid
flowchart TD
    G{Giriş noktası} -->|ambulans rampası / helipad<br/>M2: A* rota| A[ACIL]
    G -->|ana giriş| D[Ana giriş triyaj masası]
    A --> T[M5: triyaj_yap → aciliyet, renk]
    D --> T
    T --> C0[M4: tani_koy → ön tanı, durum]
    C0 --> Y{Ana girişte ve<br/>son renk YEŞİL değil?}
    Y -->|evet| SV[M2: acil servise sevk]
    Y -->|hayır| Q
    SV --> Q
    C[M4: yeniden çıkarım] --> Q
    Q{durum = TETKIK_GEREKLI<br/>ve tur < 2?}
    Q -->|evet| R[M2: tetkik ünitesine rota<br/>tetkik sonuçları açılır<br/>bekleme süresi eklenir]
    R --> C
    Q -->|hayır| K{gereken kaynak var mı?}
    K -->|evet| M[M3: kaynak oyunu<br/>Minimax / α-β]
    K -->|hayır| H
    M --> H[M2: hedef üniteye rota]
    H --> S[SenaryoSonucu:<br/>toplam süre, tanı doğru mu?]
```

Akışın adımları ve verilen tasarım kararları:

1. **Muayene yeri.** Ambulans rampası ya da helipaddan gelen hasta A* ile doğrudan acil servise götürülür ve orada
   muayene edilir. Yürüyerek gelen hasta ise ana girişteki **triyaj masasında** muayene edilir; bu adımda yürüme yoktur.
2. **Triyaj (M5).** Beş vital bulgudan 0–100 arası aciliyet ve YEŞİL/SARI/KIRMIZI renk hesaplanır.
3. **Çıkarım (M4).** Olgular üretilir, ileri zincirleme ile ön tanı ve karar çıkarılır. Sonuç `KESIN` ya da
   `TETKIK_GEREKLI` olur. Ana girişte muayene edilen hastanın son rengi YEŞİL değilse (SARI ya da KIRMIZI) hasta
   **acil servise sevk edilir** ve yolculuk oradan devam eder. YEŞİL hasta acile hiç uğramaz; doğrudan polikliniğe
   gider (gerçek bir hastanedeki danışma/triyaj masası gibi).
4. **Tetkik döngüsü.** Durum `TETKIK_GEREKLI` ise istenen ilk tetkiğin ünitesine (LABORATUVAR, RADYOLOJI ya da ACIL)
   gidilir. **O ünitedeki tüm eksik tetkikler aynı turda yapılır**; bekleme süresi en uzun tetkik kadardır (aynı anda
   yapıldıkları varsayılır). Gizli tetkik sonuçları hastaya yazılır ve çıkarım yeniden çalıştırılır. Tur sayısı
   `MAX_TETKIK_TURU = 2` ile sınırlıdır. Bu adım ajanın **algılama eylemidir**: kısmi gözlemlenebilir ortamda eksik
   bilgiyi bilinçli olarak toplar.
   - **Hayati tehdit** varsa (son renk KIRMIZI ve kural tabanı `kirmizi_bayrak` üretmişse) M4 doğrudan `KESIN` döner;
     tetkik beklenmez. Bu karar M4'e aittir; pipeline yalnızca `durum` alanına bakar.
   - Arayüzdeki formdan girilen hastanın gizli tetkik sonucu yoktur. Bu hasta tetkiğe gönderilmez, çünkü gidilse de
     yeni bilgi gelmeyecektir.
5. **Kaynak kararı (M3).** Tanı bir kaynak gerektiriyorsa (YBÜ yatağı ya da ameliyathane + cerrahi ekip) hasta,
   hastanenin mevcut yüküne yeni bir acil vaka olarak eklenir ve oyun oynanır. Oyuna giren aciliyet, kural tabanı rengi
   yükselttiyse o rengin eşiğine çekilir (ör. KIRMIZI → en az 70); hiçbir zaman düşürülmez. Oyun, iki taraf da en iyi
   hamlesini oynayarak sonuna kadar oynatılır ve tüm atamalar kaydedilir. **Hasta kaynak alamasa da hedef üniteye
   götürülür**; karar raporlanır, hasta bekletilmez.
6. **Hedef üniteye rota.** Hedef, kural tabanının karar katmanından gelir (ör. ANJIYO, YBU, AMELIYATHANE). Tanı
   bulunamazsa son renk YEŞİL ise POLİKLİNİK'e, SARI/KIRMIZI ise gözlem için ACIL'e yönlendirilir.
7. **Sonuç.** Toplam süre = tüm bacakların yol maliyeti + tetkik bekleme süreleri. Gerçek tanı biliniyorsa son turun
   birinci ön tanısıyla karşılaştırılır (`tani_dogru_mu`).

Pipeline'daki tüm rotalar **A\* + SLD** ile bulunur, çünkü SLD kabul edilebilir bir sezgiseldir ve A\* bu durumda en
ucuz yolu garanti eder (Bölüm 5.5). Altı algoritmanın karşılaştırması arayüzün Arama Laboratuvarı sayfasında yapılır.

### 3.4 Senaryo üreteci

`senaryo_uret(tohum, tani)` 21 ön tanıdan birini seçer (ya da verileni kullanır). O tanının profiline uygun yaş, vital
bulgu, belirti ve öykü üretir ve küçük rastgele sapmalar ekler. Tetkik sonuçları **gizli** tutulur; ajan bunları ancak
ilgili üniteye gidip tetkiği yaptırınca görebilir. Gerçek tanı da ajandan saklanır ve yalnızca sonda karşılaştırma için
kullanılır. `hastane_durumu_uret(tohum)` hastanenin o anki yükünü üretir: 1–2 bekleyen acil vaka, 2–3 planlı
operasyon, 1–2 boş YBÜ yatağı, 1 ameliyathane ve 1 cerrahi ekip. Kaynak arzı bilinçli olarak talepten azdır; böylece
oyun anlamlı olur. Aynı tohum aynı senaryoyu üretir; bu da demo provasını tekrarlanabilir kılar.

---

## 4. Modül 1 — Ajan Mimarisi ve PEAS

### 4.1 Ajan türü

Sistemin merkezindeki **Acil Müdahale Koordinatörü** (`hasta_yolculugu`) bir **hedef tabanlı ajandır**:

- Ulaşmak istediği açık bir hedef durumu vardır: *hasta doğru tanıyla doğru ünitede*.
- Hedefe giden eylem dizisini seçmek için **arama** kullanır (rota bulma).
- Dünya hakkında bir **iç durum** tutar: hastanın konumu, açılmış tetkikler, önceki çıkarım turları. Kısmi
  gözlemlenebilir ortamda eksik bilgiyi tetkik isteyerek tamamlar.

Kaynak paylaşımında ise bir **fayda fonksiyonu** (MAX puanı − MIN puanı) en üst düzeye çıkarılır. Bu yönüyle sistem,
fayda tabanlı bir alt karar bileşeni içerir.

### 4.2 PEAS analizi

**Acil Müdahale Koordinatörü** (ana ajan)

| Bileşen | Açıklama |
|---|---|
| P — Başarım ölçütü | Doğru tanı ve doğru üniteye sevk, toplam müdahale süresinin (yol + bekleme) en aza indirilmesi, kıt kaynakların aciliyete göre paylaştırılması |
| E — Ortam | Hastane binası (2 blok, 4 kat), hastalar, acil servis, tetkik üniteleri, ameliyathane, yoğun bakım, bekleyen acil vakalar ve planlı operasyonlar |
| A — Eylemciler | Hastayı bir üniteye yönlendirme, tetkik isteme, kaynak (YBÜ yatağı, ameliyathane, cerrahi ekip) atama |
| S — Algılayıcılar | Vital bulgular, belirtiler, öykü, tetkik sonuçları, triyaj sonucu, kaynak doluluk durumu, kapalı koridor/asansör bilgisi |

**Otonom Sedye ve İlaç Robotu** (navigasyon alt ajanı)

| Bileşen | Açıklama |
|---|---|
| P — Başarım ölçütü | Hedefe ulaşma, toplam yol maliyetinin (saniye) en aza indirilmesi |
| E — Ortam | Katlar, bloklar, koridorlar, asansörler, merdivenler, bloklar arası köprü |
| A — Eylemciler | Komşu düğüme hareket, kat değiştirme (asansör/merdiven), durma |
| S — Algılayıcılar | Bulunduğu düğüm, hedef ünite, kenarların açık/kapalı (arıza) durumu |

**Triyaj ve Teşhis Ajanı** (M5 + M4)

| Bileşen | Açıklama |
|---|---|
| P — Başarım ölçütü | Doğru aciliyet derecesi, doğru ön tanı, gereksiz tetkik istememe, hayati tehditte bekletmeme |
| E — Ortam | Hasta ve acil servis |
| A — Eylemciler | Triyaj rengi verme, ön tanı koyma, tetkik önerme, hedef ünite ve kaynak ihtiyacı belirleme |
| S — Algılayıcılar | Ateş, nabız, tansiyon, solunum sayısı, SpO₂, Glasgow koma skalası, ağrı, belirtiler, öykü, tetkik sonuçları |

### 4.3 Ortam karakterizasyonu

| Özellik | Sınıflandırma | Gerekçe |
|---|---|---|
| Gözlemlenebilirlik | **Kısmi** | Hastanın tetkik sonuçları başlangıçta bilinmez; ajan bunları ancak tetkik isteyerek görür. Gerçek tanı hiçbir zaman doğrudan gözlenmez. |
| Belirlilik | **Stokastik** | Aynı tanıdaki hastalar farklı bulgularla gelir; hastanenin yükü ve gelen hastalar rastgeledir. |
| Epizodik / ardışık | **Ardışık** | Her karar sonrakini etkiler: istenen tetkik bir sonraki çıkarımı, verilen kaynak sonraki hastanın şansını, seçilen rota konumu değiştirir. |
| Statik / dinamik | **Dinamik** | Asansör arızalanabilir (kenar kapanır), kaynaklar dolar/boşalır, tetkik beklerken zaman akar. |
| Ayrık / sürekli | **Karma** | Hastane grafı ve kararlar ayrıktır; vital bulgular ve aciliyet sürekli değerlerdir (bulanık mantığın kullanılma nedeni). |
| Tek / çoklu ajan | **Çoklu ajan (rekabetçi)** | Kaynak paylaşımında Acil Triyaj Masası ile Planlı Operasyon Yönetimi aynı kaynaklar için yarışır (sıfır toplamlı oyun). |

**Not:** Navigasyon alt problemi (robotun bir rotayı izlemesi) arama sırasında **tam gözlemlenebilir, deterministik,
statik ve tek ajanlı** kabul edilir. Graf ve kapalı kenarlar arama başlamadan bilinir. Bu varsayım, klasik arama
algoritmalarının kullanılmasını mümkün kılar. Bir kenar kapandığında rota yeniden hesaplanır.

---

## 5. Modül 2 — Durum Uzayı ve Navigasyon Arama Motoru

### 5.1 Graf modeli G = (V, E)

Hastane yerleşkesi `data/hastane.json` dosyasında yönsüz ağırlıklı bir graf olarak tanımlanmıştır:

- **|V| = 35 düğüm:** 8 ünite, 3 giriş, 13 koridor noktası, 7 asansör durağı, 3 merdiven sahanlığı, 1 köprü.
  Her düğümün blok (A/B), kat (0–3) ve (x, y) koordinatı vardır.
- **|E| = 46 kenar:** Kenar maliyeti **geçiş süresidir (saniye)**. Her kenarın bir `aktif` bayrağı vardır;
  `kenar_kapat(a, b)` arızayı modeller, `komsular(dugum)` yalnızca aktif kenarları döndürür.

| Kenar türü | Adet | Maliyet (sn) |
|---|---|---|
| Koridor | 37 | 8 – 35 |
| Asansör (A bloğu, kat başına) | 3 | 25 |
| Asansör (B bloğu, kat başına) | 2 | 45 |
| Merdiven (kat başına) | 2 | 60 |
| Bloklar arası köprü (2. kat) | 2 | 20 |

| Ünite / giriş | Blok | Kat |
|---|---|---|
| ACIL, AMBULANS_RAMPASI | A | 0 |
| POLIKLINIK, ECZANE, ANA_GIRIS | B | 0 |
| RADYOLOJI | A | 1 |
| LABORATUVAR | B | 1 |
| ANJIYO | A | 2 |
| AMELIYATHANE, YBU | B | 2 |
| HELIPAD | A | 3 |

Graf, arama algoritmalarının farkını gösterecek biçimde tasarlanmıştır. Döngülü koridorlar, aynı katlar arasında hızlı
(A asansörü), yavaş (B asansörü) ve en yavaş (merdiven) seçenekler ile 2. kattaki köprü, **en az kenarlı yol** ile
**en ucuz yolun** farklı olduğu durumlar yaratır. Girişler gerçek bir hastanedeki gibi ayrılmıştır: ambulans rampası
acil servisin kapısındadır; ayakta gelen hastalar B bloğundaki ana girişten girer. Ana girişte muayene edilen hafif hasta polikliniğe 10 sn'de
ulaşır; acile sevk edilen hasta ise 90 sn yürür.

### 5.2 Problem formülasyonu

| Bileşen | Tanım |
|---|---|
| Başlangıç durumu | Hastanın/robotun bulunduğu düğüm |
| Durum uzayı | 35 düğüm |
| Ardıl fonksiyonu S(x) | `komsular(x)`: aktif kenarla bağlı komşular ve kenar maliyetleri |
| Amaç testi | Bulunulan düğüm = hedef ünite |
| Yol maliyeti g(n) | Geçilen kenarların maliyet toplamı (saniye) |

### 5.3 Ortak veri yapıları

Tüm algoritmalar aynı yapıları kullanır (`src/core/modeller.py`):

- `ListeElemani(dugum, g, h, f, ata)`: OPEN listesindeki bir kayıt.
- `AramaAdimi(genisletilen, open_list, closed_list)`: Her genişletmeden sonra OPEN ve CLOSED listelerinin anlık
  görüntüsü. Arayüz, ders tablosundaki gibi adım adım OPEN/CLOSED tablosunu bundan çizer.
- `AramaSonucu(algoritma, bulundu, yol, maliyet, genisletilen_dugum_sayisi, sure_ms, adimlar)`.

**Genişletilen düğüm sayısı**, CLOSED listesine alınan düğüm sayısıdır (hedef dahil). **Süre**,
`time.perf_counter()` ile ölçülen işlem süresidir (milisaniye). Yol, her düğümün atası (`atalar` sözlüğü) üzerinden
hedeften geriye izlenerek kurulur.

### 5.4 Algoritmalar

| Algoritma | OPEN veri yapısı | Seçim ölçütü | Optimal mi? (bu problemde) |
|---|---|---|---|
| BFS | Kuyruk (FIFO, `deque`) | En sığ düğüm | Kenar sayısında evet, maliyette hayır |
| DFS | Yığın (LIFO, `list`) | En derin düğüm | Hayır |
| IDS | Yığın + derinlik sınırı 0, 1, 2, … | Sınır içinde en derin | Kenar sayısında evet, maliyette hayır |
| UCS | Öncelik kuyruğu (`heapq`) | En küçük g(n) | **Evet** |
| Greedy Best-First | Öncelik kuyruğu | En küçük h(n) | Hayır |
| A* | Öncelik kuyruğu | En küçük f(n) = g(n) + h(n) | **Evet** (h kabul edilebilir olduğu için) |

Uygulama ayrıntıları:

- **BFS / DFS:** Bir düğüm OPEN'a eklendiği anda `gorulen` kümesine alınır; böylece aynı düğüm iki kez eklenmez. DFS'te
  komşular yığına ters sırayla konur; böylece ilk komşu ilk genişletilir.
- **IDS:** Derinlik sınırlı DFS'yi sınır 0'dan başlayarak artırır (en fazla 50). Her düğüm için bulunduğu en sığ
  derinlik tutulur. Bir turda sınır nedeniyle kesilen dal yoksa ve hedef bulunamadıysa arama durur. Genişletilen düğüm
  sayısı **tüm turların toplamıdır**; IDS'in tekrar maliyeti bu sayıda görülür.
- **UCS:** Hedef testi düğüm **genişletilirken** yapılır, üretilirken değil. Böylece daha ucuz bir yol hâlâ kuyruktayken
  pahalı yolla bitirilmez. Bir düğüme daha ucuz bir yol bulunursa g değeri ve atası güncellenir; kuyruktaki eski kayıt
  çıkarıldığında `g > en_iyi_g[dugum]` kontrolüyle atlanır.
- **Greedy ve A\*:** Aynı fonksiyon (`en_iyi_once_ara`) ile yazılmıştır; yalnızca f hesabı farklıdır
  (`GREEDY`: f = h, `ASTAR`: f = g + h). Eşitlikte önce eklenen düğüm seçilir.

### 5.5 Sezgisel fonksiyonlar h(n)

Kenar maliyetleri saniye olduğu için sezgisel de **saniye** cinsinden tahmin üretmelidir. Mesafe, robotun grafta
ulaşabildiği en yüksek hıza bölünerek süreye çevrilir; kat farkı ise en hızlı kat geçişiyle çarpılır:

$$h_{SLD}(n) = \frac{\sqrt{(x_n - x_h)^2 + (y_n - y_h)^2}}{v_{max}} + |kat_n - kat_h| \cdot t_{kat}$$

$$h_{Manhattan}(n) = \frac{|x_n - x_h| + |y_n - y_h|}{v_{max}} + |kat_n - kat_h| \cdot t_{kat}$$

- $v_{max}$ = aynı kattaki kenarlar arasında *(kuş uçuşu uzunluk / maliyet)* oranının en büyüğü = **0,667 birim/sn**.
- $t_{kat}$ = bir kat geçmenin en kısa süresi (kenar maliyeti / kat farkı) = **25 sn** (A asansörü).

**Kabul edilebilirlik:** SLD hiçbir zaman gerçek maliyeti aşmaz. Kuş uçuşu mesafe, iki nokta arasındaki herhangi bir
yolun yatay uzunluğundan kısadır; bu mesafe de en yüksek hızla katedilir. Kat geçişleri de en hızlı asansörle yapılmış
sayılır. Yani tahmin, en iyimser senaryodaki süredir. Manhattan mesafesi SLD'den büyük ya da ona eşit olduğu için
genel olarak bu garantiyi vermez. Testlerde, çapraz bir kenar içeren küçük bir grafta Manhattan'ın gerçek maliyeti
aştığı, SLD'nin aşmadığı gösterilmiştir (`test_capraz_kenarda_manhattan_asar_sld_asmaz`). Bu hastanenin koridorları büyük ölçüde eksenlere paralel olduğu için Manhattan da
burada aşım yapmamaktadır. Her iki sezgisel `kabul_edilebilir_mi` fonksiyonuyla **35 hedefin tamamı ve tüm başlangıç
düğümleri için** UCS'nin bulduğu gerçek maliyetlerle karşılaştırılmış ve hiçbir düğümde aşım görülmemiştir. Pipeline,
kuramsal garantisi olan SLD'yi kullanır.

### 5.6 Karşılaştırmalı sonuçlar

Ölçümler `data/kiyaslama.json`'daki beş sabit rota üzerinde yapılmıştır. Süreler, her algoritma 50 kez
çalıştırıldıktan sonra alınan **medyan** değerlerdir. Süreler makineye göre değişir; ancak algoritmalar arasındaki
oran tutarlıdır.

**Toplam yol maliyeti (saniye)** — **kalın** değerler en ucuz yolu gösterir:

| Algoritma | Ambulans → Ameliyathane | Aynı rota, A asansörü arızalı | Ana giriş → Laboratuvar | Helipad → YBÜ | Acil → Radyoloji |
|---|---|---|---|---|---|
| BFS | **143** | 248 | **105** | **125** | **55** |
| DFS | 248 | 248 | 355 | 395 | 120 |
| IDS | **143** | 248 | **105** | **125** | **55** |
| UCS | **143** | **208** | **105** | **125** | **55** |
| Greedy (SLD) | **143** | 213 | **105** | **125** | **55** |
| A* (SLD) | **143** | **208** | **105** | **125** | **55** |
| Greedy (Manhattan) | **143** | **208** | **105** | **125** | **55** |
| A* (Manhattan) | **143** | **208** | **105** | **125** | **55** |

**Genişletilen düğüm sayısı:**

| Algoritma | Ambulans → Ameliyathane | A asansörü arızalı | Ana giriş → Lab. | Helipad → YBÜ | Acil → Radyoloji |
|---|---|---|---|---|---|
| BFS | 33 | 33 | 12 | 25 | 11 |
| DFS | 20 | 20 | 27 | 31 | 8 |
| IDS | 154 | 151 | 28 | 94 | 22 |
| UCS | 29 | 34 | 17 | 24 | 9 |
| Greedy (SLD) | 9 | 12 | 6 | 8 | 5 |
| A* (SLD) | 13 | 27 | 8 | 8 | 6 |
| Greedy (Manhattan) | 9 | 15 | 7 | 8 | 5 |
| A* (Manhattan) | 13 | 27 | 7 | 8 | 6 |

**İşlem süresi (ms, medyan):**

| Algoritma | Ambulans → Ameliyathane | A asansörü arızalı | Ana giriş → Lab. | Helipad → YBÜ | Acil → Radyoloji |
|---|---|---|---|---|---|
| BFS | 0,111 | 0,244 | 0,043 | 0,086 | 0,044 |
| DFS | 0,075 | 0,127 | 0,105 | 0,116 | 0,033 |
| IDS | 0,713 | 0,696 | 0,114 | 0,424 | 0,101 |
| UCS | 0,194 | 0,214 | 0,119 | 0,160 | 0,062 |
| Greedy (SLD) | 0,108 | 0,123 | 0,054 | 0,125 | 0,057 |
| A* (SLD) | 0,164 | 0,257 | 0,067 | 0,110 | 0,060 |
| Greedy (Manhattan) | 0,104 | 0,149 | 0,060 | 0,107 | 0,053 |
| A* (Manhattan) | 0,156 | 0,266 | 0,059 | 0,068 | 0,058 |

Beş rota az sayıda örnektir. Bu yüzden her algoritma ayrıca grafın **tüm sıralı düğüm çiftleri** (35 × 34 = 1190
arama) üzerinde çalıştırılmıştır. En ucuz maliyet UCS'den alınmıştır:

| Algoritma | Ort. genişletilen düğüm | En ucuz yolu bulma oranı | Ort. maliyet / en ucuz maliyet |
|---|---|---|---|
| BFS | 18,50 | %74,6 | 1,085 |
| DFS | 18,50 | %39,6 | 1,820 |
| IDS | 60,52 | %74,6 | 1,085 |
| UCS | 18,50 | **%100** | **1,000** |
| Greedy (SLD) | **6,09** | %73,8 | 1,093 |
| A* (SLD) | 9,21 | **%100** | **1,000** |
| Greedy (Manhattan) | 6,27 | %74,6 | 1,091 |
| A* (Manhattan) | 9,02 | **%100** | **1,000** |

**Yorum:**

- **UCS ve A\* her zaman en ucuz yolu bulur.** A\*, UCS ile aynı kaliteyi ortalama **%50 daha az düğüm** genişleterek
  (18,50 → 9,21) sağlar. Sezgisel, aramayı hedef yönüne odakladığı için gereksiz düğümler açılmaz.
- **BFS ve IDS en az kenarlı yolu bulur, en ucuzu değil.** "A asansörü arızalı" rotasında ikisi de merdivenden geçen
  9 kenarlı 248 sn'lik yolu seçer. UCS/A\* ise yine 9 kenarlı ama B asansörünü kullanan 208 sn'lik yolu bulur. Kenar
  maliyetleri eşit olmadığı için kenar sayısı ile süre aynı şey değildir.
- **IDS en çok düğümü genişletir** (ortalama 60,52, BFS'nin 3 katından fazla), çünkü her derinlik sınırında aramayı
  baştan tekrarlar. Karşılığında bellekte yalnızca o anki yolu tutar.
- **DFS hızlı ama kalitesizdir.** İlk bulduğu derin dalı izler; en ucuz yolu yalnızca %40 oranında bulur, ortalama
  maliyeti en iyinin 1,82 katıdır. Helipad → YBÜ rotasında 125 sn yerine 395 sn'lik yol bulmuştur.
- **Greedy en az düğümü genişletir** (ortalama ~6), ancak g(n)'yi yok saydığı için tuzaklara düşer. Arızalı asansör
  rotasında Greedy-SLD hedefe "yakın görünen" merdivene yönelir ve 213 sn'lik yol bulur (en iyisi 208 sn).
- **SLD ve Manhattan** A\*'da aynı kalitede sonuç verir. Manhattan daha büyük (daha bilgili) tahmin ürettiği için
  ortalamada biraz daha az düğüm açar (9,21 → 9,02).
- **Dinamik ortam:** Bir kenar kapatıldığında aynı algoritmalar yeniden çalıştırılarak alternatif rota hemen bulunur.
  "A asansörü arızalı" satırı bunun örneğidir.

---

## 6. Modül 3 — Kaynak Dağıtımı: Minimax ve α-β Budama

### 6.1 Oyunun modellenmesi

Kriz anında sınırlı kaynaklar iki çatışan taraf arasında **iki oyunculu, sıfır toplamlı, sıralı hamleli ve tam bilgili
bir oyun** olarak modellenmiştir:

| Öğe | Tanım |
|---|---|
| MAX | **Acil Triyaj Masası:** bekleyen acil vakalara kaynak atar, vakanın **aciliyet** puanını kazanır |
| MIN | **Planlı Operasyon Yönetimi:** bekleyen planlı operasyonlara kaynak atar, operasyonun **öncelik** puanını kazanır |
| Kaynaklar | Boş YBÜ yatağı, boş ameliyathane, müsait cerrahi ekip |
| Durum (`OyunDurumu`) | Boş kaynaklar, iki tarafın bekleyen vakaları, sıranın kimde olduğu, üst üste pas sayısı, iki tarafın puanı |
| Hamle | Kaynakları yeten bir bekleyen vakaya kaynak atamak ya da `PAS` geçmek |
| Bitiş testi | Üst üste iki pas **ya da** iki taraf da artık atama yapamıyor |
| Fayda | `fayda = MAX puanı − MIN puanı` |

Bir tarafın kazandığı kaynak diğerinin kaybıdır; fayda tek bir sayı olup MAX onu büyütmeye, MIN küçültmeye çalışır.
Bu yüzden oyun sıfır toplamlıdır. Bir vaka ya yalnızca YBÜ yatağı ya da ameliyathane + cerrahi ekip birlikte ister.
`uygula(durum, hamle)` eski durumu değiştirmeden yeni bir durum döndürür; arama ağacındaki kardeş dallar birbirini
bozmaz.

### 6.2 Minimax

`minimax(durum, derinlik, max_mi, degerlendir, sayac)` özyinelemeli olarak çalışır:

- Oyun bittiyse gerçek `fayda` döner.
- Derinlik sınırına gelindiyse statik değerlendirme `e(p)` döner.
- MAX düğümünde çocukların en büyüğü, MIN düğümünde en küçüğü alınır.

Ziyaret edilen her düğüm `sayac["dugum"]` ile sayılır. Bu sayı α-β ile karşılaştırmada kullanılır.

### 6.3 Statik değerlendirme fonksiyonu e(p)

Derinlik sınırında oyun henüz bitmemişse, durumun "ne kadar iyi" olduğu tahmin edilmelidir:

$$e(p) = (\text{MAX puanı} - \text{MIN puanı}) + P_{MAX}(p) - P_{MIN}(p)$$

$P_{MAX}$, kalan boş kaynaklarla MAX'in hâlâ atayabileceği vakaların toplam aciliyetidir. Hesap, en acil vakadan
başlanarak kaynak yettikçe yapılır. $P_{MIN}$ aynı biçimde planlı operasyonlar için hesaplanır. İlk terim şimdiye kadar
kazanılanı, ikinci kısım kalan potansiyeli ölçer. Böylece "kaynağı elinde tutan" taraf derinlik sınırında haksız yere
cezalandırılmaz. e(p) yalnızca derinlik sınırındaki bitmemiş durumlarda kullanılır; oyun bittiyse her zaman gerçek
fayda döner.

### 6.4 α-β budama ve hamle sıralama

`alfabeta(...)` minimax ile aynı değeri hesaplar, fakat sonucu değiştiremeyecek dalları açmaz:

- MAX düğümünde `alpha = max(alpha, en_iyi)`, MIN düğümünde `beta = min(beta, en_iyi)` güncellenir.
- `alpha ≥ beta` olduğu anda kalan kardeş dallar **budanır**. Budanan dal sayısı `sayac["budanan"]` ile tutulur.

**Hamle sıralama (`sirali=True`):** Hamleler önce e(p)'ye göre sıralanır (MAX için azalan, MIN için artan). İyi
hamleler önce denendiğinde α ve β hızla daralır ve daha erken budama olur.

`budama_analizi(kaynak_durumu, derinlik_siniri, sirali)` **aynı başlangıç durumu ve aynı derinlik** üzerinde önce
Minimax'ı, sonra α-β'yı çalıştırır. Şunları raporlar:

- budanan düğüm sayısı = Minimax düğüm sayısı − α-β düğüm sayısı
- tasarruf yüzdesi = budanan düğüm / Minimax düğüm × 100
- iki algoritmanın aynı değeri bulup bulmadığı

### 6.5 Budama sonuçları

**a) Sabit kıyaslama durumu** (`data/kiyaslama.json`): 3 YBÜ yatağı, 2 ameliyathane, 2 cerrahi ekip; 4 acil vaka
(aciliyet 57, 64, 71, 78) ve 4 planlı operasyon (öncelik 45, 50, 55, 60):

| Derinlik | Minimax düğüm | α-β düğüm (sırasız) | Tasarruf (sırasız) | α-β düğüm (sıralı) | Tasarruf (sıralı) | Değer |
|---|---|---|---|---|---|---|
| 2 | 31 | 19 | %38,7 | 19 | %38,7 | 48 |
| 3 | 127 | 72 | %43,3 | 68 | %46,5 | 53 |
| 4 | 467 | 181 | %61,2 | 124 | %73,5 | 48 |
| 5 | 1 371 | 365 | %73,4 | 254 | %81,5 | 98 |
| 6 | 3 203 | 555 | %82,7 | 406 | %87,3 | 98 |
| 7 | 5 443 | 639 | %88,3 | 480 | %91,2 | 98 |
| 8 | 7 099 | 666 | %90,6 | 512 | %92,8 | 98 |

Budanan dal sayısı (sırasız / sıralı) derinlik 6'da 259 / 238, derinlik 8'de 293 / 276'dır. Süre olarak derinlik 6'da
Minimax ~7,7 ms, sırasız α-β ~1,3 ms sürmüştür.

**b) Gerçek hasta senaryoları:** 21 tanı × 5 tohumluk uçtan uca çalıştırmada kaynak gerektiren **60 oyunun** tamamında
(derinlik 6) ölçülmüştür:

| | Ortalama tasarruf | En az | En çok |
|---|---|---|---|
| Sırasız α-β | %52,5 | %20,0 | %65,8 |
| Sıralı α-β | **%59,3** | %50,0 | %72,8 |

**Yorum:**

- **Doğruluk korunur:** Her derinlikte ve 60 oyunun hepsinde α-β, Minimax ile **aynı değeri** bulmuştur. Budama
  sonucu değiştirmez, yalnızca gereksiz aramayı atar. (Derinlik 4'te sıralı α-β, aynı değere (48) sahip farklı ama
  eşdeğer bir ilk hamle seçmiştir; değer aynıdır.)
- **Ağaç büyüdükçe tasarruf artar:** Derinlik 2'de %38,7 olan tasarruf derinlik 8'de %90,6'ya çıkar. Minimax
  düğümleri 31'den 7 099'a (~229 kat) çıkarken α-β düğümleri yalnızca 19'dan 666'ya (~35 kat) çıkar.
- **Hamle sıralama budamayı güçlendirir:** Aynı ağaçta sıralı α-β, sırasıza göre her derinlikte daha az (ya da eşit)
  düğüm açar. Gerçek senaryolarda en kötü durumda bile tasarruf %20'den %50'ye yükselmiştir. Bu yüzden pipeline
  `sirali=True` kullanır.
- Hastane senaryolarındaki ağaçlar küçüktür (1–3 vaka, 1–2 kaynak). Bu yüzden tasarruf kıyaslama durumundan
  düşüktür; yine de her oyunda en az %20'dir.

### 6.6 Pipeline'da kullanım

Pipeline derinlik sınırı `DERINLIK_SINIRI = 6` ile, iki taraf için de `en_iyi_hamle_alfabeta(..., sirali=True)`
çağırarak oyunu sonuna kadar oynatır (`oyunu_oyna`). Sonuç `KaynakKarari` olarak döner: ilk en iyi hamle, minimax
değeri, oyun sonundaki tüm atamalar ve budama istatistiği. Uçtan uca çalıştırmada kaynak gerektiren 60 hastanın
31'i kaynak almış, 29'u daha acil bir vakaya ya da MIN'in hamlesine kaybetmiştir. Bölüm 9'daki örnek, sistemin bu
kararı nasıl verdiğini gösterir.

---

## 7. Modül 4 — Kural Tabanlı Karar Destek ve Çıkarım Motoru

### 7.1 Uzman sistem bileşenleri

| Bileşen | Projedeki karşılığı |
|---|---|
| Bilgi tabanı | `data/kurallar.json`: 71 eşik tanımı ve 80 IF-THEN kuralı |
| Veri tabanı (olgular) | Hastadan üretilen olgular: `ates_yuksek`, `gogus_agrisi_baski`, `troponin_yuksek`, … |
| Çalışma alanı | İleri zincirleme sırasında olgu ve türetilen sonuçların tutulduğu küme (`calisma_alani`) |
| Çıkarım motoru | `src/logic/cikarim.py`: ileri zincirleme, geri zincirleme, çakışma çözümü |
| Açıklama modülü | `src/logic/aciklama.py`: `neden(olgu)` ve `nasil(olgu)` |

Kurallar kod içine gömülmemiş, JSON dosyasında tutulmuştur. Bilgi tabanı kod değişmeden güncellenebilir.

### 7.2 Katmanlı kural tabanı

Sayısal ölçümden karara dört katmanda gidilir:

| Katman | Görev | Örnek | Adet |
|---|---|---|---|
| 0 — Olgu üretimi | Sayı/değer → olgu (eşik karşılaştırması) | `nabiz > 90 → nabiz_yuksek`, `troponin > 0,04 → troponin_yuksek` | 71 eşik |
| 1 — Klinik bulgu | Olgulardan ara sonuç | `ates_yuksek ∧ nabiz_yuksek ∧ solunum_yuksek → sirs_pozitif` | 10 kural |
| 2 — Ön tanı | Bulgulardan tanı | `sirs_pozitif ∧ tansiyon_dusuk → sepsis_suphesi` | 49 kural |
| 3 — Karar | Tanıdan hedef ünite, kaynak, renk | `sepsis_suphesi → hedef=YBU, kaynak=YBU_YATAGI, renk=KIRMIZI` | 21 kural |

Katman 0'daki eşikler vital (10), belirti (34), öykü (6), tetkik (20) ve yaş (1) gruplarındandır. Henüz yapılmamış
tetkiğin değeri `None` olduğu için ondan olgu üretilmez. Bu, "bilinmiyor" ile "normal"in ayrı tutulmasını sağlar.
Koşullarda olumsuzlama desteklenir: `!kirmizi_bayrak`, "kırmızı bayrak olgusu çalışma alanında yok" demektir.
`kirmizi_bayrak` olgusunu katman 1'deki hayati tehdit kuralları üretir: düşük tansiyon, düşük SpO₂, bilinç bozukluğu,
nabız > 150, aktif kanama.

Bilgi tabanı 21 ön tanıyı kapsar (`docs/TANI_TABLOSU.md`):

| Renk | Ön tanılar |
|---|---|
| KIRMIZI (12) | hemorajik şok, anafilaksi, inme, akut MI, subaraknoid kanama, menenjit, pulmoner emboli, sepsis, aritmi, GİS kanama, diyabetik ketoasidoz, hipoglisemi |
| SARI (7) | astım/KOAH atağı, apandisit, safra kesesi iltihabı, pnömoni, piyelonefrit, böbrek taşı, gastroenterit/dehidratasyon |
| YEŞİL (2) | üst solunum yolu enfeksiyonu, basit enfeksiyon |

### 7.3 İleri zincirleme (veri güdümlü, Modus Ponens)

```
çalışma_alanı ← olgular
döngü:
    çatışma_kümesi ← koşulları çalışma alanında sağlanan, daha önce ateşlenmemiş
                     ve sonuçları henüz çalışma alanında olmayan kurallar
    çatışma kümesi boşsa dur
    kural ← çakışma_çöz(çatışma_kümesi)
    kuralın sonuçlarını çalışma alanına ekle; kuralı "ateşlendi" işaretle
    adımı kaydet (kural, kullanılan olgular, üretilenler, çatışma kümesi, seçim gerekçesi)
```

Her döngüde tek bir kural ateşlenir (Modus Ponens: *P → Q* ve *P* ise *Q*). Bir kural yalnızca bir kez ateşlenir
(refraksiyon). Bu, sonsuz döngüyü önler.

### 7.4 Çakışma çözümü

Aynı anda birden fazla kural tetiklenebiliyorsa sırasıyla şu stratejiler uygulanır:

1. **Öncelik:** `oncelik` değeri yüksek olan kural seçilir. Katman 1 kuralları 100 önceliklidir; böylece önce ara
   bulgular türetilir. Ön tanı kurallarının önceliği tanının ağırlığıdır (hemorajik şok 97 … basit enfeksiyon 20).
   Tetkikle doğrulanan kural, aynı tanının klinik kuralından biraz daha yüksek önceliklidir (ör. troponinli akut MI
   kuralı 93, klinik olan 90).
2. **Özgüllük:** Öncelikler eşitse daha çok koşulu olan (daha özgül) kural seçilir.
3. **Sıra:** Hâlâ eşitse bilgi tabanında önce yazılan kural seçilir.

Seçimin gerekçesi açıklamaya yazılır. Sepsis hastasından gerçek bir örnek:

- 10\. adımda çatışma kümesi `{K1-02, K1-03, K1-06, K1-07, K1-08, K2-49}` olmuştur. Katman 1 kurallarının hepsi 100
  önceliklidir. K1-02 üç koşullu olduğu için **özgüllük** nedeniyle seçilmiştir.
- 12\. adımda `{K1-06, K1-07, K1-08, …}` kümesinde öncelik ve koşul sayısı eşittir. K1-06 **bilgi tabanındaki sıra**
  nedeniyle seçilmiştir.

### 7.5 Geri zincirleme (hedef güdümlü): hangi tetkik istenmeli?

İleri zincirleme bir ön tanıya ulaşmış ama karar kesin değilse, sistem tanıyı **hipotez** olarak alır ve geriye doğru
ispatlamaya çalışır (`geri_zincirleme(hipotez, olgular, kurallar, eksikler)`):

- Hedef olgu çalışma alanındaysa ispatlanmıştır.
- Değilse, sonucunda bu hedef olan kurallar denenir ve her koşul özyinelemeli olarak ispatlanır.
- Bir koşul **henüz yapılmamış bir tetkiğe** bağlıysa ispat "beklemede" kalır ve o tetkik eksik listesine eklenir.
- Hipotezi tetkikle doğrulayabilen kurallar arasından **en az tetkik isteyen** seçilir.

Sonuç `IstenenTetkik(tetkik, unite, neden)` listesidir ve tanı durumu `TETKIK_GEREKLI` olur. Pipeline hastayı ilgili
üniteye götürür, sonucu açar ve ileri zincirlemeyi yeniden çalıştırır.

**Hayati tehdit istisnası:** Son renk KIRMIZI ve çalışma alanında `kirmizi_bayrak` varsa geri zincirleme yapılmaz ve
durum doğrudan `KESIN` olur. Örneğin şoktaki bir hasta laboratuvar sonucu beklemeden ameliyathaneye gönderilir.

### 7.6 Açıklama mekanizması

Her ateşlenen kural bir `CikarimAdimi` olarak kaydedilir: adım no, kural, kullanılan olgular, üretilenler, çatışma
kümesi ve açıklama metni. Katman 0'daki eşik karşılaştırmaları da `K0` adımı olarak eklenir. Böylece zincir ham
sayıya kadar iner.

- **`neden(olgu)`** — *"Bu karar neden verildi?"*: Olgudan geriye doğru, onu üreten kuralı ve o kuralın koşullarını
  üreten kuralları izler.
- **`nasil(olgu)`** — *"Sonuca nasıl varıldı?"*: Tüm adımları sırayla, çatışma kümesi ve seçilen kuralla birlikte
  listeler.

Akut MI hastası için `neden("hedef=ANJIYO")` çıktısı (Bölüm 9'daki hasta):

```
K3-04: akut_mi_suphesi -> hedef=ANJIYO, kaynak=YBU_YATAGI, renk=KIRMIZI. Tek uygun kural.
K2-09: kalp_krizi_riski, gogus_agrisi_baski, troponin_yuksek -> akut_mi_suphesi. Yüksek öncelik nedeniyle seçildi.
K1-01: yas_50_ustu, tansiyon_yuksek -> kalp_krizi_riski. Yüksek öncelik nedeniyle seçildi.
K0: troponin 1.2 > 0.04 -> troponin_yuksek
K0: gogus_agrisi baski == baski -> gogus_agrisi_baski
K0: tansiyon_sistolik 166 >= 140 -> tansiyon_yuksek
K0: yas 58 > 50 -> yas_50_ustu
```

Okunuşu: *Hasta anjiyoya gönderildi, çünkü akut MI şüphesi var. Akut MI şüphesi var, çünkü kalp krizi riski, baskı
tarzı göğüs ağrısı ve yüksek troponin birlikte görüldü. Kalp krizi riski var, çünkü hasta 58 yaşında (> 50) ve
sistolik tansiyonu 166 (≥ 140).*

---

## 8. Modül 5 — Bulanık Triyaj

### 8.1 Giriş ve çıkış değişkenleri

Beş giriş değişkeni ve her biri için üç dilsel terim tanımlanmıştır. Üçgen kümeler [a, b, c], yamuk kümeler
[a, b, c, d] ile gösterilir:

| Değişken (birim) | Terim 1 | Terim 2 | Terim 3 |
|---|---|---|---|
| Ateş (°C) | normal [34, 34, 37,0, 37,8] | hafif [37,2, 38,0, 38,8] | yüksek [38,3, 39,5, 42, 42] |
| Nabız (atım/dk) | düşük [30, 30, 45, 60] | normal [50, 65, 90, 105] | yüksek [90, 130, 200, 200] |
| SpO₂ (%) | kritik [70, 70, 85, 90] | düşük [88, 92, 95] | normal [93, 96, 100, 100] |
| Sistolik tansiyon (mmHg) | düşük [60, 60, 85, 100] | normal [90, 110, 130, 145] | yüksek [135, 170, 240, 240] |
| Ağrı (0–10) | hafif [0, 0, 2, 4] | orta [3, 5, 7] | şiddetli [6, 8, 10, 10] |

Çıkış değişkeni **aciliyet** (0–100): düşük [0, 0, 20, 40], orta [30, 50, 70], yüksek [60, 80, 100, 100].

Komşu terimler örtüşür (ör. 37,2–37,8 °C arası hem "normal" hem "hafif" ateştir). Bulanık mantığın kesin eşiklere
üstünlüğü de buradan gelir: 37,9 °C ile 38,1 °C arasında ani bir sıçrama olmaz.

### 8.2 Bulanıklaştırma: üyelik fonksiyonları

$$\mu_{üçgen}(x; a,b,c) = \begin{cases} 0 & x \le a \text{ ya da } x \ge c \\ \dfrac{x-a}{b-a} & a < x \le b \\ \dfrac{c-x}{c-b} & b < x < c \end{cases}$$

$$\mu_{yamuk}(x; a,b,c,d) = \begin{cases} 1 & b \le x \le c \\ 0 & x < a \text{ ya da } x > d \\ \dfrac{x-a}{b-a} & a \le x < b \\ \dfrac{d-x}{d-c} & c < x \le d \end{cases}$$

Yamukta a = b ya da c = d olabilir (evrenin ucundaki kümeler). Düz kısım önce kontrol edildiği için sıfıra bölme
oluşmaz.

### 8.3 Bulanık kural tabanı

23 Mamdani kuralı üç grupta tasarlanmıştır:

| Grup | Kurallar | Mantık | Örnek |
|---|---|---|---|
| Yüksek aciliyet | R1–R11 | Tehlikeli **kombinasyonlar** | R2: tansiyon düşük **VE** nabız yüksek → yüksek (şok tablosu) |
| Orta aciliyet | R12–R21 | **Tek** anormal bulgu, eşlik eden bulgu stabil | R17: ateş yüksek **VE** nabız normal → orta |
| Düşük aciliyet | R22–R23 | Bulgular normal ya da yalnız hafif ateş | R23: beş bulgu da normal/hafif → düşük |

Orta kurallara "nabız normal" gibi bir eş bulgu koşulu bilinçli olarak eklenmiştir. Böylece ağır bir hastada bu kurallar
yüksek kurallarıyla aynı anda tam güçle ateşlenip centroid'i aşağı çekmez.

### 8.4 Mamdani min-max çıkarımı

- **Ateşleme gücü (VE = min):** $\alpha_r = \min_i \mu_{terim_i}(x_i)$
- **Kesme (implication, min):** Her kuralın çıkış kümesi kendi gücü hizasından kesilir: $\min(\alpha_r, \mu_{çıkış_r}(y))$
- **Birleştirme (aggregation, max):** $\mu(y) = \max_r \min(\alpha_r, \mu_{çıkış_r}(y))$, $y = 0, 1, \dots, 100$

### 8.5 Durulaştırma: ağırlık merkezi (centroid)

$$\text{aciliyet} = \frac{\sum_{y=0}^{100} y \cdot \mu(y)}{\sum_{y=0}^{100} \mu(y)}$$

Hiçbir kural ateşlenmezse payda sıfır olur. Bu durumda "orta" aciliyet (50) döndürülür; hasta ne gözden kaçar ne de boş
yere kırmızı alarm verilir. Kural tabanı tüm giriş aralığını kapsadığı için testlerde bu duruma düşülmemiştir.

**Renk eşikleri:** aciliyet < 40 → YEŞİL, 40 ≤ aciliyet < 70 → SARI, aciliyet ≥ 70 → KIRMIZI.

### 8.6 Elle hesap örneği (sepsis şüpheli hasta)

Vital bulgular: ateş 39,17 °C, nabız 135, SpO₂ %92, sistolik tansiyon 84 mmHg, ağrı 0.

**1. Bulanıklaştırma** (sıfır olmayan üyelikler):

| Değişken | Hesap | Sonuç |
|---|---|---|
| Ateş = 39,17 | yüksek: (39,17 − 38,3) / (39,5 − 38,3) = 0,87 / 1,2 | μ_yüksek = **0,725** |
| Nabız = 135 | yüksek: 130 ≤ 135 ≤ 200 (düz kısım) | μ_yüksek = **1** |
| SpO₂ = 92 | düşük: tepe noktası b = 92 | μ_düşük = **1** |
| Tansiyon = 84 | düşük: 60 ≤ 84 ≤ 85 (düz kısım) | μ_düşük = **1** |
| Ağrı = 0 | hafif: 0 ≤ 0 ≤ 2 (düz kısım) | μ_hafif = **1** |

**2. Kural güçleri (min):**

| Kural | Koşullar | Güç | Çıkış |
|---|---|---|---|
| R2 | tansiyon düşük (1) ∧ nabız yüksek (1) | 1 | yüksek |
| R4 | SpO₂ düşük (1) ∧ nabız yüksek (1) | 1 | yüksek |
| R5 | ateş yüksek (0,725) ∧ nabız yüksek (1) | 0,725 | yüksek |
| R6 | ateş yüksek (0,725) ∧ tansiyon düşük (1) | 0,725 | yüksek |
| R7 | ateş yüksek (0,725) ∧ SpO₂ düşük (1) | 0,725 | yüksek |

Diğer kuralların gücü sıfırdır; örneğin orta kuralların hepsi "nabız normal" ister ve μ_normal(135) = 0'dır.

**3. Birleştirme (max):** Ateşlenen kuralların hepsi "yüksek" çıkışlıdır ve en büyük güç 1'dir. Birleşik küme, kesilmemiş
"yüksek" kümesidir: y ≤ 60 için 0, 60 < y < 80 için (y − 60)/20, y ≥ 80 için 1.

**4. Centroid:**

- Payda: $\sum \mu(y) = \sum_{k=1}^{19} \frac{k}{20} + 21 \cdot 1 = 9{,}5 + 21 = 30{,}5$
- Pay: $\sum y\,\mu(y) = \sum_{k=1}^{19} (60+k)\frac{k}{20} + \sum_{y=80}^{100} y = 693{,}5 + 1890 = 2583{,}5$
- **Aciliyet = 2583,5 / 30,5 = 84,70 → KIRMIZI**

Program çıktısı aynıdır: `aciliyet = 84.7, renk = KIRMIZI`.

### 8.7 Bulanık triyaj ile kural tabanının birlikte çalışması

İkinci örnek, Bölüm 9'daki akut MI hastasıdır: nabız 115, tansiyon 166, ağrı 7, ateş ve SpO₂ normal. Ateşlenen
kurallar R8 (şiddetli ağrı ∧ taşikardi, 0,5) ve R10 (şiddetli ağrı ∧ yüksek tansiyon, 0,5) yüksek; R20 (taşikardi ∧
yüksek tansiyon, 0,625) ortadır. Centroid **66,64 → SARI** çıkar.

Vital bulgular tek başına kalp krizini "çok acil" göstermez. Ancak kural tabanı göğüs ağrısının tipini, yaşı ve öyküyü
de kullanarak akut MI şüphesine varır ve rengi **KIRMIZI**'ya yükseltir. Pipeline bu durumda oyuna giden aciliyeti
70'e (KIRMIZI eşiği) çeker. İki modül birbirini tamamlar: bulanık triyaj vital bulguların belirsizliğini, kural tabanı
klinik bilgiyi taşır. Renk yalnızca yükseltilebilir, hiçbir zaman düşürülmez.

---

## 9. Uçtan Uca Örnek: Bir Hastanın Yolculuğu

`senaryo_uret(tohum=0, tani="akut_mi_suphesi")` ile üretilen hasta:

- **Hasta:** 58 yaşında erkek, helikopterle **HELIPAD**'e geliyor. Baskı tarzı göğüs ağrısı, sol kol/çeneye yayılım,
  nefes darlığı, terleme, bulantı. Öyküde hipertansiyon ve sigara var.
- **Vital bulgular:** ateş 36,72, nabız 115, tansiyon 166/104, solunum 14, SpO₂ 99, GKS 15, ağrı 7.
- **Hastane yükü:** 1 boş YBÜ yatağı, 1 ameliyathane, 1 cerrahi ekip. Bekleyen acil vakalar: #1 (aciliyet 88,
  ameliyathane) ve #2 (42, ameliyathane). Planlı operasyonlar: P1 (55, ameliyathane), P2 (60, ameliyathane),
  P3 (67, YBÜ).

| Adım | Modül | Ne oldu? |
|---|---|---|
| 1 | M2 | HELIPAD → ACIL, A*-SLD, A asansörü ile 3 kat iniş: **105 sn**, 8 düğüm genişletildi |
| 2 | M5 | Aciliyet **66,64 → SARI** (Bölüm 8.7) |
| 3 | M4 (tur 1) | İleri zincirleme: `kalp_krizi_riski` → `akut_mi_suphesi` → hedef ANJIYO, kaynak YBÜ yatağı, renk **KIRMIZI**. Kırmızı bayrak yok (nabız < 150, tansiyon düşük değil, SpO₂ normal). Bu yüzden geri zincirleme çalışır: troponinli doğrulama kuralı (K2-09) için **troponin** istenir → `TETKIK_GEREKLI` |
| 4 | M2 | ACIL → LABORATUVAR (B bloğu, 1. kat): **175 sn** + troponin bekleme **900 sn** |
| 5 | M4 (tur 2) | Troponin 1,2 ng/mL > 0,04 → `troponin_yuksek`. Çatışma kümesi {K2-07, K2-08, K2-09} içinden K2-09 **öncelik** (93) nedeniyle seçilir → `KESIN`, akut MI şüphesi |
| 6 | M3 | Hasta acil vaka olarak oyuna girer (aciliyet 66,64 → 70'e çekilir, YBÜ yatağı ister). Minimax değeri **21**. İlk hamle: acil vaka #1'e ameliyathane. Ardından MIN, P3'e YBÜ yatağını verir. **Hasta YBÜ yatağı alamaz.** Minimax 37 düğüm, α-β 17 düğüm (**%54 tasarruf**) |
| 7 | M2 | LABORATUVAR → ANJIYO, köprü üzerinden: **180 sn** |
| — | Sonuç | Toplam süre **105 + 175 + 900 + 180 = 1 360 sn**; sistemin tanısı = gerçek tanı ✔ |

**6. adımdaki kararın gerekçesi:** MAX hastaya YBÜ yatağını verseydi (+70), MIN ameliyathaneyi P2'ye verirdi (−60) ve
acil vaka #1 (88) ameliyathanesiz kalırdı: değer 70 − 60 = 10. Bunun yerine #1'e ameliyathaneyi vermek (+88) ve MIN'in
yatağı P3'e vermesine (−67) razı olmak 88 − 67 = **21** değerindedir. Sıfır toplamlı modelde daha iyi olan budur. Hasta
kaynak alamasa da kural tabanının hedefi olan ANJIYO'ya götürülür. Aynı tohumla üretilen **sepsis** hastası ise
(aciliyet 84,7) YBÜ yatağını kendisi alır: ilk hamle "bu hasta", değer 84,7 − 60 = 24,7.

---

## 10. Arayüz (GUI)

Arayüz Streamlit ile yazılmıştır; grafikler matplotlib ile çizilir. Arayüz **hiçbir algoritma içermez**; yalnızca
`pipeline.py`'yi ve modüllerin dışa açık fonksiyonlarını çağırır.

| Sayfa | İçerik |
|---|---|
| **Senaryo (Ana Demo)** | Rastgele senaryo (aciliyet rengi, tanı ve tohum seçilebilir; renk seçilince tanı listesi o renge süzülür) ya da formdan hasta (vital, belirti, öykü, tetkik sekmeleri). Kenar kapatma (asansör arızası). Hasta yolculuğu haritada tamamıyla çizilir: her bacak ayrı renkte ve numaralıdır, aynı ünitede kalınan adım halkayla işaretlenir; kaydırıcıyla bacak bacak da izlenebilir. Triyaj rozeti, tanı turları, kaynak kararı (hasta kaynak aldı mı, ilk hamle, tüm atamalar, Minimax/α-β düğüm sayıları), toplam süre ve "Gerçek tanıyı göster" düğmesi |
| **M1 · Ajan & PEAS** | PEAS tabloları ve ortam karakterizasyonu |
| **M2 · Arama Laboratuvarı** | Başlangıç/hedef ve sezgisel seçimi, kenar kapatma; altı algoritmanın rotası harita üzerinde; maliyet/süre/genişletilen düğüm karşılaştırma tablosu; adım adım OPEN/CLOSED tablosu |
| **M3 · Kaynak Oyunu** | Kaynak sayıları ve vakaların girilmesi; Minimax ve α-β kararı, ziyaret edilen/budanan düğüm, tasarruf yüzdesi, sıralı/sırasız karşılaştırma |
| **M4 · Tanı & Açıklama** | Olgular, ateşlenen kurallar, çatışma kümeleri, "Neden?" zinciri, istenen tetkikler ve tetkik turu |
| **M5 · Bulanık Triyaj** | Kaydırıcılarla beş giriş; üyelik fonksiyonu grafikleri (değer çizgisiyle), kural güçleri, birleşik çıkış kümesi ve centroid çizgisi |

Demo için önerilen akış: Senaryo sayfasında aynı tohumla önce kaynak alan bir hasta (ör. `sepsis_suphesi`, tohum 0),
sonra kaynak alamayan bir hasta (ör. `hemorajik_sok_suphesi`, tohum 0) çalıştırılır. Ardından bir asansör kapatılarak
rotanın değiştiği gösterilir.

---

## 11. Test ve Doğrulama

### 11.1 Otomatik testler

`.venv\Scripts\python -m pytest` komutu **201 testi** çalıştırır; tamamı geçmektedir.

| Test dosyası | Test | Kapsam |
|---|---|---|
| `test_modeller.py` | 8 | Ortak tipler, renk eşikleri |
| `test_graf.py` | 7 | Düğüm/kenar sayısı, çift yönlülük, kenar kapatma/açma, maliyetler, ana girişin konumu |
| `test_bilgisiz.py` | 18 | BFS, DFS, IDS, UCS: yol, maliyet, OPEN/CLOSED, genişletilen düğüm |
| `test_bilgili.py` | 6 | Greedy ve A* ders grafı örnekleri, Greedy'nin optimal olmadığı durum, yol yokken davranış |
| `test_sezgisel.py` | 6 | SLD ve Manhattan elle hesap, kabul edilebilirlik, çapraz kenarda Manhattan'ın aşımı |
| `test_minimax.py` | 6 | Oyun ağacı değerleri, en iyi hamle |
| `test_alfabeta.py` | 14 | Minimax ile aynı değer, budama sayıları, sıralama |
| `test_olgu_uretici.py` | 5 | Eşik → olgu, `None` tetkik |
| `test_cikarim.py` | 32 | İleri/geri zincirleme, çakışma çözümü, tetkik isteme, açıklama |
| `test_bulanik.py` | 16 | Üyelik fonksiyonları, Mamdani, centroid, renk |
| `test_senaryo.py` | 7 | Tekrarlanabilir senaryo, gizli tetkik |
| `test_pipeline.py` | 23 | Hasta yolculuğu: muayene yeri, acile sevk, tetkik turu, kaynak kararı, kapalı kenar, 21 tanı × 3 tohum |
| `test_entegrasyon.py` | 27 | Kıyaslama senaryolarında triyaj, tanı-tetkik döngüsü, kapalı kenarlı rotalar, α-β = Minimax, hasta yolculuğu |
| `test_arayuz.py` | 26 | Streamlit sayfalarının hatasız açılması, doğru içerik, renk süzgeci, yolculuk haritası |
| **Toplam** | **201** | |

### 11.2 Uçtan uca doğrulama

21 ön tanının her biri için 5 farklı tohumla (toplam **105 hasta**) tam yolculuk çalıştırılmıştır:

| Ölçüt | Sonuç |
|---|---|
| Doğru ön tanı (son turun birinci ön tanısı = gizli gerçek tanı) | **105 / 105** |
| Tetkiğe gerek kalmadan kesinleşen | 75 hasta |
| 1 tetkik turu gereken | 27 hasta |
| 2 tetkik turu gereken | 3 hasta |
| Kaynak gereken / kaynak alan | 60 / 31 |
| Toplam yolculuk süresi (yol + bekleme) | ortalama 384 sn (en az 8, en çok 1 360 sn) |
| Bir hastanın tüm işlem süresi (5 modül + 6 derinlikli oyun) | ortalama 4,33 ms, en çok 10,68 ms |

İşlem süresi milisaniye düzeyinde olduğu için sistem arayüzde gerçek zamanlı çalışır.

---

## 12. Sınırlılıklar ve Geliştirme Önerileri

- **Sentetik veri.** Hastalar, bilgi tabanıyla aynı tanı profillerinden üretilmektedir. 105/105 doğruluk, sistemin
  tutarlı çalıştığını gösterir; gerçek hasta verisindeki başarıyı göstermez. Gerçek veriyle değerlendirme ve
  senaryolara yanıltıcı/sınırda tetkik sonuçları eklenmesi sonraki adım olabilir.
- **Tek hasta, anlık durum.** Her yolculuk tek bir hastayı izler; hastane yükü yolculuk boyunca değişmez. Birden çok
  hastanın aynı anda geldiği, kaynakların zamanla boşaldığı bir olay simülasyonu ortamı daha gerçekçi kılar.
- **Basitleştirilmiş tıbbi bilgi.** Eşikler ve kurallar eğitim amaçlıdır; bir hekim tarafından doğrulanmamıştır.
- **Oyun modeli.** Aciliyet ve öncelik puanları aynı ölçekte toplanır. Kaynak kullanım süresi ve bekleme maliyeti
  modele katılmamıştır.
- **Sezgisel.** Manhattan bu grafta aşım yapmasa da kuramsal garantisi yoktur. Farklı bir haritada yeniden kontrol
  edilmelidir (`kabul_edilebilir_mi` bunun için yazılmıştır).
- **Belirsizlik ölçüsü.** Kural tabanı kesin kurallarla çalışır. Kurallara güven katsayısı eklenmesi ya da bulanık
  çıkarımla birleştirilmesi, birden fazla ön tanının olasılığa göre sıralanmasını sağlayabilir.

---

## 13. Sonuç

Bu projede, bir hastanın acil servise girişinden tedavi ünitesine ulaşmasına kadar geçen süreci yöneten uçtan uca bir
yapay zekâ sistemi geliştirilmiştir. Zorunlu beş modülün tamamı sıfırdan uygulanmış ve tek bir koordinatör ajan altında
birleştirilmiştir:

- **M1:** Sistem, kısmi gözlemlenebilir, stokastik, ardışık, dinamik ve çoklu ajanlı bir ortamda çalışan hedef tabanlı
  bir ajan olarak tasarlanmış; üç ajan için PEAS analizi yapılmıştır.
- **M2:** 35 düğüm ve 46 kenarlı çok katlı hastane grafı üzerinde altı arama algoritması OPEN/CLOSED listeleriyle
  uygulanmıştır. A\*, UCS ile aynı en ucuz yolu ortalama %50 daha az düğüm genişleterek bulmuştur.
- **M3:** Kaynak paylaşımı sıfır toplamlı bir oyun olarak modellenmiştir. α-β budama, Minimax ile aynı kararı derinlik
  6'da %82,7 (hamle sıralamayla %87,3), derinlik 8'de %92,8'e varan düğüm tasarrufuyla vermiştir.
- **M4:** 80 kurallı, dört katmanlı bir bilgi tabanı üzerinde ileri zincirleme ile tanı, geri zincirleme ile tetkik
  seçimi yapılmıştır. Üç aşamalı çakışma çözümü kullanılmış ve kararın gerekçesi adım adım açıklanmıştır.
- **M5:** Beş değişkenli, 23 kurallı Mamdani denetleyicisi vital bulguların belirsizliğini aciliyet katsayısına
  çevirmiştir. Centroid sonucu elle hesapla doğrulanmıştır.

Modüller ortak veri sözleşmeleri sayesinde birbirinden bağımsız geliştirilmiş, 201 otomatik testle doğrulanmış ve
canlı bir arayüzle sunulmuştur.

---

## Ek A — Kurulum ve Çalıştırma

Python 3.13 gerekir.

```powershell
git clone https://github.com/yusufguclu/akilli-hastane-triyaj.git
cd akilli-hastane-triyaj
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt

# Testler
.venv\Scripts\python -m pytest

# Arayüz
.venv\Scripts\python -m streamlit run src/gui/app.py
```

## Ek B — Ölçümlerin Yeniden Üretilmesi

Bu rapordaki tüm tablolar şu komutla yeniden üretilebilir:

```powershell
.venv\Scripts\python -m scripts.rapor_olcumleri
```

Script şunları yazdırır:

- Beş kıyaslama rotasında sekiz arama yapılandırmasının maliyet, genişletilen düğüm ve medyan süresi (Bölüm 5.6)
- 1190 düğüm çifti üzerindeki ortalamalar ve sezgisellerin kabul edilebilirlik kontrolü (Bölüm 5.5–5.6)
- Kıyaslama kaynak durumunda derinlik 2–8 için Minimax/α-β düğüm sayıları ve tasarruf (Bölüm 6.5a)
- 21 tanı × 5 tohum uçtan uca tanı doğruluğu ve gerçek oyunlardaki budama tasarrufu (Bölüm 6.5b, 11.2)

Tek bir rotayı hızlıca karşılaştırmak için `scripts/karsilastir_arama.py` de kullanılabilir. Süre ölçümleri makineye
göre değişir; maliyet, düğüm sayıları ve tanı sonuçları deterministiktir.

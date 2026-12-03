# Rol 2 — Ajan & Durum Uzayı Modelleme

> Bu not Rol 2'yi üstlenen ekip arkadaşı ve onun kullandığı yapay zeka asistanı için yazıldı.
> Asistana: Bu projede kod, ISE 315 ders slaytlarındaki terim ve akışa uygun, sade ve az yorumla yazılır (yorum yalnızca gerektiği yerde).
> Öğrenci her satırı sözlü savunmada açıklamak zorunda; her adımı ona anlatarak ilerle.

## 1. Görevin özeti

| Sorumluluk | Teslim | Puan etkisi |
|---|---|---|
| PEAS analizi (tablo) | `docs/PEAS.md` + raporda bölüm | Modül 1 (10 puan) |
| Ortam karakterizasyonu (gerekçeli) | `docs/PEAS.md` | Modül 1 |
| Hastane yerleşkesi durum uzayı grafı G = (V, E) | `data/hastane.json` | Modül 2'nin temeli (25 puan) |
| Graf sınıfı (veriyi okuyup komşuları veren yapı) | `src/core/graf.py` | Modül 2 |
| Problem formülasyonu (başlangıç, ardıl fonksiyonu, amaç testi, yol maliyeti) | raporda bölüm | Modül 2 |

Sunumun **ilk 4 dakikası** (mimari, PEAS, durum uzayı) Rol 1 ile birlikte sizin.

İlgili ders slaytları: **Hafta 2** (ajanlar, PEAS, ortam türleri), **Hafta 3** (problem formülasyonu, durum uzayı).

## 2. Alınmış kararlar (değiştirmeden önce Rol 1 ile konuşun)

- Dil: **Python**. Graf yapısı için hazır kütüphane (networkx vb.) **kullanılmaz** — sıfırdan yazılır.
- Ortam: **hastane içi** (bloklar, katlar, koridorlar).
- **Yedek plan:** hastane içi yetersiz kalırsa **şehir ambulans ağı** (hocanın Arad→Bükreş örneği gibi). Bu yüzden arama algoritmaları grafa bağımlı yazılmayacak; yalnızca başka bir JSON dosyası yüklenerek şehir ağına geçilebilmeli.

## 3. Harita tasarım ilkeleri — EN ÖNEMLİ KISIM

Tek yollu (ağaç şeklinde) bir hastane çizilirse BFS, DFS, UCS, Greedy ve A* hepsi **aynı yolu** bulur
ve karşılaştırma tablosu anlamsızlaşır. Bu yüzden graf **bilerek birden fazla alternatif yol** içermeli:

1. **Döngülü koridorlar:** Her katta halka koridor — bir odaya iki yönden ulaşılabilsin.
2. **Birden fazla dikey geçiş:** En az 2 asansör (örn. hızlı ama bekleme süreli hasta asansörü, yavaş servis asansörü) + merdiven.
3. **Bloklar arası çoklu bağlantı:** Zemin kattan bir bağlantı + 2. katta bir köprü.
4. **Farklı kenar maliyetleri:** Kalabalık koridor kısa ama yavaş, köprü uzun ama boş, asansörde bekleme cezası vb.
   (Tüm maliyetler 1 olursa BFS ile UCS aynı sonucu verir.)
5. **Birden fazla giriş:** Ambulans rampası (acil vakalar), ana giriş (yürüyen hasta), çatı helikopter pisti (ağır vaka).
6. **Kapatılabilir kenarlar:** Her kenarda `aktif` bayrağı — demoda "Asansör B arızalı" denip rotanın değiştiği gösterilecek.
   (Bu aynı zamanda ortamın **dinamik** olduğunun somut kanıtı.)
7. **Boyut:** 30–50 düğüm. Hem anlamlı karşılaştırma hem de GUI'de okunabilir çizim için yeterli.

Önerilen kaba iskelet (kesin tasarım sizde):

```
            [Helikopter pisti - çatı]
                     │ (asansör A)
 KAT 2:  A-blok koridoru ══ KÖPRÜ ══ B-blok koridoru (Ameliyathane, YBÜ)
              │                         │
          asansör A, merdiven      asansör B
              │                         │
 KAT 1:  A-blok (Radyoloji) ───── B-blok (Laboratuvar)
              │                         │
 KAT 0:  ACİL ─── Ana koridor (kalabalık) ─── Poliklinik ─── Eczane
          │                │
   Ambulans rampası    Ana giriş
```

Hedef olabilecek üniteler (Rol 7/8 kural tabanının "hedef ünite" çıktısıyla **aynı kimlikleri** kullanmalı):
`ACIL`, `AMELIYATHANE`, `YBU`, `RADYOLOJI`, `LABORATUVAR`, `POLIKLINIK`, `ECZANE`, `ANJIYO` (kalp kateter laboratuvarı).
Giriş düğümleri: `AMBULANS_RAMPASI`, `ANA_GIRIS`, `HELIPAD`. Tam liste için bkz. `docs/VERI_SOZLESMELERI.md`.
İsimlendirme: Türkçe, **yalnızca ASCII** karakter (ş, ğ, ı, ö, ü, ç kullanılmaz).

## 4. Veri formatı (önerilen sözleşme — Rol 1 onaylayınca kesinleşir)

`data/hastane.json`:

```json
{
  "maliyet_birimi": "saniye",
  "dugumler": [
    {"id": "ACIL", "ad": "Acil Servis", "blok": "A", "kat": 0, "x": 10, "y": 5, "tur": "unite"},
    {"id": "ASN_A_K0", "ad": "Asansör A (Kat 0)", "blok": "A", "kat": 0, "x": 20, "y": 5, "tur": "asansor"}
  ],
  "kenarlar": [
    {"a": "ACIL", "b": "ASN_A_K0", "maliyet": 12, "tur": "koridor", "aktif": true}
  ]
}
```

- `x`, `y`: kat planındaki konum (metre). `kat`: tamsayı. Bunlar **sezgisel fonksiyon** (Rol 4) ve **GUI çizimi** (Rol 10) için gerekli.
- Kenarlar **çift yönlü** kabul edilir (a↔b).
- `maliyet`: o kenarı geçmenin süresi (saniye). Asansör bekleme cezası gibi ekler bu sayıya dahil edilir.

Graf sınıfının diğer modüllere sunacağı arayüz (fonksiyon isimleri ortak sözleşmedir):

| Fonksiyon | Ne döndürür | Kim kullanır |
|---|---|---|
| `komsular(dugum_id)` | Sadece **aktif** kenarlardan `[(komsu_id, maliyet), ...]` | Rol 3, Rol 4 (ardıl fonksiyonu) |
| `dugum(dugum_id)` | Düğüm bilgisi (ad, blok, kat, x, y, tur) | Rol 4 (sezgisel), Rol 10 (çizim) |
| `kenar_kapat(a, b)` / `kenar_ac(a, b)` | — | Pipeline / GUI (dinamik ortam senaryosu) |

## 5. Sezgisel uyumu (Rol 4 ile birlikte karar verilecek)

Maliyet **saniye** olduğu için sezgisel de saniye cinsinden olmalı. A*'ın optimal olması için h(n)
**gerçek kalan maliyeti asla aşmamalı** (Hafta 5, "underestimate" slaytı). Öneri:

- h_Manhattan(n) = (|x₁−x₂| + |y₁−y₂|) / robotun en yüksek hızı + |kat₁−kat₂| × (en hızlı kat geçiş süresi)
- h_SLD(n) = √((x₁−x₂)² + (y₁−y₂)²) / robotun en yüksek hızı + |kat₁−kat₂| × (en hızlı kat geçiş süresi)

Bunun tutması için kenar maliyetleri, iki düğüm arasındaki mesafe / en yüksek hızdan **küçük olmamalı**.
Harita verisini girerken bu kurala uyun (bir doğrulama testi yazılacak).

## 6. Problem formülasyonu (Hafta 3, slayt 36 biçiminde raporlanacak)

- **Başlangıç durumu:** Robotun/hastanın bulunduğu düğüm (örn. `AMBULANS_RAMPASI`)
- **Ardıl fonksiyonu S(x):** `komsular(x)` — x'ten geçilebilen düğümler ve adım maliyetleri
- **Amaç testi:** x == hedef ünite (örn. `AMELIYATHANE`)
- **Yol maliyeti:** kenar maliyetlerinin toplamı, c(x, a, y) ≥ 0

## 7. PEAS ve ortam karakterizasyonu — başlangıç taslağı

Hocanın Hafta 2 "hastalık teşhisi için akıllı ajan" örneğinden genişletilecek. Her alt ajan için ayrı tablo:

| Ajan | P (Başarım) | E (Ortam) | A (Tepki vericiler) | S (Algılayıcılar) |
|---|---|---|---|---|
| Acil Müdahale Koordinatörü | ... | ... | ... | ... |
| Otonom Sedye/İlaç Robotu | ... | ... | ... | ... |
| Triyaj / Teşhis ajanı | ... | ... | ... | ... |

Ortam özellikleri her biri **gerekçesiyle** yazılmalı: tam/kısmi gözlemlenebilir, deterministik/stokastik,
epizodik/ardışık, statik/dinamik, ayrık/sürekli, tek/çoklu ajan. (Hafta 2 slayt 27–29 — hoca tıbbi teşhisi
"H, H, H, H, H" işaretlemiş; robot navigasyonu için farklı çıkabilir, farkı açıklamak puan getirir.)

## 8. Savunmada sorulabilecek sorular (hazırlık)

- Durum uzayınızda bir "durum" nedir? Kaç durum var?
- Neden graf, neden ağaç değil? Döngüler arama algoritmalarını nasıl etkiler (CLOSED listesi neden gerekli)?
- Kenar maliyetlerini neye göre belirlediniz?
- Ortamınız neden dinamik / kısmi gözlemlenebilir?
- Sezgiseliniz neden kabul edilebilir (admissible)? Bir kenar maliyetini çok küçük yazsaydınız ne olurdu?
- PEAS'taki başarım ölçütü sayısal olarak nasıl ölçülüyor?

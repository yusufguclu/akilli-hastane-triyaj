# Rol 9 — Bulanık Denetim & Matematiksel Modelleme

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim | Puan |
|---|---|---|
| Üçgen ve yamuk üyelik fonksiyonları (matematiksel formülasyon) | `src/fuzzy/uyelik.py` | Modül 5 (15 puan) |
| Bulanıklaştırma | `src/fuzzy/bulaniklastirma.py` | |
| Mamdani kural tabanı ve min-max çıkarım | `src/fuzzy/mamdani.py` | |
| Durulaştırma (centroid) | `src/fuzzy/durulastirma.py` | |
| `TriyajSonucu` üretimi | `src/fuzzy/triyaj.py` | |
| Slayt/ödev testleri | `tests/test_bulanik.py` | |

İlgili slaytlar: **Hafta 11** (bulanık mantık, bulanık kümeler, üyelik derecesi hesaplama, basınç örneği, klima ödevi).
Mamdani min-max ve centroid **Hafta 12**'de işlenecek gibi görünüyor; o slayt gelince notasyona uyarlayın.

## 2. Alınmış kararlar

- **Girişler (5):** `ates`, `nabiz`, `spo2`, `tansiyon_sistolik`, `agri`. Her biri 3 terim.
  (5 giriş × 3 terim = 243 kombinasyon; 20–30 anlamlı kural yazılır. Diğer bulgular kural tabanında — Rol 7.)
- **Çıkış:** `aciliyet` ∈ [0, 100]. Renk: < 40 `YESIL`, 40–70 `SARI`, ≥ 70 `KIRMIZI`.
- **Gösterim** hocanın ödevindeki gibi: üçgen `[a, b, c]`, yamuk `[a, b, c, d]`.
- **Mamdani:** VE → min, kuralın çıkış kümesini kesme → min, kuralları birleştirme → max.
- **Centroid ayrık toplamla:** evren 0..100, adım 1 → `aciliyet = Σ(x · μ(x)) / Σ μ(x)`. Hiç kural ateşlenmezse (Σμ = 0) tanımlı bir varsayılan döndür ve bunu açıkla.

## 3. Önerilen üyelik fonksiyonları (taslak — klinik mantıkla gözden geçirin)

| Değişken | Terim 1 | Terim 2 | Terim 3 |
|---|---|---|---|
| `ates` (°C) | normal [34, 34, 37.0, 37.8] | hafif [37.2, 38.0, 38.8] | yuksek [38.3, 39.5, 42, 42] |
| `nabiz` | dusuk [30, 30, 45, 60] | normal [50, 65, 90, 105] | yuksek [90, 130, 200, 200] |
| `spo2` (%) | kritik [70, 70, 85, 90] | dusuk [88, 92, 95] | normal [93, 96, 100, 100] |
| `tansiyon_sistolik` | dusuk [60, 60, 85, 100] | normal [90, 110, 130, 145] | yuksek [135, 170, 240, 240] |
| `agri` (0–10) | hafif [0, 0, 2, 4] | orta [3, 5, 7] | siddetli [6, 8, 10, 10] |
| **`aciliyet`** (çıkış) | dusuk [0, 0, 20, 40] | orta [30, 50, 70] | yuksek [60, 80, 100, 100] |

Örnek kurallar: "spo2 kritik → aciliyet yuksek", "tansiyon dusuk VE nabiz yuksek → aciliyet yuksek" (şok),
"ates hafif VE nabiz normal VE agri hafif → aciliyet dusuk".

## 4. Arayüz

```python
ucgen(x, a, b, c) -> float
yamuk(x, a, b, c, d) -> float
bulaniklastir(hasta) -> dict              # {"ates": {"normal": 0.0, "hafif": 0.3, ...}, ...}
kurallari_isle(uyelikler, kurallar) -> list   # [{"kural": "R3", "guc": 0.3, "cikis_terimi": "orta"}, ...]
birlestir(kural_gucleri) -> list          # her x için birleşik μ (max)
centroid(birlesik) -> float
triyaj_yap(hasta) -> TriyajSonucu
```

## 5. Slayt / ödev testleri

- **Hafta 11 klima ödevi:** Sıcaklık 27 °C → Ilımlı [15, 25, 35] üyeliği **0.8**; Nem %65 → Orta [20, 50, 80] üyeliği **0.5**.
  "Ilımlı VE Orta → Fan Orta" kuralının gücü min(0.8, 0.5) = **0.5**.
- **Hafta 11 hava sıcaklığı örneği:** 22 °C için soğuk 0, ılık (15–25 artan) **0.7**, sıcak 0.
- **Centroid simetri testi:** Yalnızca simetrik üçgen "orta" [30, 50, 70] kesilerek ateşlenirse centroid **50** olmalı.

## 6. Savunmada sorulabilecek sorular

- Bulanık küme ile klasik küme farkı? Üyelik derecesi olasılık mıdır? (Hafta 11 — hayır, farkını açıkla)
- Üçgen ve yamuk fonksiyonun formülünü tahtaya yaz.
- Mamdani'de VE için neden min, birleştirmede neden max?
- Centroid nedir, neden "ağırlık merkezi"? Ayrık toplam formülünü açıkla.
- Neden sadece 5 giriş? Daha fazla olsaydı ne olurdu?
- Bir hasta için aciliyeti elle hesapla (sözlü savunmada istenebilir).

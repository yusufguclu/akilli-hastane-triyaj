# Rol 7 — Mantıksal Bilgi Tabanı Mühendisi

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.
> Tıbbi eşikler eğitim amaçlıdır; gerçek klinik ölçütlere (SIRS, qSOFA, FAST, şok indeksi) dayandırılır ama basitleştirilir.

## 1. Görevin özeti

| Sorumluluk | Teslim | Puan |
|---|---|---|
| Kural tabanı (tüm katmanlar) | `data/kurallar.json` | Modül 4 (20 puan, Rol 8 ile ortak) |
| Olgu üretici: sayı/seçim → sembolik olgu (Katman 0) | `src/logic/olgu_uretici.py` | |
| Çakışma çözümü için kural öncelikleri | `data/kurallar.json` | |
| Tanı listesi ve gerekçeleri | rapor | |

İlgili slaytlar: **Hafta 7** (uzman sistemler, bilgi tabanı, IF-THEN kuralları), **Hafta 9** (önerme & yüklem mantığı, Modus Ponens).

## 2. Alınmış kararlar

- **Bilgi tabanı ile çıkarım motoru ayrıdır** (Hafta 7, uzman sistem bileşenleri). Kurallar kodda değil, `data/kurallar.json`'da veri olarak durur. Rol 8'in motoru bu dosyayı okur.
- **Katmanlar** (bkz. `docs/VERI_SOZLESMELERI.md` Bölüm 4):
  K0 olgu üretimi → K1 klinik bulgu (`sirs_pozitif`, `hipoksi`, `sok_bulgusu`, `fast_pozitif` ...) → K2 ön tanı (21 tanı) → K3 karar (hedef ünite, kaynak, renk).
- **Koşullar VE ile bağlanır.** VEYA gerekiyorsa aynı sonuca giden **ayrı kurallar** yazılır.
  "En az 2 ölçüt" gibi durumlar (SIRS) kombinasyon kurallarıyla ya da K1'de ara olgularla çözülür.
- **Olumsuzlama:** `"!olgu"` = olgu çalışma alanında **yok** (kapalı dünya varsayımı). Ör. `basit_enfeksiyon` için `"!kirmizi_bayrak"`.
- **Karar olguları** `anahtar=deger` biçiminde: `"hedef=YBU"`, `"kaynak=YBU_YATAGI"`, `"renk=KIRMIZI"`.
- Her tanı için en az bir **kırmızı bayrak** ve bir **ayırt edici tetkik** belirlenir (geri zincirleme tetkik istemek için bunu kullanır).

## 3. Veri biçimi (`data/kurallar.json`)

```json
{
  "esikler": [
    {"olgu": "ates_yuksek", "grup": "vital", "alan": "ates", "operator": ">", "deger": 38.0},
    {"olgu": "troponin_yuksek", "grup": "tetkikler", "alan": "troponin", "operator": ">", "deger": 0.04},
    {"olgu": "gogus_agrisi_baski", "grup": "belirtiler", "alan": "gogus_agrisi", "operator": "==", "deger": "baski"}
  ],
  "kurallar": [
    {
      "id": "K1-01", "katman": 1,
      "kosullar": ["ates_yuksek", "nabiz_yuksek", "solunum_yuksek"],
      "sonuclar": ["sirs_pozitif"],
      "oncelik": 50,
      "aciklama": "SIRS: ateş, taşikardi ve takipne birlikte"
    },
    {
      "id": "K3-05", "katman": 3,
      "kosullar": ["sepsis_suphesi"],
      "sonuclar": ["hedef=YBU", "kaynak=YBU_YATAGI", "renk=KIRMIZI"],
      "oncelik": 90,
      "aciklama": "Sepsis şüphesinde yoğun bakım"
    }
  ]
}
```

Bir tetkik `None` ise o tetkiğe dayanan olgu **üretilmez** (ne doğru ne yanlış — bilinmiyor). Geri zincirleme bu boşluğu bulup tetkik ister.

**`grup` değeri, `Hasta` içindeki alanın bulunduğu yerin adıdır:** `"vital"`, `"belirtiler"`, `"oyku"`, `"tetkikler"`
ya da hastanın kendi alanları için `"hasta"` (ör. `{"olgu": "yas_50_ustu", "grup": "hasta", "alan": "yas", "operator": ">", "deger": 50}`).
Olgu üretici değeri `grup`'a göre okur: `"hasta"` ise `hasta.yas`, değilse `hasta.vital.ates`, `hasta.tetkikler.troponin` gibi.
Triyaj sonucuna dayanan olgular için `"triyaj"` grubu kullanılır (ör. `"alan": "aciliyet", "operator": ">=", "deger": 70`).

## 4. Arayüz

```python
olgulari_uret(hasta, triyaj, esikler) -> (olgular: set, aciklamalar: list)
    # aciklamalar: ["ates 38.7 > 38.0 -> ates_yuksek", ...]
kural_tabanini_yukle(dosya_yolu) -> (esikler, kurallar)
```

## 5. Slayt testi

Hafta 7 slayt 41–42 örneği: yaş 55, kan basıncı yüksek, göğüs ağrısı baskı tarzında, nefes darlığı var.
Kural 1: yaş > 50 ∧ kan basıncı yüksek → kalp krizi riski. Kural 2: göğüs ağrısı baskı ∧ nefes darlığı → risk artar, acil müdahale.
Beklenen: olgu üretici `yas_50_ustu`, `tansiyon_yuksek`, `gogus_agrisi_baski`, `nefes_darligi` üretir; Rol 8'in motoruyla `akut_mi_suphesi` ve acil müdahale kararı çıkar.

## 6. Savunmada sorulabilecek sorular

- Olgu ile kural arasındaki fark nedir? Bilgi tabanı ile veri tabanı (olgular) farkı? (Hafta 7)
- Modus Ponens nedir? Kural tabanınızda bir örnekle gösterin. (Hafta 9)
- Bir eşiği (ör. ateş 38.0) neden o değerde seçtiniz?
- Aynı anda tetiklenen iki kuralın öncelikleri neden öyle?
- `!olgu` (olumsuzlama) kapalı dünya varsayımı ne demek, riski ne?
- Önerme mantığı ile yüklem mantığı farkı; kurallarınız hangisine daha yakın?

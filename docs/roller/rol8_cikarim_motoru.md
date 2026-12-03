# Rol 8 — Çıkarım Motoru & Açıklama Modülü

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim |
|---|---|
| İleri zincirleme (veri güdümlü) | `src/logic/cikarim.py` |
| Geri zincirleme (hedef güdümlü) — eksik tetkik bulma | `src/logic/cikarim.py` |
| Çakışma çözümü | `src/logic/cikarim.py` |
| Açıklama modülü: "Neden?" ve "Nasıl?" | `src/logic/aciklama.py` |
| `TaniSonucu` üretimi | `src/logic/cikarim.py` |
| Slayt testleri | `tests/test_cikarim.py` |

İlgili slaytlar: **Hafta 7** (çıkarım mekanizması, çalışma alanı, ileri/geri çıkarım örnekleri, açıklama), **Hafta 9** (Modus Ponens, çıkarım).

## 2. Alınmış kararlar

- **İkisi de yazılır** ve ikisinin de görevi var:
  - İleri zincirleme: olgulardan şüpheli tanıları ve kararları bulur.
  - Geri zincirleme: şüpheli bir tanıyı hipotez alır; onu kanıtlamak için gereken olgu bir tetkiğe dayanıyorsa ve tetkik `None` ise → `istenen_tetkikler`.
- **İleri zincirleme döngüsü (tanı-seç-uygula, üretim sistemi):**
  1. Eşleştir: koşullarının hepsi çalışma alanında olan ve sonucu henüz eklenmemiş kuralları bul (**çatışma kümesi**).
  2. Seç: çatışma kümesinden **bir** kural seç (çakışma çözümü).
  3. Uygula: sonuçlarını çalışma alanına ekle (Modus Ponens), adımı kaydet.
  4. Yeni kural tetiklenmeyene kadar tekrarla.
- **Çakışma çözümü sırası:** (1) öncelik (yüksek önce) → (2) özgüllük (koşul sayısı çok olan önce) → (3) bilgi tabanındaki sıra.
- **Bir kural bir kez ateşlenir** (refraction).
- **Hayati tehdit istisnası:** `renk=KIRMIZI` ve kırmızı bayrak varsa `durum = "KESIN"` (tetkik beklenmez).

## 3. Arayüz

```python
ileri_zincirleme(olgular, kurallar) -> (calisma_alani: set, adimlar: list)
geri_zincirleme(hipotez, olgular, kurallar, esikler) -> (sonuc, eksik_tetkikler, adimlar)
    # sonuc: True (kanıtlandı) / False (kanıtlanamaz) / None (bilgi eksik)
catisma_coz(catisma_kumesi) -> kural
tani_koy(hasta, triyaj, esikler, kurallar) -> TaniSonucu

# aciklama.py
neden(olgu, adimlar) -> list[str]     # "Bu sonuca neden varıldı?" — olgudan geriye kural zinciri
nasil(olgu, adimlar) -> list[str]     # "Nasıl hesaplandı?" — adım adım ileri akış
```

Adım kaydı: `{"adim": 3, "kural": "K2-07", "kullanilan_olgular": [...], "uretilen": [...], "catisma_kumesi": [...], "metin": "..."}`.
`catisma_kumesi` sayesinde GUI "bu turda 3 kural tetiklendi, öncelik nedeniyle K2-07 seçildi" gösterebilir.

## 4. Slayt testleri

- **İleri — Hafta 7 slayt 41–42:** yaş 55, tansiyon yüksek, baskı tarzı göğüs ağrısı, nefes darlığı → kalp krizi riski, acil müdahale.
- **Geri — Hafta 7 slayt 46:** hipotez "kalp krizi riski yüksek mi?" → Kural 1 koşulları (yaş > 50, kan basıncı yüksek) kontrol edilir → sağlanır → kanıtlandı.
- **Tetkik isteme:** Aynı hasta troponin `None` ise ve kesin tanı troponin istiyorsa → `eksik_tetkikler = ["troponin"]`, `durum = "TETKIK_GEREKLI"`.
- **Çakışma:** İki kural aynı turda tetiklenince yüksek öncelikli olanın seçildiği bir test.

## 5. Savunmada sorulabilecek sorular

- İleri ve geri zincirleme farkı nedir? Hangisini ne zaman kullanıyorsunuz?
- Çalışma alanı (working memory) nedir? (Hafta 7)
- Çatışma kümesi nedir, nasıl çözüyorsunuz? Neden bu sırayla?
- Bir kural neden iki kez ateşlenmiyor?
- Açıklama modülü "neden" sorusuna nasıl cevap üretiyor? Bir örnek göster.
- Modus Ponens ile Modus Tollens farkı? Sonucu onaylama yanılgısı nedir? (Hafta 9)

# Rol 10 — Arayüz (GUI) & Entegrasyon / Test

> Asistana: Kodu sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim | Puan |
|---|---|---|
| Canlı arayüz | `src/gui/` | Canlı Demo & GUI (10 puan) |
| Senaryo üreteci (gizli gerçek tanılı rastgele hasta) | `src/senaryo.py` (Rol 1 ile) | |
| Kıyaslama senaryoları (sabit başlangıç-hedef çiftleri, sabit hastalar) | `data/kiyaslama.json` | |
| Entegrasyon testleri | `tests/test_entegrasyon.py` | |

## 2. Hocanın istedikleri (PDF)

- Puanlama: "Sistemin gerçek zamanlı çalışması, **parametre girişleri** ve **grafiksel sunum**".
- Sunum 8–12. dakika: "**Rastgele bir acil durum senaryosunda** rota bulma, hasta triyajı ve kaynak paylaşımı testi".
- Belirli bir teknoloji istenmiyor.

## 3. Alınmış kararlar

- **Streamlit** (Python ile hızlı web arayüzü). Çizimler **matplotlib**.
- Arayüz algoritma içermez; sadece `pipeline.py`'yi ve modüllerin dışa açık fonksiyonlarını çağırır.
- Senaryo sayfası `hasta_yolculugu(hasta, gizli_tetkikler, gercek_tani, hastane, kapali_kenarlar) -> SenaryoSonucu` çağırır
  (parametreler `docs/VERI_SOZLESMELERI.md` Bölüm 7). Gövde şimdilik geçici: yalnızca `hasta`, `gercek_tani`,
  `kapali_kenarlar` dolu döner; diğer alanlar için sahte veriyle çalış, A* gelince gerçeği gelir.
- Modüller hazır olmadan başlayabilirsin: `src/core/modeller.py`'deki tiplerle **sahte (örnek) veri** üretip sayfaları kur, modüller geldikçe gerçeğine bağla.

## 4. Sayfalar

| Sayfa | İçerik |
|---|---|
| **1. Senaryo (ana demo)** | "Rastgele senaryo" düğmesi veya hasta formu (4 sekme: vital, belirtiler, öykü, tetkikler) → hasta yolculuğu harita üzerinde adım adım (giriş → ACIL → tetkik → son ünite), her adımda triyaj, tanı, açıklama; sonda "sistemin tanısı vs gerçek tanı" |
| **2. Arama Laboratuvarı** | Başlangıç/hedef seç, kenar kapat ("Asansör B arızalı"), 6 algoritmayı (BFS, DFS, IDS, UCS, Greedy, A*) çalıştır → harita üzerinde rotalar + karşılaştırma tablosu (maliyet, süre, genişletilen düğüm) + adım adım OPEN/CLOSED tablosu (slayttaki gibi) |
| **3. Kaynak Oyunu** | Kaynak sayıları ve vakaları gir → Minimax ve α-β kararı, ziyaret edilen/budanan düğüm, tasarruf %, sıralı/sırasız karşılaştırma |
| **4. Tanı & Açıklama** | Olgular, ateşlenen kurallar, çatışma kümeleri, "Neden?" zinciri, istenen tetkikler |
| **5. Bulanık Triyaj** | Kaydırıcılarla 5 giriş → üyelik fonksiyonu grafikleri (değer çizgisiyle), kural güçleri, birleşik çıkış şekli ve centroid çizgisi |
| **6. Ajan & PEAS** | Rol 2'nin PEAS tabloları ve ortam karakterizasyonu |

## 5. Senaryo üreteci

```python
senaryo_uret(tohum=None, tani=None) -> (gorunen_hasta: Hasta, gizli_tetkikler: Tetkikler, gercek_tani: str)
```

**Durum:** Rol 1 yazdı (`src/senaryo.py`). `tani` verilirse o tanıdan senaryo üretir (demo için belirli bir vaka seçmek).
Tetkik formu için seçenekler `modeller.TETKIK_SECENEKLERI`'nde.

Rastgele bir gerçek tanı seçer (`docs/VERI_SOZLESMELERI.md` Bölüm 4.2), o tanıya uygun vital/belirti/öykü üretir (biraz gürültüyle),
tetkik sonuçlarını **gizli** tutar. `tohum` verilirse aynı senaryo tekrar üretilir (demo provası için önemli).

## 6. Savunmada sorulabilecek sorular

- Arayüz bir algoritma çalıştırıyor mu, yoksa sadece çağırıyor mu? Mimari neden böyle?
- Rastgele senaryo nasıl üretiliyor? Gerçek tanı nasıl gizli tutuluyor?
- Karşılaştırma tablosundaki süre nasıl ölçülüyor? Neden her çalıştırmada biraz farklı?
- Bir kenar kapatıldığında rota nasıl yeniden hesaplanıyor?

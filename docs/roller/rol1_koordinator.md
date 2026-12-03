# Rol 1 — Proje Koordinatörü & Sistem Mimarı

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim |
|---|---|
| Modüller arası veri akışı ve sözleşmeler | `docs/VERI_SOZLESMELERI.md`, `src/core/modeller.py` |
| Hasta yolculuğu (modülleri bağlayan koordinatör ajan) | `src/pipeline.py` |
| GitHub organizasyonu: repo, dallar, PR inceleme, birleştirme | GitHub deposu |
| Raporun mimari bölümü, sunumun ilk 4 dakikası (Rol 2 ile) | rapor + sunum |
| Tüm modüllere kavramsal hakimiyet | — |

## 2. Fazlar

| Faz | İçerik | Durum |
|---|---|---|
| 0 – Temel | Python, repo, rehber, iskelet, `modeller.py`, rol notları | devam ediyor |
| 1 – Çekirdekler | Her rol kendi modülünü + slayt testini yazar | |
| 2 – Entegrasyon | `pipeline.py` (hasta yolculuğu), GUI iskeleti, senaryo üreteci | |
| 3 – Ölçüm | Arama karşılaştırma tablosu, budama oranları, PEAS/ortam raporu | |
| 4 – Teslim | Teknik rapor, sunum, **savunma provası** (Rol 1 hoca rolünde herkese soru sorar) | |

## 3. `pipeline.py` — hasta yolculuğu (Faz 2)

`docs/VERI_SOZLESMELERI.md` Bölüm 8'deki akışı uygular. Bu, Hafta 2'deki **hedef tabanlı ajan**dır:

```
konum = hasta.giris_noktasi
1. rota(konum → ACIL)                        # M2
2. triyaj = bulanik_triyaj(hasta)             # M5
3. tani = cikarim(hasta, triyaj)              # M4 (ileri zincirleme)
4. tur = 0
   while tani.durum == "TETKIK_GEREKLI" and tur < 2 and not hayati_tehdit:
       unite = tani.istenen_tetkikler[0].unite
       rota(konum → unite); bekle(tetkik süresi)    # M2
       hasta.tetkikler'e gizli sonucu aç            # algılama eylemi
       tani = cikarim(hasta, triyaj); tur += 1      # M4
5. if tani.gereken_kaynak: karar = kaynak_oyunu(...)  # M3
6. rota(konum → tani.hedef_unite)               # M2
7. SenaryoSonucu döndür
```

## 4. PR inceleme kontrol listesi

- [ ] Sadece o rolün dosyaları değişmiş mi?
- [ ] `modeller.py`'deki tipleri doğru kullanıyor mu? Başka modülü import ediyor mu? (etmemeli)
- [ ] Hazır algoritma kütüphanesi var mı? (olmamalı)
- [ ] Slayt testi var mı ve geçiyor mu? (`.venv\Scripts\python -m pytest`)
- [ ] İsimler ASCII ve Türkçe mi? Kodda slayt atfı (ör. "Hafta 4 slaytı") **yok** mu?
- [ ] Commit'ler küçük ve anlamlı mı?

## 5. Öğrenme planı (ayrı sohbetler)

Bu proje klasöründe her konu için ayrı sohbet: (1) ajanlar ve PEAS, (2) bilgisiz arama, (3) bilgili arama ve sezgiseller,
(4) minimax ve α-β, (5) mantık ve ileri/geri zincirleme, (6) bulanık mantık (elle hesap), (7) Git/GitHub pratiği, (8) Python mimarisi ve test.

## 6. Savunmada sorulabilecek sorular

- Sistemin uçtan uca veri akışı nedir? Bir hasta girdiğinde hangi modül hangi sırayla çalışır?
- Modüller neden birbirini import etmiyor? Bunun faydası ne?
- `Hasta` neden dört gruba ayrıldı? Tetkiklerin `None` olması neyi temsil ediyor?
- Koordinatör ajan hangi ajan türü (Hafta 2)? Neden?
- Hayati tehditte neden tetkik beklenmiyor? Bu karar hangi modülde veriliyor?
- `SenaryoSonucu.tani_dogru_mu` PEAS'ta neye karşılık geliyor?

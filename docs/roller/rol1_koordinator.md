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
hasta, gizli, gercek_tani = senaryo_uret(tohum);  hastane = hastane_durumu_uret(tohum)
konum = hasta.giris_noktasi
1. rota(konum → ACIL)                                        # M2, A*
2. triyaj = triyaj_yap(hasta)                                 # M5
3. tani = tani_koy(hasta, triyaj, ...)                        # M4 (hayati tehditte zaten KESIN döner)
4. tur = 0
   while tani.durum == "TETKIK_GEREKLI" and tur < MAX_TETKIK_TURU:
       unite, tetkikler = siradaki_tetkikler(tani, hasta)
       if unite is None: break
       rota(konum → unite)                                    # M2 (ACIL'deyse yol yok)
       bekleme = tetkikleri_ac(hasta, gizli, tetkikler)       # algılama eylemi
       tani = tani_koy(hasta, triyaj, ...); tur += 1          # M4
5. if tani.gereken_kaynak:
       durum = kaynak_durumu_olustur(hastane, hasta, oyun_aciliyeti(triyaj, tani), tani.gereken_kaynak)
       karar = en_iyi_hamle_alfabeta(...)                     # M3
6. rota(konum → tani.hedef_unite)                             # M2
7. SenaryoSonucu(toplam_sure_sn=toplam_sure_hesapla(...), tani_dogru_mu=tani_dogru_mu(...))
```

Giriş noktası: `hasta_yolculugu(hasta, gizli_tetkikler=None, gercek_tani=None, hastane=None, kapali_kenarlar=None) -> SenaryoSonucu`.
Yukarıdaki akışı uygular. Rotalar A* + SLD. Kararlar:
- Ambulans/helipad hastası ACIL'de, yürüyerek gelen hasta ana girişteki triyaj masasında muayene edilir (`triyaj_yeri`).
  Masada son renk YESIL değilse hasta ACIL'e sevk edilir; YESIL hasta acile uğramadan hedefe gider.
- Gizli tetkik yoksa (GUI formu) tetkik turuna çıkılmaz; sonuç açılamayacağı için yeni bilgi gelmez.
- Tanı bulunamazsa son renk YESIL ise `POLIKLINIK`, SARI/KIRMIZI ise `ACIL`'de gözlem (`son_hedef`).
- Kaynak oyunu iki taraf da en iyi hamleyi oynayarak sonuna kadar oynatılır (`oyunu_oyna`); `atamalar` tüm atamalardır.
  Hasta kaynak alamasa da hedef üniteye götürülür, karar yalnızca raporlanır.

**Yazılmış yardımcılar** (`src/pipeline.py`, testleri `tests/test_pipeline.py`):

| Fonksiyon | Karar |
|---|---|
| `siradaki_tetkikler` | İlk eksik tetkiğin ünitesine gidilir, **o ünitedeki tüm eksik tetkikler** aynı turda yapılır. Yapılmış tetkik tekrar istenmez. |
| `tetkikleri_ac` | Gizli değerler hastaya yazılır; bekleme = o ünitedeki **en uzun** tetkik süresi (aynı anda yapılır). Gizli değer yoksa (GUI formu) açılmaz. |
| `oyun_aciliyeti` | Kural tabanı rengi yükselttiyse aciliyet o rengin eşiğine çekilir (KIRMIZI → en az 70). Hiç düşürülmez. |
| `kaynak_durumu_olustur` | Hastane yüküne yeni hastayı ekleyen **yeni** `KaynakDurumu`; hastane nesnesi değişmez. |
| `toplam_sure_hesapla` | Bulunan yolların maliyeti + bekleme süreleri (algoritmanın `sure_ms`'i dahil değil). |
| `tani_dogru_mu` | Son turun **birinci** ön tanısı = gerçek tanı. Gerçek tanı yoksa `None`. |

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

# Sunum ve Canlı Demo Akışı (12 dakika)

Tüm sayılar aşağıdaki tohumlarla denenmiştir; aynı girişle her seferinde aynı sonuç çıkar.

## Sunumdan önce (5 dk)

- [ ] `git pull origin main`, ardından `.venv\Scripts\python -m pytest` → 193 test geçmeli.
- [ ] Arayüzü sunumdan **önce** aç: `.venv\Scripts\python -m streamlit run src/gui/app.py`
- [ ] Projeksiyonda okunurluk için açık tema: sağ üst ⋮ → Settings → Theme: Light.
- [ ] Tarayıcı tam ekran (F11), başka sekme kapalı.
- [ ] Her sayfayı bir kez açıp kapat (ilk açılış birkaç saniye sürer).

## 0–4. dakika — Mimari, PEAS, durum uzayı

| Ekran | Göster | Söylenecek ana fikir |
|---|---|---|
| Rapor Bölüm 3.3 (akış şeması) | Hasta yolculuğu | "Modüller birbirini import etmez; tek bağlayıcı `pipeline.py`. Hasta: giriş → ACIL → triyaj → çıkarım → (gerekirse tetkik) → kaynak oyunu → hedef ünite." |
| **M1 · Ajan & PEAS** | PEAS sekmeleri | "Koordinatör hedef tabanlı ajan. Ortam kısmi gözlemlenebilir (tetkikler gizli), stokastik, ardışık, dinamik, çoklu ajan." |
| **M2 · Arama Laboratuvarı** → harita | 35 düğüm, 2 blok, 4 kat | "Kenar maliyeti saniye. A asansörü hızlı (25 sn/kat), B asansörü yavaş (45), merdiven en yavaş (60)." |

## 4–8. dakika — Algoritmaların teknik gösterimi

**Arama (M2 · Arama Laboratuvarı)**
1. Başlangıç: Ambulans Rampası, Hedef: Ameliyathane → **"Örnek: A asansörü arızalı"** → **Çalıştır**.
2. Tabloyu göster: BFS/DFS/IDS **248 sn**, UCS ve A* **208 sn**. "BFS en az kenarı bulur, en ucuzu değil."
3. Genişletilen düğüm: IDS **156**, UCS **34**, A* **27**, Greedy **14**. "A* aynı en ucuz yolu daha az düğümle buldu."
4. Haritada kırmızı ✕ ile kapalı asansörü, yolun merdivenden çıktığını göster.
5. "Adım adım" bölümünde birkaç adım ilerleyip OPEN/CLOSED listesini göster.

**Minimax ve α-β (M3 · Kaynak Oyunu)**
1. "Büyük örnek", derinlik 6: Minimax **3203** düğüm, α-β **555** → **%82,67 tasarruf**, "Minimax ile aynı karar ✔".
2. **Sıralı hamle**'yi işaretle → α-β **406** düğüm, **%87,32**. "İyi hamle önce denenince daha erken budanır."
3. Karşılaştırma grafiği: derinlik arttıkça tasarruf artıyor.

**Çıkarım (M4 · Tanı & Açıklama)**
1. Tanı `akut_mi_suphesi`, tohum `0` → **Hasta üret** → **Çıkarım yap**.
2. "Bulanık renk SARI → son renk KIRMIZI: kural tabanı rengi yükseltti." Durum **TETKIK_GEREKLI**, istenen: troponin (geri zincirleme).
3. "Bu sonuca neden ulaşıldı?" zincirini oku: K2-07 ← K1-01 ← K0 olguları. Çatışma kümesinde seçim gerekçesi.
4. **Tetkikleri yap ve yeniden çıkarım yap** → troponin yüksek, K2-09 öncelik (93) ile seçildi, durum **KESIN**.

**Bulanık triyaj (M5)** — vakit kalırsa
- Kaydırıcılar: ateş 39,2 · nabız 135 · SpO₂ 92 · tansiyon 84 · ağrı 0 → aciliyet **84,70 KIRMIZI** (raporda elle hesabı var).

## 8–12. dakika — Canlı demo (Senaryo sayfası)

Harita açılınca yolculuğun tamamı görünür: her bacak ayrı renkte ve numaralı, yandaki kutuda bacakların listesi var.
Aynı ünitede kalınan adım (ör. tetkik acilde yapıldıysa) ünitenin etrafında halka olarak çizilir.

**Senaryo 1 — dolaşan hasta, kaynak alamıyor:** Aciliyet `KIRMIZI`, tanı `akut_mi_suphesi`, tohum `0` → **Senaryoyu çalıştır**.
- Hasta helikopterle HELIPAD'e geliyor; triyaj **SARI 66,6 → KIRMIZI**.
- Haritada üç renkli bacak: ① HELIPAD → ACIL (105 sn), ② ACIL → LABORATUVAR (175 sn + 900 sn troponin), ③ LABORATUVAR → ANJIYO (180 sn).
  Adım adım anlatmak istersen **Bacak** kaydırıcısını 1'e çekip tek tek ilerlet.
- Kaynak kararı: **"Bu hasta kaynak alamadı"**. İlk hamle acil vaka 1 (aciliyet 88). "MAX, 88'lik vakaya ameliyathane vermeyi seçti; değer 88 − 67 = 21. Hastaya yatak verseydi değer 70 − 60 = 10 olurdu. Hasta yine de anjiyoya gidiyor."
- Toplam **1360 sn** → **Gerçek tanıyı göster** → eşleşti ✔.

**Senaryo 2 — dolaşmayan hasta, kaynak alıyor:** Aciliyet `KIRMIZI`, tanı `sepsis_suphesi`, tohum `0`.
- Triyaj **KIRMIZI 84,7**, kırmızı bayrak (düşük tansiyon) var → **tetkik beklenmeden** KESIN.
- Kaynak: **"Bu hasta kaynak aldı: YBU_YATAGI"**. Toplam **255 sn**.
- "İkisi de KIRMIZI. Fark renkte değil, kırmızı bayrakta: sepsiste tansiyon düşük, beklenemez; akut MI'da bayrak yok, önce troponin bakılır."

**Senaryo 3 — arıza:** Senaryo 1'e dön, **Kapalı kenarlar**'dan `ASN_A_K1 – ASN_A_K2 (asansor, 25 sn)` seç → çalıştır.
- İlk bacak 105 → **170 sn**, toplam 1360 → **1425 sn**. "Asansör arızalandı; A* başka yol buldu."

**Yürüyerek gelen hastalar (SARI / YEŞİL), tohum `0`:** ana giriş B bloğunda ve orada bir triyaj masası var.
Hasta önce masada muayene edilir (haritada ana girişin etrafında halka). YEŞİL ise acile hiç uğramadan polikliniğe gider;
SARI/KIRMIZI ise acile sevk edilir (90 sn yürüme).

| Aciliyet | Tanı | Yol | Toplam |
|---|---|---|---|
| SARI | `apandisit_suphesi` | masa → ACIL'e sevk → LABORATUVAR (lokosit, 600 sn) → AMELIYATHANE | 960 sn |
| SARI | `piyelonefrit_suphesi` | masa → ACIL'e sevk → LABORATUVAR (idrar, 600 sn) → ACIL | 1040 sn |
| SARI | `astim_koah_atagi` | masa → ACIL'e sevk, acilde kalır (SpO₂ yeterli, tetkik yok) | 90 sn |
| YEŞİL | `ust_solunum_yolu_enfeksiyonu` | masa → POLIKLINIK, acile uğramaz | 10 sn |

**Rastgele:** Aciliyet rengini seçip tanıyı `rastgele` bırakırsan o renkten rastgele bir tanı gelir. Süre kalırsa tanı `rastgele` + 🎲 **Yeni tohum** ile hocanın göreceği yeni bir vaka.

## Bir şey ters giderse

- Sayfa donarsa: tarayıcıyı yenile (F5); girişleri tekrar seç.
- Uygulama kapanırsa: terminalde `Ctrl+C`, sonra aynı `streamlit run` komutu.
- Rastgele vaka beklenmedik sonuç verirse: yukarıdaki sabit tohumlara dön.

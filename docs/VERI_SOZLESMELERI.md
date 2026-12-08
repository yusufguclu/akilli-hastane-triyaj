# Veri Sözleşmeleri (Modüller Arası Arayüzler)

> Sorumlu: Rol 1 (Proje Koordinatörü & Sistem Mimarı). Durum: **TASLAK v0.7**. Değişiklik önerisi Rol 1'e gelir.
> Yapay zeka asistanlarına: Bu dosya projedeki tüm modüllerin birbirleriyle konuştuğu tek resmi tanımdır.
> Burada olmayan bir alanı kendi başına ekleme; gerekirse öğrenciye "Rol 1'e önerin" de.
>
> ⚠️ Tıbbi eşikler ve tanı kuralları **eğitim amaçlı basitleştirmedir**, gerçek tıbbi karar için kullanılamaz.

## 0. Genel kurallar

1. **Modüller birbirini import etmez.** Herkes yalnızca `src/core/modeller.py` (ortak tipler) ve gerekiyorsa `src/core/graf.py`'yi kullanır.
   Modülleri sırayla bağlayan tek yer `src/pipeline.py`'dir (Rol 1).
2. **İsimlendirme:** Türkçe, **yalnızca ASCII** (`ates`, `nabiz`, `genisletilen_dugum_sayisi`).
   Hocanın slaytlarında İngilizce geçen terimler İngilizce kalır: `open_list`, `closed_list`, `alpha`, `beta`, `centroid`.
3. **Birimler:** Süre/yol maliyeti **saniye**. Sıcaklık °C, nabız atım/dk, tansiyon mmHg, SpO2 %.
4. **Ölçülmemiş değer = `None`.** Özellikle tetkikler (tahlil, görüntüleme) hastaneye gelişte henüz yapılmamıştır (bu, ortamın **kısmi gözlemlenebilir** olmasının somut örneğidir — Modül 1 raporunda kullanılacak).
5. **Algoritma çekirdeğinde hazır kütüphane yok.** Sadece Python standart kütüphanesi (`collections`, `heapq`, `dataclasses`, `math`, `time`, `json`).

## 1. Genel veri akışı

```
Hasta ──► [M5 Bulanık Triyaj] ──► TriyajSonucu
Hasta + TriyajSonucu ──► [M4 Olgu Üretici → Çıkarım Motoru] ──► TaniSonucu
KaynakDurumu + yeni vaka ──► [M3 Minimax / α-β] ──► KaynakKarari
Graf + baslangic + hedef_unite ──► [M2 Arama × 6 algoritma] ──► AramaSonucu (her biri için)
Hepsi ──► SenaryoSonucu ──► GUI
```

## 2. `Hasta` — tüm sistemin ortak girdisi

Hasta dört gruptan oluşur. GUI bu gruplara göre form sekmeleri açar.

### 2.1 Vital bulgular (`VitalBulgular`) — sayısal, hepsi zorunlu

| Alan | Birim | Geçerli aralık | Kullanan |
|---|---|---|---|
| `ates` | °C | 34.0 – 42.0 | M5, M4 |
| `nabiz` | atım/dk | 30 – 200 | M5, M4 |
| `tansiyon_sistolik` | mmHg | 60 – 240 | M5, M4 |
| `tansiyon_diastolik` | mmHg | 30 – 140 | M4 |
| `solunum_sayisi` | /dk | 6 – 50 | M4 |
| `spo2` | % | 70 – 100 | M5, M4 |
| `gks` (Glasgow Koma Skalası) | puan | 3 – 15 | M4 |
| `agri` | puan | 0 – 10 | M5, M4 |

### 2.2 Belirtiler (`Belirtiler`) — evet/hayır veya seçenek

| Alan | Tip / Seçenekler |
|---|---|
| `gogus_agrisi` | `"yok"`, `"baski"`, `"batici"` |
| `agri_yayilimi_sol_kol_cene` | bool |
| `nefes_darligi` | bool |
| `terleme` | bool |
| `bulanti` | bool |
| `kusma` | `"yok"`, `"var"`, `"kanli"` |
| `ishal` | `"yok"`, `"var"`, `"siyah_kanli"` |
| `karin_agrisi_yeri` | `"yok"`, `"sag_alt"`, `"sag_ust"`, `"ust"`, `"yaygin"` |
| `yan_agrisi` (böğür) | bool |
| `idrarda_yanma` | bool |
| `idrarda_kan` | bool |
| `asiri_susama_sik_idrar` | bool |
| `agiz_kurulugu` | bool |
| `halsizlik` | bool |
| `bas_donmesi` | bool |
| `bayilma` | bool |
| `carpinti` | bool |
| `bas_agrisi` | `"yok"`, `"hafif"`, `"siddetli_ani"` |
| `ense_sertligi` | bool |
| `bilinc_bulanikligi` | bool |
| `yuz_asimetrisi` | bool |
| `kol_bacak_guc_kaybi` | bool |
| `konusma_bozuklugu` | bool |
| `oksuruk` | `"yok"`, `"kuru"`, `"balgamli"` |
| `bogaz_agrisi` | bool |
| `burun_akintisi` | bool |
| `kas_eklem_agrisi` | bool |
| `hirilti` | bool |
| `dokuntu_kasinti` | bool |
| `dudak_dil_sismesi` | bool |
| `travma` | `"yok"`, `"hafif"`, `"ciddi"` |
| `aktif_kanama` | bool |
| `tek_bacakta_sislik` | bool |
| `belirti_baslangici_saat` | int — belirtiler kaç saat önce başladı (ör. inmede 4.5 saat penceresi önemli) |

### 2.3 Öykü (`Oyku`) — bool

`diyabet`, `hipertansiyon`, `kalp_hastaligi`, `astim_koah`, `bobrek_hastaligi`, `sigara`, `gebelik`, `bilinen_alerji`, `yakin_zamanda_ameliyat_veya_hareketsizlik`, `kan_sulandirici_kullanimi`

### 2.4 Tetkikler (`Tetkikler`) — **yapılmadıysa `None`**

Tetkik sonuçları hastaneye gelişte genellikle bilinmez; hasta ilgili üniteye gidince "açılır" (bkz. Bölüm 8).

| Alan | Tip / Birim | Yapıldığı ünite | Süre (sn, taslak) |
|---|---|---|---|
| `troponin` | ng/mL | `LABORATUVAR` | 900 |
| `d_dimer` | µg/mL | `LABORATUVAR` | 900 |
| `lokosit` (WBC) | ×10³/µL | `LABORATUVAR` | 600 |
| `crp` | mg/L | `LABORATUVAR` | 600 |
| `laktat` | mmol/L | `LABORATUVAR` | 300 |
| `kan_sekeri` | mg/dL | `ACIL` (parmak ucu) | 60 |
| `hemoglobin` | g/dL | `LABORATUVAR` | 600 |
| `idrar_tahlili` | `"normal"`, `"enfeksiyon"`, `"kan"`, `"keton"` | `LABORATUVAR` | 600 |
| `ekg` | `"normal"`, `"st_yukselmesi"`, `"aritmi"` | `ACIL` | 120 |
| `bt_beyin` | `"normal"`, `"kanama"`, `"iskemi"` | `RADYOLOJI` | 900 |
| `bt_anjiyo_toraks` | `"normal"`, `"emboli"` | `RADYOLOJI` | 1200 |
| `akciger_grafisi` | `"normal"`, `"infiltrasyon"` | `RADYOLOJI` | 600 |
| `usg_batin` | `"normal"`, `"apandisit"`, `"tas"`, `"safra_kesesi"` | `RADYOLOJI` | 900 |

### 2.5 Kimlik ve konum

`id` (int), `yas` (int, 0–110), `cinsiyet` (`"K"`/`"E"`), `giris_noktasi` (graf düğüm kimliği: `AMBULANS_RAMPASI`, `ANA_GIRIS`, `HELIPAD`).

## 3. M5 — Bulanık Triyaj

**Girdi değişkenleri (5):** `ates`, `nabiz`, `spo2`, `tansiyon_sistolik`, `agri`.
(Daha fazlası kural sayısını patlatır: 5 giriş × 3 terim = 243 kombinasyon; ~20–30 anlamlı kural yazılır.)

**Çıktı:** `aciliyet` ∈ [0, 100] (centroid ile).

`TriyajSonucu`:

| Alan | Açıklama |
|---|---|
| `aciliyet` | float, 0–100 |
| `renk` | `"YESIL"` (< 40), `"SARI"` (40–70), `"KIRMIZI"` (≥ 70) — Türkiye acil servis renk kodu mantığı |
| `uyelik_dereceleri` | `{"ates": {"normal": 0.2, "hafif": 0.8, "yuksek": 0.0}, ...}` |
| `kural_gucleri` | `[{"kural": "R3", "guc": 0.6}, ...]` — min ile bulunan ateşleme gücü |
| `birlesik_cikis` | çıkış kümesinin örnek noktaları (GUI grafiği için) |

## 4. M4 — Kural Tabanlı Tanı ve Açıklama

### 4.1 Katmanlı zincirleme (sistemin "birçok değeri birleştirip tanı koyması")

İleri zincirleme her turda yeni olgu üretir, yeni olgular bir sonraki katmandaki kuralları tetikler.
Bu sayede Modus Ponens **zincir halinde** birden çok kez işler ve açıklama modülü bunu adım adım gösterir.

| Katman | Ne yapar | Örnek |
|---|---|---|
| **K0 – Olgu üretici** | Sayıyı/seçimi sembolik olguya çevirir | `ates = 38.7` → `ates_yuksek` (38.7 > 38.0) |
| **K1 – Klinik bulgu** | Olguları birleştirip ara bulgu üretir | `ates_yuksek` ∧ `nabiz_yuksek` ∧ `solunum_yuksek` → `sirs_pozitif` |
| **K2 – Ön tanı** | Ara bulgulardan şüpheli tanı | `sirs_pozitif` ∧ `hipotansiyon` ∧ `laktat_yuksek` → `sepsis_suphesi` |
| **K3 – Karar** | Tanı + aciliyet → ünite, kaynak, renk | `sepsis_suphesi` → hedef `YBU`, kaynak `YBU_YATAGI`, renk `KIRMIZI` |

Olgu üretimindeki eşikler bilgi tabanında kuralların yanında durur (Rol 7) ve açıklamada görünür:
`"ates 38.7 > 38.0 → ates_yuksek"`.

### 4.2 Hedeflenen ön tanılar (taslak — Rol 7 kesinleştirir)

| Ön tanı | Dayandığı başlıca bulgular | Hedef ünite | Gereken kaynak |
|---|---|---|---|
| `akut_mi_suphesi` (kalp krizi) | baskı tarzı göğüs ağrısı, kol/çeneye yayılım, terleme, troponin yüksek, risk öyküsü | `ANJIYO` | `YBU_YATAGI` |
| `inme_suphesi` | yüz asimetrisi, güç kaybı, konuşma bozukluğu (FAST) | `RADYOLOJI` (BT) | `YBU_YATAGI` |
| `sepsis_suphesi` | SIRS / qSOFA ölçütleri, laktat | `YBU` | `YBU_YATAGI` |
| `pulmoner_emboli_suphesi` | ani nefes darlığı, tek bacakta şişlik, hareketsizlik, D-dimer | `RADYOLOJI` | `YBU_YATAGI` |
| `apandisit_suphesi` | sağ alt karın ağrısı, ateş, lökosit yüksek | `AMELIYATHANE` | `AMELIYATHANE` + `CERRAHI_EKIP` |
| `hemorajik_sok_suphesi` | ciddi travma, aktif kanama, şok indeksi (nabız/sistolik) > 1 | `AMELIYATHANE` | `AMELIYATHANE` + `CERRAHI_EKIP` |
| `menenjit_suphesi` | ateş, ense sertliği, şiddetli baş ağrısı, bilinç bulanıklığı | `RADYOLOJI` | `YBU_YATAGI` |
| `anafilaksi_suphesi` | alerji öyküsü, döküntü, dudak/dil şişmesi, hipotansiyon | `ACIL` | — |
| `astim_koah_atagi` | öykü, hırıltı, nefes darlığı, SpO2 düşük | `ACIL` | — |
| `pnomoni_suphesi` | ateş, balgamlı öksürük, CRP yüksek | `RADYOLOJI` | — |
| `hipoglisemi` | kan şekeri < 70, bilinç bulanıklığı, terleme | `ACIL` | — |
| `diyabetik_ketoasidoz_suphesi` | diyabet öyküsü, kan şekeri > 250, aşırı susama, kusma, idrarda keton | `YBU` | `YBU_YATAGI` |
| `subaraknoid_kanama_suphesi` | ani ve şiddetli baş ağrısı, bulantı/kusma, bilinç bulanıklığı | `RADYOLOJI` (BT) | `YBU_YATAGI` |
| `gis_kanama_suphesi` (mide-bağırsak kanaması) | kanlı kusma veya siyah dışkı, hemoglobin düşük, kan sulandırıcı | `YBU` | `YBU_YATAGI` |
| `aritmi_suphesi` | çarpıntı, bayılma, nabız > 150 veya < 40, EKG'de aritmi | `ANJIYO` | `YBU_YATAGI` |
| `bobrek_tasi_suphesi` | yan ağrısı, idrarda kan, bulantı | `RADYOLOJI` (USG) | — |
| `piyelonefrit_suphesi` (böbrek enfeksiyonu) | ateş, yan ağrısı, idrarda yanma, idrar tahlilinde enfeksiyon | `ACIL` | — |
| `safra_kesesi_iltihabi_suphesi` | sağ üst karın ağrısı, ateş, bulantı | `RADYOLOJI` (USG) | `AMELIYATHANE` + `CERRAHI_EKIP` |
| `gastroenterit_dehidratasyon` | kusma, ishal, ağız kuruluğu, halsizlik, taşikardi | `ACIL` (serum) | — |
| `ust_solunum_yolu_enfeksiyonu` | boğaz ağrısı, burun akıntısı, kas ağrısı, hafif ateş | `POLIKLINIK` | — |
| `basit_enfeksiyon` | hafif ateş, kırmızı bayrak bulgu yok | `POLIKLINIK` | — |

Toplam **21 ön tanı**. Rol 7 bu listeden kural yazarken her tanı için en az bir "kırmızı bayrak"
(hemen müdahale gerektiren) ve bir "ayırt edici tetkik" belirler.

### 4.3 Çakışma çözümü (PDF zorunlu)

Aynı turda birden fazla kural tetiklenirse sırayla uygulanacak stratejiler:
1. **Öncelik (salience):** Her kuralın öncelik puanı vardır; hayati tehdit kuralları yüksek.
2. **Özgüllük (specificity):** Daha çok koşulu olan kural önce.
3. **Kural sırası:** Eşitlikte bilgi tabanındaki sıra.

Örnek çakışma: Bulanık triyaj `SARI` derken `inme_suphesi` kuralı `KIRMIZI` der → yüksek öncelikli kural kazanır ve açıklamada "neden yükseltildi" yazar.

### 4.4 `TaniSonucu`

| Alan | Açıklama |
|---|---|
| `on_tanilar` | `["akut_mi_suphesi", ...]` (öncelik sırasıyla) |
| `hedef_unite` | Graf düğüm kimliği (Rol 2 ile aynı) |
| `gereken_kaynak` | `["YBU_YATAGI"]`, `["AMELIYATHANE", "CERRAHI_EKIP"]` veya `[]` |
| `son_renk` | Bulanık renk + kural düzeltmesi sonrası nihai renk |
| `turetilen_olgular` | Çalışma alanındaki tüm olgular |
| `aciklama` | Adım listesi: `{"adim": 3, "kural": "K2-07", "kullanilan_olgular": [...], "uretilen": "sepsis_suphesi", "metin": "..."}` |
| `durum` | `"KESIN"` (karar verildi) veya `"TETKIK_GEREKLI"` (önce tetkik yapılmalı) |
| `istenen_tetkikler` | Geri zincirleme ile bulunan eksik tetkikler: `[{"tetkik": "troponin", "unite": "LABORATUVAR", "neden": "akut_mi_suphesi'ni doğrulamak için"}]` |

### 4.5 İki çıkarım yönü birlikte (PDF'te "veya" deniyor — ikisini de anlamlı kullanıyoruz)

- **İleri zincirleme (veriden sonuca):** Eldeki bulgulardan hangi ön tanıların şüpheli olduğunu bulur.
- **Geri zincirleme (hedeften veriye):** Şüpheli bir tanıyı hipotez alır, "bunu kanıtlamak için hangi olgu gerekli?" diye geriye gider.
  Gereken olgu bir tetkik sonucuysa ve henüz yapılmadıysa → `istenen_tetkikler`'e eklenir.
  (Hocanın Hafta 7 slaytındaki "Bu hasta kalp krizi riski altında mı?" örneğinin aynısı.)

## 5. M3 — Kaynak Paylaşımı (Minimax / α-β)

**Oyuncular:** MAX = Acil Triyaj Masası, MIN = Planlı Operasyon Yönetimi (sıfır toplamlı).

`KaynakDurumu` (girdi):

| Alan | Açıklama |
|---|---|
| `bos_ybu_yatagi`, `bos_ameliyathane`, `musait_cerrahi_ekip` | int |
| `acil_vakalar` | `[{"id": 7, "aciliyet": 82.5, "gereken_kaynak": [...]}, ...]` |
| `planli_operasyonlar` | `[{"id": "P3", "oncelik": 60, "gereken_kaynak": [...]}, ...]` |

`KaynakKarari` (çıktı):

| Alan | Açıklama |
|---|---|
| `atamalar` | Hangi kaynak hangi vakaya |
| `en_iyi_hamle`, `minimax_degeri` | |
| `istatistik` | `minimax_dugum_sayisi`, `alfabeta_dugum_sayisi`, `budanan_dugum_sayisi`, `tasarruf_yuzdesi`, `derinlik_siniri` |

Oyunun hamle kuralları ve statik değerlendirme fonksiyonu Rol 5 & 6 tasarımında netleşecek.

## 6. M2 — Arama

Girdi: `Graf`, `baslangic`, `hedef`, `algoritma` (`"BFS"`, `"DFS"`/`"IDS"`, `"UCS"`, `"GREEDY"`, `"ASTAR"`), `sezgisel` (`"MANHATTAN"`, `"SLD"`).

`AramaSonucu` (**altı algoritmanın hepsi — BFS, DFS, IDS, UCS, Greedy, A* — aynı tipi döndürür**):

| Alan | Açıklama |
|---|---|
| `algoritma`, `sezgisel` | |
| `bulundu` | bool |
| `yol` | `["AMBULANS_RAMPASI", ..., "AMELIYATHANE"]` |
| `maliyet` | saniye |
| `genisletilen_dugum_sayisi` | hedef dahil (hocanın saydığı gibi) |
| `sure_ms` | işlem süresi |
| `adimlar` | Her genişletmede bir `AramaAdimi(genisletilen, open_list, closed_list)` — GUI slayttaki tabloyu buradan çizer |

- `open_list` elemanları `ListeElemani(dugum, g, h, f, ata)`: UCS'de slayttaki `A(1)` → `g=1, f=1`; A*'da `A 3 + 10.4 = 13.4` → `g=3, h=10.4, f=13.4`. Bilgisiz aramada `h`, `f` boş kalabilir.
- `closed_list` elemanları sadece düğüm kimlikleridir.
- **Başlangıç = hedef** (ör. `ACIL`'deyken `ACIL`'de yapılan EKG istenirse): `bulundu=True`, `yol=[baslangic]`, `maliyet=0`, `genisletilen_dugum_sayisi=1`. Pipeline bu bacağı yolculukta "yerinde" olarak gösterir.

## 7. `SenaryoSonucu` — pipeline çıktısı (GUI bunu gösterir)

GUI'nin çağırdığı tek giriş noktası:

```python
hasta_yolculugu(hasta, gizli_tetkikler=None, gercek_tani=None,
                hastane=None, kapali_kenarlar=None) -> SenaryoSonucu
```

| Parametre | Açıklama |
|---|---|
| `hasta` | `Hasta` (senaryo üretecinden veya GUI formundan) |
| `gizli_tetkikler`, `gercek_tani` | `senaryo_uret()`'in ikinci ve üçüncü çıktısı; GUI formunda `None` (o zaman `tani_dogru_mu = None`) |
| `hastane` | Yeni hasta gelmeden önceki `KaynakDurumu`; `None` ise `hastane_durumu_uret()` |
| `kapali_kenarlar` | `[(dugum_a, dugum_b), ...]` — dinamik ortam senaryosu |

```python
hasta, gizli, gercek = senaryo_uret(tohum=7)
sonuc = hasta_yolculugu(hasta, gizli, gercek, hastane_durumu_uret(tohum=7))
```

| Alan | Açıklama |
|---|---|
| `hasta` | Sistemin gördüğü hasta (tetkikler yapıldıkça dolar) |
| `triyaj` | TriyajSonucu |
| `tani_gecmisi` | Her çıkarım turunun TaniSonucu'su (ilk tur, tetkik sonrası tur, ...) |
| `kaynak_karari` | KaynakKarari (kaynak gerekiyorsa) |
| `yolculuk` | Bacak listesi: `[{"nereden", "nereye", "amac", "arama": AramaSonucu (A*), "bekleme_sn"}]`. Altı algoritmanın karşılaştırması GUI'deki Arama Laboratuvarı sayfasında yapılır |
| `toplam_sure_sn` | Tüm yol + bekleme süreleri |
| `kapali_kenarlar` | Dinamik ortam senaryosu için |
| `gercek_tani` | Senaryo üretecinin gizli tuttuğu doğru tanı (değerlendirme için) |
| `tani_dogru_mu` | Sistemin son tanısı gerçek tanıyla eşleşti mi (PEAS başarım ölçütü) |

## 8. Hasta yolculuğu — çok adımlı senaryo (Acil Müdahale Koordinatörü, Rol 1 / pipeline)

Sistem tanıyı her zaman ilk anda koymaz. Belirsizse önce **tetkiğe gönderir**, sonuç gelince karar verir.
Bu, Hafta 2'deki **hedef tabanlı ajan** davranışıdır ve hastaneyi gerçekten bir "yolculuk" olarak modeller.

```
1. GİRİŞ (AMBULANS_RAMPASI / ANA_GIRIS / HELIPAD)
      │  AMBULANS_RAMPASI / HELIPAD → M2: ACIL'e rota;  ANA_GIRIS → girişteki triyaj masasında kalır
      ▼
2. TRİYAJ (ACIL ya da ANA_GIRIS masası)
      M5: aciliyet + renk      M4: ileri zincirleme → şüpheli tanılar
      ANA_GIRIS'te son renk YESIL değilse → M2: ACIL'e sevk (bacak amacı "acil servise sevk"); YESIL → acile uğramaz
      │
      ├── (a) KIRMIZI + hayati tehdit (ör. hemorajik şok) → M4 durum = KESIN döndürür, tetkik BEKLENMEZ → doğrudan 5'e
      ├── (b) durum = TETKIK_GEREKLI → geri zincirleme hangi tetkik? → 3'e
      └── (c) durum = KESIN → 5'e
      ▼
3. TETKİK ÜNİTESİ (LABORATUVAR / RADYOLOJI)
      M2: ACIL'den tetkik ünitesine rota. O ünitedeki tüm eksik tetkikler aynı turda yapılır;
      bekleme = en uzun tetkik süresi
      Senaryodaki GİZLİ tetkik değerleri bu anda "açılır" (algılama eylemi → kısmi gözlemlenebilirlik)
      ▼
4. YENİDEN ÇIKARIM (M4) — yeni olgularla tanı kesinleşir (en fazla 2 tetkik turu)
      ▼
5. KAYNAK (gerekiyorsa) — M3: Acil vs Planlı operasyon oyunu → kaynak ataması
      Oyuna giden aciliyet: kural tabanı rengi yükselttiyse en az o rengin eşiği (KIRMIZI → 70)
      ▼
6. SON ÜNİTE / DOKTOR — M2: bulunduğu yerden hedef üniteye rota (ANJIYO, YBU, AMELIYATHANE, ACIL, POLIKLINIK ...)
```

**Senaryo üreteci** (Rol 10 + Rol 1): Rastgele bir "gerçek tanı" seçer, o tanıya uygun bulgular ve
tetkik sonuçları üretir (biraz gürültüyle). Sistem yalnızca giriş bulgularını görür; tetkik sonuçlarını
ancak hasta ilgili üniteye gidince öğrenir. Sonunda sistemin tanısı gerçek tanıyla karşılaştırılır.

## Değişiklik geçmişi

- v0.7 (2026-12-09): Ana girişte triyaj masası (`TRIYAJ_MASASI_OLAN_GIRISLER`). İlk bacak ANA_GIRIS → ANA_GIRIS
  (yürüme yok); SARI/KIRMIZI hasta ACIL'e sevk edilir, YESIL hasta doğrudan hedefe gider. ANA_GIRIS B bloğuna taşındı.
- v0.6 (2026-12-08): `hasta_yolculugu` tamamlandı (A* + SLD). Tanı yoksa YESIL → `POLIKLINIK`, diğerleri `ACIL`.
  `KaynakKarari.atamalar` oyunun sonuna kadarki tüm atamalar; `kaynak_karari = None` kaynak gerekmedi demektir.
- v0.5 (2026-12-07): Pipeline giriş noktası adlandırıldı: `hasta_yolculugu(...) -> SenaryoSonucu` (Bölüm 7).
  Şimdilik geçici gövde; A* (Rol 4) gelince akış doldurulacak, imza değişmeyecek.
- v0.4 (2026-12-03): `YolculukBacagi.aramalar` → `arama` (hasta yalnızca A* ile taşınır; 6 algoritmanın karşılaştırması GUI'de),
  `TETKIK_SECENEKLERI` sabiti, senaryo üreteci (`senaryo_uret`, `hastane_durumu_uret`), tetkik turu kuralı,
  oyuna giden aciliyetin kural rengine göre yükseltilmesi, hayati tehdit kararının M4'te verilmesi.
- v0.3 (2026-11-28): Belirtiler genişletildi (bulantı, kusma, ishal, idrar, çarpıntı, bayılma ...), Tahliller → Tetkikler (görüntüleme + EKG + süreler),
  21 ön tanı, çok adımlı hasta yolculuğu (tetkik → yeniden çıkarım → son ünite), ileri + geri zincirleme birlikte, gizli gerçek tanı.
- v0.2 (2026-11-28): Hasta modeli genişletildi (vital, belirti, öykü, tahlil grupları), katmanlı zincirleme, ön tanı tablosu, `ANJIYO` ünitesi eklendi.
- v0.1 (2026-11-28): İlk taslak.

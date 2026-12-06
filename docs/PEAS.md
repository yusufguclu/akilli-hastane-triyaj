
# Ajan Mimarisi ve PEAS Analizi

## 1. PEAS Analizi

### Acil Mudahale Koordinatoru

| Bilesen | Aciklama |
|---|---|
| P - Basarim | Mudahale suresini azaltmak, dogru uniteye sevk ve kaynaklarin verimli kullanilmasi |
| E - Ortam | Hastane, hastalar, acil servis, ameliyathane ve yogun bakim |
| A - Tepki Vericiler | Hasta yonlendirme, kaynak atama ve tetkik isteme |
| S - Algilayicilar | Hasta bilgileri, triyaj sonuclari, tetkikler ve kaynak durumlari |

### Otonom Sedye ve Ilac Robotu

| Bilesen | Aciklama |
|---|---|
| P - Basarim | Toplam yol maliyetini ve ulasim suresini azaltmak |
| E - Ortam | Hastane katlari, bloklar, koridorlar, asansorler ve merdivenler |
| A - Tepki Vericiler | Hareket etme, durma, yon degistirme ve kat degistirme |
| S - Algilayicilar | Konum bilgisi, aktif yollar ve hedef unite bilgisi |

### Triyaj ve Teshis Ajani

| Bilesen | Aciklama |
|---|---|
| P - Basarim | Dogru aciliyet derecesi, on tani ve hedef unite belirleme |
| E - Ortam | Hastalar, acil servis ve tetkik uniteleri |
| A - Tepki Vericiler | Triyaj rengi belirleme, on tani uretme ve tetkik onerme |
| S - Algilayicilar | Ates, nabiz, tansiyon, SpO2, agri, belirtiler ve tetkik sonuclari |

## 2. Ortam Karakterizasyonu

| Ortam ozelligi | Siniflandirma | Gerekce |
|---|---|---|
| Gozlemlenebilirlik | Kismi gozlemlenebilir | Hastanin tum tetkik sonuclari baslangicta bilinmemektedir. |
| Belirlilik | Stokastik | Hasta bulgulari ve hastane kosullari belirsizlik icerebilir. |
| Karar yapisi | Ardisik | Verilen her karar sonraki karar ve hareketleri etkiler. |
| Degiskenlik | Dinamik | Asansor arizalari, kapali yollar ve kaynak durumlari degisebilir. |
| Durum yapisi | Ayrik ve surekli | Graf dugumleri ayrik, hasta olcumleri surekli degerlerdir. |
| Ajan sayisi | Coklu ajan | Koordinator, robot ve triyaj ajanlari birlikte calisir. |

Sabit bir graf uzerindeki robot navigasyonu deterministik ve ayrik
olarak modellenir. Hastane sisteminin geneli ise belirsizlik ve
degisen kosullar icerir.

## 3. Durum Uzayi Modeli

Hastane yerleskesi G = (V, E) grafi ile modellenmistir.

- V: Hastanedeki 35 dugum.
- E: Dugumler arasindaki cift yonlu baglantilar.
- Kenar maliyeti: Gecis suresi (saniye).
- Aktiflik: Bir baglantinin kullanilabilirlik durumu.

Graf; hastane unitelerini, koridorlari, asansorleri, merdivenleri
ve bloklar arasi kopruyu icerir.

Alternatif yollar ve farkli kenar maliyetleri sayesinde arama
algoritmalarinin performanslari karsilastirilabilir.

## 4. Problem Formulasyonu

| Bilesen | Aciklama |
|---|---|
| Baslangic durumu | Hastanin veya robotun bulundugu dugum |
| Durum uzayi | Hastanedeki tum dugumler |
| ArdiI fonksiyonu S(x) | komsular(x) ile bulunan aktif komsu dugumler |
| Amac testi | Mevcut dugumun hedef uniteye esit olmasi |
| Yol maliyeti | Gecilen kenarlarin maliyetlerinin toplami |

Ornek senaryo:

- Baslangic: AMBULANS_RAMPASI
- Hedef: AMELIYATHANE
- Amac: Aktif yollar uzerinden hedefe ulasmak.
- Optimizasyon hedefi: Toplam yol maliyetini en aza indirmek.

## 5. Basarim Olcutleri

- Toplam yol maliyeti
- Arama algoritmasinin calisma suresi
- Genisletilen dugum sayisi
- Hedef uniteye ulasma basarisi
- Dogru tani ve yonlendirme orani

## 6. Dinamik Ortam

Graf uzerindeki baglantilar kenar_kapat() ve kenar_ac()
fonksiyonlari ile kontrol edilir.

Bir asansor arizalandiginda ilgili kenarlar kapatilir.
Arama algoritmalari yalnizca aktif kenarlari kullanarak
alternatif rota hesaplayabilir.

Bu sistem egitim amacli bir simulasyondur.
Gercek tibbi karar vermek icin kullanilamaz.

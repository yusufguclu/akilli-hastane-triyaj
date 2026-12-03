# Rol 5 — Rekabetçi Arama & Minimax

> Asistana: Kodu ISE 315 slayt notasyonuyla, sade ve az yorumla yaz; açıklamayı öğrenciye sohbette yap, öğrenci her satırı savunacak. Bkz. `PROJE_REHBERI.md`.

## 1. Görevin özeti

| Sorumluluk | Teslim | Puan |
|---|---|---|
| Kaynak paylaşım oyununun tanımı (durum, hamle, bitiş, fayda) | `src/adversarial/oyun.py` | Modül 3 (20 puan, Rol 6 ile ortak) |
| Derinlik sınırlı Minimax | `src/adversarial/minimax.py` | |
| Slayt testi | `tests/test_minimax.py` | |

İlgili slaytlar: **Hafta 6** (rekabetçi arama, oyun türleri, Minimax, tic-tac-toe, özellikler).

## 2. Oyun tasarımı (önerilen — Rol 6 ile birlikte kesinleştirin)

Hocanın Hafta 6 slayt 12'deki dört bileşen:

| Bileşen | Bizim oyunda |
|---|---|
| **Oyuncular** | MAX = Acil Triyaj Masası, MIN = Planlı Operasyon Yönetimi |
| **Başlangıç durumu** | `KaynakDurumu`: boş YBÜ yatağı / ameliyathane / cerrahi ekip sayıları + bekleyen acil vakalar (aciliyetleriyle) + planlı operasyonlar (öncelikleriyle). MAX başlar |
| **Operatörler (hamleler)** | Sırası gelen taraf, kendi bekleyen vakalarından **birini** seçer ve onun gerektirdiği kaynakların hepsi boşsa bu kaynakları ona ayırır. Ya da **PAS** geçer |
| **Sonlanma testi** | Hiçbir taraf atama yapamıyor (kaynak bitti / vaka kalmadı) veya iki taraf art arda pas geçti |
| **Fayda fonksiyonu** | Σ(MAX'ın atanan vakalarının aciliyeti) − Σ(MIN'in atanan operasyonlarının önceliği) → **sıfır toplamlı** |

- Derinlik sınırı 4–6 (Rol 6'nın statik değerlendirme fonksiyonu sınırda devreye girer).
- Ağaç, iki algoritmayı karşılaştırmaya yetecek büyüklükte olmalı (örnek senaryo: 3 kaynak türü, 4 acil vaka, 3 planlı operasyon).

## 3. Arayüz

```python
# oyun.py
baslangic_durumu(kaynak_durumu) -> OyunDurumu
hamleler(durum) -> list            # sırası gelen oyuncunun yapabileceği hamleler
uygula(durum, hamle) -> OyunDurumu  # yeni durum (eski durumu değiştirmez)
bitti_mi(durum) -> bool
fayda(durum) -> float

# minimax.py
minimax(durum, derinlik, max_mi, degerlendir, sayac) -> float
en_iyi_hamle_minimax(durum, derinlik_siniri, degerlendir) -> (hamle, deger, ziyaret_edilen_dugum_sayisi)
```

`sayac` ziyaret edilen düğümleri sayar → Rol 6'nın α-β sayısıyla karşılaştırılır.

## 4. Slayt testi

Genel bir ağaç (iç içe liste) üzerinde Minimax: MAX kök, üç MIN çocuk, yapraklar `[[3, 12, 8], [2, 4, 6], [14, 5, 2]]` → beklenen değer **3**, 9 yaprak ziyaret edilir.
Hafta 6 slayt 19'daki ağaç da test olarak eklenmeli (slayt görselinden değerleri çıkarın).

## 5. Savunmada sorulabilecek sorular

- Problemimiz neden sıfır toplamlı? Gerçek hayatta tam sıfır toplamlı mı, varsayımımız ne?
- Minimax neden derinlik öncelikli? Zaman ve bellek karmaşıklığı nedir? (O(b^m), O(bm))
- Derinlik sınırı olmasaydı ne olurdu? Sınırda ne kullanılıyor?
- MIN oyuncusunun da optimal oynadığı varsayımı neden önemli?
- Bir durumdaki dallanma faktörü (b) nedir? Ağaç kaç düğüm?

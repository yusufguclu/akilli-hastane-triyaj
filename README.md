# Akıllı Hastane ve Otonom Acil Müdahale Sistemi (Smart Hospital & Triage AI)

ISE 315 Yapay Zekaya Giriş — Dönem Projesi

Hastaneye gelen bir hastayı bulanık mantıkla triyaj eden, kural tabanlı çıkarımla ön tanı koyan (gerekirse önce
tetkiğe gönderen), kıt kaynakları Minimax/α-β ile paylaştıran ve hastane içinde en uygun rotayı arama
algoritmalarıyla bulan uçtan uca bir yapay zeka sistemi.

| Modül | Konu | Yöntemler |
|---|---|---|
| M1 | Ajan mimarisi | PEAS, ortam karakterizasyonu |
| M2 | Navigasyon | BFS, DFS, IDS, UCS, Greedy Best-First, A* (Manhattan & SLD) |
| M3 | Kaynak paylaşımı | Minimax, α-β budama, statik değerlendirme |
| M4 | Tıbbi karar destek | İleri & geri zincirleme, çakışma çözümü, açıklama modülü |
| M5 | Bulanık triyaj | Üçgen/yamuk üyelik, Mamdani min-max, centroid |

## Ekip

| No | Rol | Ad Soyad | Öğrenci No |
|---|---|---|---|
| 1 | Proje Koordinatörü & Sistem Mimarı |Muhammed Yusuf Güclü |B241200058 |
| 2 | Ajan & Durum Uzayı Modelleme Uzmanı |Nurefşan Aydın |b241200014|
| 3 | Bilgisiz Arama Algoritmaları Sorumlusu |Enis Kinay |B241200028|
| 4 | Bilgili Arama Algoritmaları Sorumlusu |Canan Bayrakdar | b241200070|
| 5 | Rekabetçi Arama & Minimax Sorumlusu |Natnael Nıgussu Tılahun|b231200574 |
| 6 | α-β Budama & Analiz Sorumlusu |İsmail Alpak|b241200062|
| 7 | Mantıksal Bilgi Tabanı Mühendisi |Hasan Basri Alkan|B231200011|
| 8 | Çıkarım Motoru & Açıklama Modülü Sorumlusu |Alperen | B241200050|
| 9 | Bulanık Denetim & Matematiksel Modelleme |Faik Çelik |B241200054 |
| 10 | Arayüz (GUI) & Entegrasyon / Test Sorumlusu | Elif Nisa Tosun | B241200044 |

## Kurulum (Windows, PowerShell)

Python 3.13 gerekir: <https://www.python.org/downloads/> (kurulumda "Add python.exe to PATH" işaretlenmeli).

```powershell
git clone <REPO_ADRESI>
cd <REPO_KLASORU>
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

## Çalıştırma

```powershell
# Testler
.venv\Scripts\python -m pytest

# Arayüz (hazır olduğunda)
.venv\Scripts\python -m streamlit run src/gui/app.py
```

## Klasör yapısı

```
src/core/         ortak veri tipleri (modeller.py) ve hastane grafı (graf.py)
src/search/       M2 — arama algoritmaları
src/adversarial/  M3 — kaynak paylaşım oyunu, minimax, alfa-beta
src/logic/        M4 — olgu üretici, çıkarım motoru, açıklama
src/fuzzy/        M5 — bulanık triyaj
src/gui/          arayüz
src/pipeline.py   hasta yolculuğu (modülleri birbirine bağlar)
data/             hastane haritası, kural tabanı
tests/            testler (hocanın slayt örnekleriyle)
docs/             veri sözleşmeleri, rol notları, git rehberi
```

Ekip çalışma kuralları için: [PROJE_REHBERI.md](PROJE_REHBERI.md)

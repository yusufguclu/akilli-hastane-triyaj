"""
Ortak veri tipleri (modüller arası sözleşme).

Bu dosya projedeki tüm modüllerin birbirine veri aktarırken kullandığı tipleri tanımlar.
Açıklamalar ve gerekçeler için: docs/VERI_SOZLESMELERI.md

Kurallar:
- Modüller birbirini import etmez; sadece bu dosyayı (ve core/graf.py'yi) kullanır.
- Ölçülmemiş / yapılmamış değer = None.
- Süre ve yol maliyeti birimi: saniye.

Sorumlu: Rol 1. Bu dosyada değişiklik gerekiyorsa Rol 1'e önerin.
"""

from dataclasses import dataclass, field, fields


# ---------------------------------------------------------------------------
# Sabitler (her modülün aynı isimleri kullanması için)
# ---------------------------------------------------------------------------

# Hastane haritasındaki hedef üniteler (Rol 2'nin graf düğüm kimlikleriyle aynı olmalı)
UNITELER = [
    "ACIL", "AMELIYATHANE", "YBU", "RADYOLOJI", "LABORATUVAR",
    "POLIKLINIK", "ECZANE", "ANJIYO",
]

# Hastanın hastaneye girebileceği noktalar
GIRIS_NOKTALARI = ["AMBULANS_RAMPASI", "ANA_GIRIS", "HELIPAD"]

# Minimax oyununda paylaşılan kıt kaynaklar
KAYNAK_TURLERI = ["YBU_YATAGI", "AMELIYATHANE", "CERRAHI_EKIP"]

# Türkiye acil servis renk kodu mantığı
RENKLER = ["YESIL", "SARI", "KIRMIZI"]

# Aciliyet (0-100) -> renk eşikleri: < 40 YESIL, 40-70 SARI, >= 70 KIRMIZI
SARI_ESIGI = 40.0
KIRMIZI_ESIGI = 70.0

# Kural tabanının tanı durumu
DURUM_KESIN = "KESIN"
DURUM_TETKIK_GEREKLI = "TETKIK_GEREKLI"

# Vital bulguların geçerli aralıkları (GUI formu ve doğrulama için)
VITAL_ARALIKLARI = {
    "ates": (34.0, 42.0),
    "nabiz": (30, 200),
    "tansiyon_sistolik": (60, 240),
    "tansiyon_diastolik": (30, 140),
    "solunum_sayisi": (6, 50),
    "spo2": (70, 100),
    "gks": (3, 15),
    "agri": (0, 10),
}

# Seçenekli belirtilerin alabileceği değerler (ilk değer varsayılandır)
BELIRTI_SECENEKLERI = {
    "gogus_agrisi": ["yok", "baski", "batici"],
    "kusma": ["yok", "var", "kanli"],
    "ishal": ["yok", "var", "siyah_kanli"],
    "karin_agrisi_yeri": ["yok", "sag_alt", "sag_ust", "ust", "yaygin"],
    "bas_agrisi": ["yok", "hafif", "siddetli_ani"],
    "oksuruk": ["yok", "kuru", "balgamli"],
    "travma": ["yok", "hafif", "ciddi"],
}

# Her tetkiğin yapıldığı ünite ve süresi (saniye). Tetkikler sınıfındaki alanlarla birebir aynı olmalı.
TETKIK_BILGISI = {
    "troponin":         {"unite": "LABORATUVAR", "sure_sn": 900},
    "d_dimer":          {"unite": "LABORATUVAR", "sure_sn": 900},
    "lokosit":          {"unite": "LABORATUVAR", "sure_sn": 600},
    "crp":              {"unite": "LABORATUVAR", "sure_sn": 600},
    "laktat":           {"unite": "LABORATUVAR", "sure_sn": 300},
    "kan_sekeri":       {"unite": "ACIL",        "sure_sn": 60},
    "hemoglobin":       {"unite": "LABORATUVAR", "sure_sn": 600},
    "idrar_tahlili":    {"unite": "LABORATUVAR", "sure_sn": 600},
    "ekg":              {"unite": "ACIL",        "sure_sn": 120},
    "bt_beyin":         {"unite": "RADYOLOJI",   "sure_sn": 900},
    "bt_anjiyo_toraks": {"unite": "RADYOLOJI",   "sure_sn": 1200},
    "akciger_grafisi":  {"unite": "RADYOLOJI",   "sure_sn": 600},
    "usg_batin":        {"unite": "RADYOLOJI",   "sure_sn": 900},
}


def aciliyetten_renk(aciliyet):
    """Aciliyet katsayısını (0-100) triyaj rengine çevirir."""
    if aciliyet >= KIRMIZI_ESIGI:
        return "KIRMIZI"
    if aciliyet >= SARI_ESIGI:
        return "SARI"
    return "YESIL"


# ---------------------------------------------------------------------------
# Hasta (tüm sistemin ortak girdisi) — VERI_SOZLESMELERI.md Bölüm 2
# ---------------------------------------------------------------------------

@dataclass
class VitalBulgular:
    """Sayısal vital bulgular. Hepsi zorunludur (triyaj masasında hemen ölçülür)."""
    ates: float               # °C
    nabiz: int                # atım/dk
    tansiyon_sistolik: int    # mmHg (büyük tansiyon)
    tansiyon_diastolik: int   # mmHg (küçük tansiyon)
    solunum_sayisi: int       # nefes/dk
    spo2: int                 # % (kandaki oksijen doygunluğu)
    gks: int                  # Glasgow Koma Skalası, 3-15 (15 = tamamen bilinçli)
    agri: int                 # 0-10


@dataclass
class Belirtiler:
    """Hastanın şikayetleri. Varsayılan: hiçbir belirti yok."""
    gogus_agrisi: str = "yok"
    agri_yayilimi_sol_kol_cene: bool = False
    nefes_darligi: bool = False
    terleme: bool = False
    bulanti: bool = False
    kusma: str = "yok"
    ishal: str = "yok"
    karin_agrisi_yeri: str = "yok"
    yan_agrisi: bool = False
    idrarda_yanma: bool = False
    idrarda_kan: bool = False
    asiri_susama_sik_idrar: bool = False
    agiz_kurulugu: bool = False
    halsizlik: bool = False
    bas_donmesi: bool = False
    bayilma: bool = False
    carpinti: bool = False
    bas_agrisi: str = "yok"
    ense_sertligi: bool = False
    bilinc_bulanikligi: bool = False
    yuz_asimetrisi: bool = False
    kol_bacak_guc_kaybi: bool = False
    konusma_bozuklugu: bool = False
    oksuruk: str = "yok"
    bogaz_agrisi: bool = False
    burun_akintisi: bool = False
    kas_eklem_agrisi: bool = False
    hirilti: bool = False
    dokuntu_kasinti: bool = False
    dudak_dil_sismesi: bool = False
    travma: str = "yok"
    aktif_kanama: bool = False
    tek_bacakta_sislik: bool = False
    belirti_baslangici_saat: int = 0


@dataclass
class Oyku:
    """Hastanın geçmiş hastalıkları ve risk faktörleri."""
    diyabet: bool = False
    hipertansiyon: bool = False
    kalp_hastaligi: bool = False
    astim_koah: bool = False
    bobrek_hastaligi: bool = False
    sigara: bool = False
    gebelik: bool = False
    bilinen_alerji: bool = False
    yakin_zamanda_ameliyat_veya_hareketsizlik: bool = False
    kan_sulandirici_kullanimi: bool = False


@dataclass
class Tetkikler:
    """
    Tahlil ve görüntüleme sonuçları. None = henüz yapılmadı.

    Hastaneye gelişte çoğu tetkik bilinmez; hasta ilgili üniteye gidince sonuç "açılır".
    Bu, ortamın kısmi gözlemlenebilir olmasının somut örneğidir (Modül 1).
    """
    troponin: float | None = None          # ng/mL
    d_dimer: float | None = None           # µg/mL
    lokosit: float | None = None           # x10^3/µL
    crp: float | None = None               # mg/L
    laktat: float | None = None            # mmol/L
    kan_sekeri: float | None = None        # mg/dL
    hemoglobin: float | None = None        # g/dL
    idrar_tahlili: str | None = None       # "normal", "enfeksiyon", "kan", "keton"
    ekg: str | None = None                 # "normal", "st_yukselmesi", "aritmi"
    bt_beyin: str | None = None            # "normal", "kanama", "iskemi"
    bt_anjiyo_toraks: str | None = None    # "normal", "emboli"
    akciger_grafisi: str | None = None     # "normal", "infiltrasyon"
    usg_batin: str | None = None           # "normal", "apandisit", "tas", "safra_kesesi"


@dataclass
class Hasta:
    """Sisteme giren hasta. Dört gruptan oluşur: vital, belirtiler, öykü, tetkikler."""
    id: int
    yas: int
    cinsiyet: str                # "K" veya "E"
    giris_noktasi: str           # GIRIS_NOKTALARI'ndan biri
    vital: VitalBulgular
    belirtiler: Belirtiler = field(default_factory=Belirtiler)
    oyku: Oyku = field(default_factory=Oyku)
    tetkikler: Tetkikler = field(default_factory=Tetkikler)


# ---------------------------------------------------------------------------
# M5 — Bulanık triyaj çıktısı (Bölüm 3)
# ---------------------------------------------------------------------------

@dataclass
class TriyajSonucu:
    aciliyet: float                                          # 0-100, centroid sonucu
    renk: str                                                # RENKLER'den biri
    uyelik_dereceleri: dict = field(default_factory=dict)    # {"ates": {"normal": 0.0, "hafif": 0.3, ...}, ...}
    kural_gucleri: list = field(default_factory=list)        # [{"kural": "R3", "guc": 0.3, "cikis_terimi": "orta"}, ...]
    birlesik_cikis: list = field(default_factory=list)       # [(x, mu), ...] — GUI grafiği için


# ---------------------------------------------------------------------------
# M4 — Kural tabanlı tanı çıktısı (Bölüm 4)
# ---------------------------------------------------------------------------

@dataclass
class CikarimAdimi:
    """Çıkarım motorunun bir adımı. Açıklama modülü bu kayıtlardan 'neden?' cevabını üretir."""
    adim: int
    kural: str                                               # kural kimliği, ör. "K2-07"
    kullanilan_olgular: list = field(default_factory=list)
    uretilen: list = field(default_factory=list)
    catisma_kumesi: list = field(default_factory=list)       # bu turda tetiklenen tüm kural kimlikleri
    metin: str = ""


@dataclass
class IstenenTetkik:
    tetkik: str      # TETKIK_BILGISI anahtarlarından biri
    unite: str       # tetkiğin yapıldığı ünite
    neden: str       # ör. "akut_mi_suphesi'ni doğrulamak için"


@dataclass
class TaniSonucu:
    durum: str                                               # DURUM_KESIN veya DURUM_TETKIK_GEREKLI
    on_tanilar: list = field(default_factory=list)           # öncelik sırasıyla
    hedef_unite: str | None = None                           # UNITELER'den biri
    gereken_kaynak: list = field(default_factory=list)       # KAYNAK_TURLERI'nden
    son_renk: str | None = None                              # kural düzeltmesi sonrası nihai renk
    turetilen_olgular: list = field(default_factory=list)    # çalışma alanındaki tüm olgular
    aciklama: list = field(default_factory=list)             # [CikarimAdimi, ...]
    istenen_tetkikler: list = field(default_factory=list)    # [IstenenTetkik, ...]


# ---------------------------------------------------------------------------
# M3 — Kaynak paylaşımı (Bölüm 5)
# ---------------------------------------------------------------------------

@dataclass
class AcilVaka:
    id: int
    aciliyet: float                                          # M5'ten gelen 0-100
    gereken_kaynak: list = field(default_factory=list)


@dataclass
class PlanliOperasyon:
    id: str
    oncelik: float                                           # 0-100
    gereken_kaynak: list = field(default_factory=list)


@dataclass
class KaynakDurumu:
    bos_ybu_yatagi: int
    bos_ameliyathane: int
    musait_cerrahi_ekip: int
    acil_vakalar: list = field(default_factory=list)         # [AcilVaka, ...]
    planli_operasyonlar: list = field(default_factory=list)  # [PlanliOperasyon, ...]


@dataclass
class BudamaIstatistigi:
    minimax_dugum_sayisi: int
    alfabeta_dugum_sayisi: int
    budanan_dugum_sayisi: int
    tasarruf_yuzdesi: float
    derinlik_siniri: int


@dataclass
class KaynakKarari:
    atamalar: dict = field(default_factory=dict)             # {vaka_id: [kaynak, ...], ...}
    en_iyi_hamle: object = None
    minimax_degeri: float = 0.0
    istatistik: BudamaIstatistigi | None = None


# ---------------------------------------------------------------------------
# M2 — Arama (Bölüm 6)
# ---------------------------------------------------------------------------

@dataclass
class ListeElemani:
    """
    OPEN listesindeki bir düğüm kaydı.

    Slayttaki gösterimler: UCS'de "A(1)", A*'da "A 3 + 10.4 = 13.4".
    Bilgisiz aramada h ve f kullanılmaz (None kalır); UCS'de f = g; Greedy'de f = h; A*'da f = g + h.
    """
    dugum: str
    g: float = 0.0               # başlangıçtan bu düğüme kadarki gerçek maliyet
    h: float | None = None       # sezgisel tahmin (sadece Greedy ve A*)
    f: float | None = None       # sıralamada kullanılan değer
    ata: str | None = None       # bu düğüme hangi düğümden gelindi (yolu geri çıkarmak için)


@dataclass
class AramaAdimi:
    """Bir genişletme anındaki OPEN ve CLOSED listeleri (slayttaki tablo satırı)."""
    genisletilen: str
    open_list: list = field(default_factory=list)      # [ListeElemani, ...] — kuyruktaki sırasıyla
    closed_list: list = field(default_factory=list)    # [düğüm kimliği, ...] — genişletilmiş düğümler


@dataclass
class AramaSonucu:
    """Altı arama algoritmasının (BFS, DFS, IDS, UCS, Greedy, A*) hepsi bu tipi döndürür; böylece tek tabloda karşılaştırılır."""
    algoritma: str                                           # "BFS", "DFS", "IDS", "UCS", "GREEDY", "ASTAR"
    bulundu: bool
    yol: list = field(default_factory=list)                  # baştan sona düğüm kimlikleri
    maliyet: float = 0.0                                     # saniye
    genisletilen_dugum_sayisi: int = 0                       # hedef dahil (hocanın saydığı gibi)
    sure_ms: float = 0.0
    adimlar: list = field(default_factory=list)              # [AramaAdimi, ...]
    sezgisel: str | None = None                              # "MANHATTAN", "SLD" veya None


# ---------------------------------------------------------------------------
# Pipeline — hasta yolculuğu (Bölüm 7-8)
# ---------------------------------------------------------------------------

@dataclass
class YolculukBacagi:
    nereden: str
    nereye: str
    amac: str                                                # ör. "triyaj", "tetkik: troponin", "tedavi"
    aramalar: dict = field(default_factory=dict)             # {"ASTAR": AramaSonucu, "BFS": AramaSonucu, ...}
    bekleme_sn: int = 0                                      # ör. tetkik süresi


@dataclass
class SenaryoSonucu:
    hasta: Hasta
    triyaj: TriyajSonucu | None = None
    tani_gecmisi: list = field(default_factory=list)         # [TaniSonucu, ...] her çıkarım turu
    kaynak_karari: KaynakKarari | None = None
    yolculuk: list = field(default_factory=list)             # [YolculukBacagi, ...]
    toplam_sure_sn: int = 0
    kapali_kenarlar: list = field(default_factory=list)      # [(a, b), ...]
    gercek_tani: str | None = None                           # senaryo üretecinin gizli tuttuğu tanı
    tani_dogru_mu: bool | None = None


def tetkik_alanlari():
    """Tetkikler sınıfındaki alan isimlerini döndürür (TETKIK_BILGISI ile tutarlılık kontrolü için)."""
    return [f.name for f in fields(Tetkikler)]

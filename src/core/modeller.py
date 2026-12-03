"""Modüller arası ortak veri tipleri. Ayrıntı: docs/VERI_SOZLESMELERI.md"""

from dataclasses import dataclass, field, fields


UNITELER = [
    "ACIL", "AMELIYATHANE", "YBU", "RADYOLOJI", "LABORATUVAR",
    "POLIKLINIK", "ECZANE", "ANJIYO",
]
GIRIS_NOKTALARI = ["AMBULANS_RAMPASI", "ANA_GIRIS", "HELIPAD"]
KAYNAK_TURLERI = ["YBU_YATAGI", "AMELIYATHANE", "CERRAHI_EKIP"]
RENKLER = ["YESIL", "SARI", "KIRMIZI"]

SARI_ESIGI = 40.0
KIRMIZI_ESIGI = 70.0

DURUM_KESIN = "KESIN"
DURUM_TETKIK_GEREKLI = "TETKIK_GEREKLI"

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

# Her listenin ilk değeri varsayılandır.
BELIRTI_SECENEKLERI = {
    "gogus_agrisi": ["yok", "baski", "batici"],
    "kusma": ["yok", "var", "kanli"],
    "ishal": ["yok", "var", "siyah_kanli"],
    "karin_agrisi_yeri": ["yok", "sag_alt", "sag_ust", "ust", "yaygin"],
    "bas_agrisi": ["yok", "hafif", "siddetli_ani"],
    "oksuruk": ["yok", "kuru", "balgamli"],
    "travma": ["yok", "hafif", "ciddi"],
}

# Anahtarlar Tetkikler sınıfının alanlarıyla birebir aynı olmalı.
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


TETKIK_SECENEKLERI = {
    "idrar_tahlili": ["normal", "enfeksiyon", "kan", "keton"],
    "ekg": ["normal", "st_yukselmesi", "aritmi"],
    "bt_beyin": ["normal", "kanama", "iskemi"],
    "bt_anjiyo_toraks": ["normal", "emboli"],
    "akciger_grafisi": ["normal", "infiltrasyon"],
    "usg_batin": ["normal", "apandisit", "tas", "safra_kesesi"],
}


def aciliyetten_renk(aciliyet):
    if aciliyet >= KIRMIZI_ESIGI:
        return "KIRMIZI"
    if aciliyet >= SARI_ESIGI:
        return "SARI"
    return "YESIL"


@dataclass
class VitalBulgular:
    ates: float               # °C
    nabiz: int                # atım/dk
    tansiyon_sistolik: int    # mmHg
    tansiyon_diastolik: int   # mmHg
    solunum_sayisi: int       # nefes/dk
    spo2: int                 # %
    gks: int                  # Glasgow Koma Skalası, 3-15
    agri: int                 # 0-10


@dataclass
class Belirtiler:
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
    """None: tetkik henüz yapılmadı."""
    troponin: float | None = None          # ng/mL
    d_dimer: float | None = None           # µg/mL
    lokosit: float | None = None           # x10^3/µL
    crp: float | None = None               # mg/L
    laktat: float | None = None            # mmol/L
    kan_sekeri: float | None = None        # mg/dL
    hemoglobin: float | None = None        # g/dL
    idrar_tahlili: str | None = None
    ekg: str | None = None
    bt_beyin: str | None = None
    bt_anjiyo_toraks: str | None = None
    akciger_grafisi: str | None = None
    usg_batin: str | None = None


@dataclass
class Hasta:
    id: int
    yas: int
    cinsiyet: str                # "K" | "E"
    giris_noktasi: str
    vital: VitalBulgular
    belirtiler: Belirtiler = field(default_factory=Belirtiler)
    oyku: Oyku = field(default_factory=Oyku)
    tetkikler: Tetkikler = field(default_factory=Tetkikler)


@dataclass
class TriyajSonucu:
    aciliyet: float                                          # 0-100
    renk: str
    uyelik_dereceleri: dict = field(default_factory=dict)
    kural_gucleri: list = field(default_factory=list)
    birlesik_cikis: list = field(default_factory=list)       # [(x, mu), ...]


@dataclass
class CikarimAdimi:
    adim: int
    kural: str
    kullanilan_olgular: list = field(default_factory=list)
    uretilen: list = field(default_factory=list)
    catisma_kumesi: list = field(default_factory=list)
    metin: str = ""


@dataclass
class IstenenTetkik:
    tetkik: str
    unite: str
    neden: str


@dataclass
class TaniSonucu:
    durum: str
    on_tanilar: list = field(default_factory=list)           # öncelik sırasıyla
    hedef_unite: str | None = None
    gereken_kaynak: list = field(default_factory=list)
    son_renk: str | None = None
    turetilen_olgular: list = field(default_factory=list)
    aciklama: list = field(default_factory=list)
    istenen_tetkikler: list = field(default_factory=list)


@dataclass
class AcilVaka:
    id: int
    aciliyet: float
    gereken_kaynak: list = field(default_factory=list)


@dataclass
class PlanliOperasyon:
    id: str
    oncelik: float
    gereken_kaynak: list = field(default_factory=list)


@dataclass
class KaynakDurumu:
    bos_ybu_yatagi: int
    bos_ameliyathane: int
    musait_cerrahi_ekip: int
    acil_vakalar: list = field(default_factory=list)
    planli_operasyonlar: list = field(default_factory=list)


@dataclass
class BudamaIstatistigi:
    minimax_dugum_sayisi: int
    alfabeta_dugum_sayisi: int
    budanan_dugum_sayisi: int
    tasarruf_yuzdesi: float
    derinlik_siniri: int


@dataclass
class KaynakKarari:
    atamalar: dict = field(default_factory=dict)             # {vaka_id: [kaynak, ...]}
    en_iyi_hamle: object = None
    minimax_degeri: float = 0.0
    istatistik: BudamaIstatistigi | None = None


@dataclass
class ListeElemani:
    """OPEN listesindeki kayıt. UCS: f = g, Greedy: f = h, A*: f = g + h."""
    dugum: str
    g: float = 0.0
    h: float | None = None
    f: float | None = None
    ata: str | None = None


@dataclass
class AramaAdimi:
    genisletilen: str
    open_list: list = field(default_factory=list)
    closed_list: list = field(default_factory=list)


@dataclass
class AramaSonucu:
    algoritma: str                                           # BFS | DFS | IDS | UCS | GREEDY | ASTAR
    bulundu: bool
    yol: list = field(default_factory=list)
    maliyet: float = 0.0                                     # saniye
    genisletilen_dugum_sayisi: int = 0                       # hedef dahil
    sure_ms: float = 0.0
    adimlar: list = field(default_factory=list)
    sezgisel: str | None = None                              # MANHATTAN | SLD


@dataclass
class YolculukBacagi:
    nereden: str
    nereye: str
    amac: str
    arama: AramaSonucu | None = None
    bekleme_sn: int = 0


@dataclass
class SenaryoSonucu:
    hasta: Hasta
    triyaj: TriyajSonucu | None = None
    tani_gecmisi: list = field(default_factory=list)
    kaynak_karari: KaynakKarari | None = None
    yolculuk: list = field(default_factory=list)
    toplam_sure_sn: int = 0
    kapali_kenarlar: list = field(default_factory=list)
    gercek_tani: str | None = None
    tani_dogru_mu: bool | None = None


def tetkik_alanlari():
    return [f.name for f in fields(Tetkikler)]

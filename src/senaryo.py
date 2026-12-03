"""Gizli gerçek tanılı rastgele hasta senaryosu üretir."""

import random

from src.core.modeller import (
    AcilVaka, Belirtiler, Hasta, KaynakDurumu, Oyku, PlanliOperasyon, Tetkikler, VitalBulgular,
)

KAYNAK_IHTIYACLARI = [["YBU_YATAGI"], ["AMELIYATHANE", "CERRAHI_EKIP"]]

NORMAL_VITAL = {
    "ates": (36.4, 37.2),
    "nabiz": (65, 90),
    "tansiyon_sistolik": (110, 130),
    "solunum_sayisi": (12, 18),
    "spo2": (96, 100),
    "gks": (15, 15),
    "agri": (0, 2),
}

NORMAL_TETKIK = {
    "troponin": (0.0, 0.02),
    "d_dimer": (0.1, 0.4),
    "lokosit": (5.0, 10.0),
    "crp": (1.0, 5.0),
    "laktat": (0.8, 1.8),
    "kan_sekeri": (80.0, 120.0),
    "hemoglobin": (12.5, 16.0),
    "idrar_tahlili": "normal",
    "ekg": "normal",
    "bt_beyin": "normal",
    "bt_anjiyo_toraks": "normal",
    "akciger_grafisi": "normal",
    "usg_batin": "normal",
}

# Profilde verilmeyen değerler normal aralıktan seçilir.
TANI_PROFILLERI = {
    "akut_mi_suphesi": {
        "yas": (50, 80), "ambulans": True,
        "vital": {"nabiz": (90, 115), "tansiyon_sistolik": (140, 170), "agri": (6, 9)},
        "belirtiler": {"gogus_agrisi": "baski", "agri_yayilimi_sol_kol_cene": True, "terleme": True,
                       "bulanti": True, "nefes_darligi": True},
        "oyku": ["hipertansiyon", "sigara"],
        "tetkikler": {"troponin": (0.5, 3.0), "ekg": "st_yukselmesi"},
    },
    "inme_suphesi": {
        "yas": (60, 85), "ambulans": True, "baslangic_saat": (0, 3),
        "vital": {"tansiyon_sistolik": (160, 200), "gks": (11, 14)},
        "belirtiler": {"yuz_asimetrisi": True, "kol_bacak_guc_kaybi": True, "konusma_bozuklugu": True},
        "oyku": ["hipertansiyon"],
        "tetkikler": {"bt_beyin": "iskemi"},
    },
    "sepsis_suphesi": {
        "yas": (55, 85), "ambulans": True,
        "vital": {"ates": (38.6, 40.0), "nabiz": (110, 135), "tansiyon_sistolik": (75, 95),
                  "solunum_sayisi": (24, 32), "spo2": (90, 94), "gks": (12, 14)},
        "belirtiler": {"halsizlik": True, "bilinc_bulanikligi": True},
        "tetkikler": {"laktat": (3.0, 6.0), "lokosit": (15.0, 25.0), "crp": (100.0, 250.0)},
    },
    "pulmoner_emboli_suphesi": {
        "yas": (30, 70), "ambulans": True,
        "vital": {"nabiz": (105, 130), "solunum_sayisi": (24, 30), "spo2": (86, 92), "agri": (4, 7)},
        "belirtiler": {"nefes_darligi": True, "gogus_agrisi": "batici", "tek_bacakta_sislik": True},
        "oyku": ["yakin_zamanda_ameliyat_veya_hareketsizlik"],
        "tetkikler": {"d_dimer": (1.5, 5.0), "bt_anjiyo_toraks": "emboli"},
    },
    "apandisit_suphesi": {
        "yas": (12, 40),
        "vital": {"ates": (37.8, 38.6), "nabiz": (90, 110), "agri": (6, 9)},
        "belirtiler": {"karin_agrisi_yeri": "sag_alt", "bulanti": True, "kusma": "var"},
        "tetkikler": {"lokosit": (13.0, 20.0), "crp": (20.0, 80.0), "usg_batin": "apandisit"},
    },
    "hemorajik_sok_suphesi": {
        "yas": (18, 60), "ambulans": True,
        "vital": {"nabiz": (120, 145), "tansiyon_sistolik": (70, 90), "solunum_sayisi": (24, 32),
                  "spo2": (92, 96), "gks": (10, 14), "agri": (7, 10)},
        "belirtiler": {"travma": "ciddi", "aktif_kanama": True, "bas_donmesi": True},
        "tetkikler": {"hemoglobin": (6.0, 9.0), "laktat": (3.0, 6.0)},
    },
    "menenjit_suphesi": {
        "yas": (15, 40), "ambulans": True,
        "vital": {"ates": (38.8, 40.2), "nabiz": (100, 125), "gks": (11, 14), "agri": (6, 9)},
        "belirtiler": {"bas_agrisi": "siddetli_ani", "ense_sertligi": True, "bilinc_bulanikligi": True,
                       "bulanti": True, "kusma": "var"},
        "tetkikler": {"lokosit": (15.0, 25.0), "crp": (80.0, 200.0)},
    },
    "anafilaksi_suphesi": {
        "yas": (15, 60), "ambulans": True, "baslangic_saat": (0, 1),
        "vital": {"nabiz": (115, 140), "tansiyon_sistolik": (70, 90), "solunum_sayisi": (24, 30),
                  "spo2": (88, 93)},
        "belirtiler": {"dokuntu_kasinti": True, "dudak_dil_sismesi": True, "nefes_darligi": True,
                       "hirilti": True},
        "oyku": ["bilinen_alerji"],
    },
    "astim_koah_atagi": {
        "yas": (20, 75),
        "vital": {"nabiz": (100, 120), "solunum_sayisi": (24, 32), "spo2": (86, 92)},
        "belirtiler": {"hirilti": True, "nefes_darligi": True, "oksuruk": "kuru"},
        "oyku": ["astim_koah"],
    },
    "pnomoni_suphesi": {
        "yas": (40, 80),
        "vital": {"ates": (38.3, 39.5), "nabiz": (95, 115), "solunum_sayisi": (20, 26), "spo2": (91, 95)},
        "belirtiler": {"oksuruk": "balgamli", "nefes_darligi": True, "halsizlik": True},
        "tetkikler": {"crp": (50.0, 150.0), "lokosit": (12.0, 18.0), "akciger_grafisi": "infiltrasyon"},
    },
    "hipoglisemi": {
        "yas": (30, 80), "ambulans": True,
        "vital": {"nabiz": (95, 115), "gks": (12, 14)},
        "belirtiler": {"terleme": True, "bilinc_bulanikligi": True, "halsizlik": True, "bas_donmesi": True},
        "oyku": ["diyabet"],
        "tetkikler": {"kan_sekeri": (35.0, 60.0)},
    },
    "diyabetik_ketoasidoz_suphesi": {
        "yas": (15, 50),
        "vital": {"nabiz": (105, 125), "solunum_sayisi": (24, 30), "tansiyon_sistolik": (95, 110)},
        "belirtiler": {"asiri_susama_sik_idrar": True, "agiz_kurulugu": True, "kusma": "var",
                       "bulanti": True, "halsizlik": True, "karin_agrisi_yeri": "yaygin"},
        "oyku": ["diyabet"],
        "tetkikler": {"kan_sekeri": (300.0, 550.0), "idrar_tahlili": "keton"},
    },
    "subaraknoid_kanama_suphesi": {
        "yas": (35, 65), "ambulans": True, "baslangic_saat": (0, 2),
        "vital": {"tansiyon_sistolik": (165, 200), "gks": (12, 14), "agri": (8, 10)},
        "belirtiler": {"bas_agrisi": "siddetli_ani", "bulanti": True, "kusma": "var",
                       "bilinc_bulanikligi": True},
        "tetkikler": {"bt_beyin": "kanama"},
    },
    "gis_kanama_suphesi": {
        "yas": (50, 85),
        "vital": {"nabiz": (105, 125), "tansiyon_sistolik": (85, 100)},
        "belirtiler": {"ishal": "siyah_kanli", "halsizlik": True, "bas_donmesi": True},
        "oyku": ["kan_sulandirici_kullanimi"],
        "tetkikler": {"hemoglobin": (6.5, 9.5)},
    },
    "aritmi_suphesi": {
        "yas": (50, 80), "ambulans": True,
        "vital": {"nabiz": (155, 190), "tansiyon_sistolik": (90, 110)},
        "belirtiler": {"carpinti": True, "bas_donmesi": True, "bayilma": True},
        "oyku": ["kalp_hastaligi"],
        "tetkikler": {"ekg": "aritmi"},
    },
    "bobrek_tasi_suphesi": {
        "yas": (25, 60),
        "vital": {"nabiz": (90, 110), "agri": (8, 10)},
        "belirtiler": {"yan_agrisi": True, "idrarda_kan": True, "bulanti": True},
        "tetkikler": {"idrar_tahlili": "kan", "usg_batin": "tas"},
    },
    "piyelonefrit_suphesi": {
        "yas": (20, 60),
        "vital": {"ates": (38.4, 39.5), "nabiz": (95, 115), "agri": (4, 7)},
        "belirtiler": {"yan_agrisi": True, "idrarda_yanma": True, "bulanti": True},
        "tetkikler": {"idrar_tahlili": "enfeksiyon", "lokosit": (12.0, 18.0), "crp": (40.0, 120.0)},
    },
    "safra_kesesi_iltihabi_suphesi": {
        "yas": (35, 70),
        "vital": {"ates": (37.9, 38.8), "nabiz": (90, 110), "agri": (6, 9)},
        "belirtiler": {"karin_agrisi_yeri": "sag_ust", "bulanti": True, "kusma": "var"},
        "tetkikler": {"lokosit": (12.0, 18.0), "crp": (30.0, 100.0), "usg_batin": "safra_kesesi"},
    },
    "gastroenterit_dehidratasyon": {
        "yas": (18, 70),
        "vital": {"ates": (37.3, 38.2), "nabiz": (100, 120), "tansiyon_sistolik": (95, 110)},
        "belirtiler": {"kusma": "var", "ishal": "var", "agiz_kurulugu": True, "halsizlik": True,
                       "bulanti": True, "karin_agrisi_yeri": "yaygin"},
    },
    "ust_solunum_yolu_enfeksiyonu": {
        "yas": (18, 50),
        "vital": {"ates": (37.4, 38.2)},
        "belirtiler": {"bogaz_agrisi": True, "burun_akintisi": True, "kas_eklem_agrisi": True,
                       "oksuruk": "kuru"},
    },
    "basit_enfeksiyon": {
        "vital": {"ates": (37.4, 38.0)},
        "belirtiler": {"halsizlik": True},
    },
}


def deger_sec(rng, aralik):
    alt, ust = aralik
    if isinstance(alt, int) and isinstance(ust, int):
        return rng.randint(alt, ust)
    return round(rng.uniform(alt, ust), 2)


def vital_uret(rng, profil):
    degerler = {}
    for ad, normal_aralik in NORMAL_VITAL.items():
        aralik = profil.get("vital", {}).get(ad, normal_aralik)
        degerler[ad] = deger_sec(rng, aralik)
    degerler["tansiyon_diastolik"] = round(degerler["tansiyon_sistolik"] * rng.uniform(0.55, 0.7))
    return VitalBulgular(**degerler)


def gizli_tetkik_uret(rng, profil):
    degerler = {}
    for ad, normal_deger in NORMAL_TETKIK.items():
        deger = profil.get("tetkikler", {}).get(ad, normal_deger)
        if isinstance(deger, tuple):
            deger = deger_sec(rng, deger)
        degerler[ad] = deger
    return Tetkikler(**degerler)


def senaryo_uret(tohum=None, tani=None):
    """Dönüş: (gorunen_hasta, gizli_tetkikler, gercek_tani). Hastanın tetkikleri boş gelir."""
    rng = random.Random(tohum)
    gercek_tani = tani if tani is not None else rng.choice(list(TANI_PROFILLERI))
    profil = TANI_PROFILLERI[gercek_tani]

    belirtiler = Belirtiler(**profil.get("belirtiler", {}))
    belirtiler.belirti_baslangici_saat = deger_sec(rng, profil.get("baslangic_saat", (1, 24)))
    oyku = Oyku(**{ad: True for ad in profil.get("oyku", [])})

    if profil.get("ambulans"):
        giris = rng.choice(["AMBULANS_RAMPASI", "HELIPAD"])
    else:
        giris = "ANA_GIRIS"

    hasta = Hasta(
        id=rng.randint(1000, 9999),
        yas=deger_sec(rng, profil.get("yas", (18, 80))),
        cinsiyet=rng.choice(["K", "E"]),
        giris_noktasi=giris,
        vital=vital_uret(rng, profil),
        belirtiler=belirtiler,
        oyku=oyku,
    )
    return hasta, gizli_tetkik_uret(rng, profil), gercek_tani


def hastane_durumu_uret(tohum=None):
    """Yeni hasta gelmeden önceki hastane yükü. Kaynak arzı talepten azdır ki oyun anlamlı olsun."""
    rng = random.Random(tohum)

    acil_vakalar = []
    for i in range(1, rng.randint(1, 2) + 1):
        acil_vakalar.append(AcilVaka(
            id=i,
            aciliyet=float(rng.randint(40, 90)),
            gereken_kaynak=list(rng.choice(KAYNAK_IHTIYACLARI)),
        ))

    planli_operasyonlar = []
    for i in range(1, rng.randint(2, 3) + 1):
        planli_operasyonlar.append(PlanliOperasyon(
            id=f"P{i}",
            oncelik=float(rng.randint(30, 80)),
            gereken_kaynak=list(rng.choice(KAYNAK_IHTIYACLARI)),
        ))

    return KaynakDurumu(
        bos_ybu_yatagi=rng.randint(1, 2),
        bos_ameliyathane=1,
        musait_cerrahi_ekip=1,
        acil_vakalar=acil_vakalar,
        planli_operasyonlar=planli_operasyonlar,
    )

import json
from pathlib import Path


class Graf:
    def __init__(self, dosya_yolu=None):
        if dosya_yolu is None:
            dosya_yolu = (
                Path(__file__).resolve().parents[2]
                / "data" / "hastane.json"
            )

        with open(dosya_yolu, "r", encoding="utf-8") as dosya:
            veri = json.load(dosya)

        self.maliyet_birimi = veri["maliyet_birimi"]
        self.dugumler = {}
        self.kenarlar = veri["kenarlar"]
        self.komsuluk = {}

        for dugum in veri["dugumler"]:
            dugum_id = dugum["id"]
            self.dugumler[dugum_id] = dugum
            self.komsuluk[dugum_id] = []

        for kenar in self.kenarlar:
            a = kenar["a"]
            b = kenar["b"]

            self.komsuluk[a].append((b, kenar))
            self.komsuluk[b].append((a, kenar))

    def komsular(self, dugum_id):
        sonuc = []

        for komsu_id, kenar in self.komsuluk[dugum_id]:
            if kenar["aktif"]:
                sonuc.append((komsu_id, kenar["maliyet"]))

        return sonuc

    def dugum(self, dugum_id):
        return self.dugumler[dugum_id]

    def kenar_kapat(self, a, b):
        for komsu_id, kenar in self.komsuluk[a]:
            if komsu_id == b:
                kenar["aktif"] = False
                return

        raise ValueError("Kenar bulunamadi.")

    def kenar_ac(self, a, b):
        for komsu_id, kenar in self.komsuluk[a]:
            if komsu_id == b:
                kenar["aktif"] = True
                return

        raise ValueError("Kenar bulunamadi.")

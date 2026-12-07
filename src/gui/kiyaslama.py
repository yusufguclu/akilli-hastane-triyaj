import csv
import io
import json
from pathlib import Path

DOSYA = Path(__file__).resolve().parents[2] / "data" / "kiyaslama.json"
SUTUNLAR = ["Rota", "Algoritma", "Maliyet (sn)", "Genişletilen düğüm", "Süre (ms)"]


def kiyaslama_oku():
    with open(DOSYA, encoding="utf-8") as dosya:
        return json.load(dosya)


def csv_metni(satirlar):
    cikti = io.StringIO()
    yazici = csv.DictWriter(cikti, fieldnames=SUTUNLAR)
    yazici.writeheader()
    yazici.writerows(satirlar)
    return cikti.getvalue()

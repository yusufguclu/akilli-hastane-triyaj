# Ön Tanı Tablosu (Rol 7)

Eğitim amaçlı basitleştirmedir. Ağırlık = kuralın öncelik puanı; tetkikle doğrulayan kural +1..+8 alır.

| Ön tanı | Ağırlık | Kırmızı bayrak | Ayırt edici tetkik | Hedef | Kaynak | Renk |
|---|---|---|---|---|---|---|
| `hemorajik_sok_suphesi` | 97 | aktif kanama + şok bulgusu | hemoglobin | AMELIYATHANE | AMELIYATHANE, CERRAHI_EKIP | KIRMIZI |
| `anafilaksi_suphesi` | 95 | dudak/dil şişmesi | yok (klinik tanı) | ACIL | - | KIRMIZI |
| `inme_suphesi` | 92 | FAST pozitif | bt_beyin | RADYOLOJI | YBU_YATAGI | KIRMIZI |
| `akut_mi_suphesi` | 90 | baskı tarzı ağrı + yayılım | troponin, ekg | ANJIYO | YBU_YATAGI | KIRMIZI |
| `subaraknoid_kanama_suphesi` | 89 | ani şiddetli baş ağrısı | bt_beyin | RADYOLOJI | YBU_YATAGI | KIRMIZI |
| `menenjit_suphesi` | 88 | ense sertliği | lokosit | RADYOLOJI | YBU_YATAGI | KIRMIZI |
| `pulmoner_emboli_suphesi` | 87 | nefes darlığı + tek bacakta şişlik | d_dimer, bt_anjiyo_toraks | RADYOLOJI | YBU_YATAGI | KIRMIZI |
| `sepsis_suphesi` | 86 | SIRS + düşük tansiyon | laktat | YBU | YBU_YATAGI | KIRMIZI |
| `aritmi_suphesi` | 85 | nabız >150 veya <40 | ekg | ANJIYO | YBU_YATAGI | KIRMIZI |
| `gis_kanama_suphesi` | 84 | siyah dışkı / kanlı kusma | hemoglobin | YBU | YBU_YATAGI | KIRMIZI |
| `diyabetik_ketoasidoz_suphesi` | 83 | diyabet + kusma | kan_sekeri, idrar_tahlili | YBU | YBU_YATAGI | KIRMIZI |
| `hipoglisemi` | 82 | bilinç bulanıklığı | kan_sekeri | ACIL | - | KIRMIZI |
| `astim_koah_atagi` | 75 | düşük SpO2 | yok (SpO2 yeterli) | ACIL | - | SARI |
| `apandisit_suphesi` | 72 | sağ alt karın ağrısı | lokosit, usg_batin | AMELIYATHANE | AMELIYATHANE, CERRAHI_EKIP | SARI |
| `safra_kesesi_iltihabi_suphesi` | 70 | sağ üst karın ağrısı + ateş | usg_batin | RADYOLOJI | AMELIYATHANE, CERRAHI_EKIP | SARI |
| `pnomoni_suphesi` | 68 | düşük SpO2 | crp, akciger_grafisi | RADYOLOJI | - | SARI |
| `piyelonefrit_suphesi` | 65 | yüksek ateş | idrar_tahlili | ACIL | - | SARI |
| `bobrek_tasi_suphesi` | 60 | şiddetli ağrı | usg_batin | RADYOLOJI | - | SARI |
| `gastroenterit_dehidratasyon` | 55 | taşikardi | yok | ACIL | - | SARI |
| `ust_solunum_yolu_enfeksiyonu` | 30 | yok | yok | POLIKLINIK | - | YESIL |
| `basit_enfeksiyon` | 20 | yok (`!kirmizi_bayrak`) | yok | POLIKLINIK | - | YESIL |

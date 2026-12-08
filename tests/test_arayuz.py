import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

from streamlit.testing.v1 import AppTest

UYGULAMA = str(KOK / "src" / "gui" / "app.py")
SENARYO = "sayfalar/senaryo.py"
ARAMA = "sayfalar/arama.py"
KAYNAK = "sayfalar/kaynak.py"
TANI = "sayfalar/tani.py"


def uygulama_ac():
    at = AppTest.from_file(UYGULAMA, default_timeout=60)
    at.run()
    return at


def tikla(at, etiket):
    for dugme in at.button:
        if dugme.label == etiket:
            dugme.click()
            at.run()
            return
    raise AssertionError(f"'{etiket}' düğmesi sayfada yok")


def dugme_var_mi(at, etiket):
    return any(dugme.label == etiket for dugme in at.button)


def sayfa_gec(at, sayfa):
    at.switch_page(sayfa)
    at.run()


def yazilar(at):
    return [m.value for m in at.markdown]


def basliklar(at):
    return [m.value[5:] for m in at.markdown if m.value.startswith("#### ")]


def rastgele_senaryo_calistir(at, tohum=42, tani="akut_mi_suphesi"):
    at.selectbox(key="_senaryo_tani").set_value(tani)
    at.number_input(key="_senaryo_tohum").set_value(tohum)
    tikla(at, "Senaryoyu çalıştır")


def test_rastgele_senaryo_calisir():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at)
    assert not at.exception
    assert any("73 yaş" in yazi for yazi in yazilar(at))
    assert not any("Pipeline henüz tamamlanmadı" in w.value for w in at.warning)


def test_senaryo_sonucu_sayfa_degisince_korunur():
    at = uygulama_ac()
    at.multiselect(key="_senaryo_kapali").set_value([40])
    rastgele_senaryo_calistir(at, tohum=7)

    sayfa_gec(at, ARAMA)
    assert at.title[0].value == "Arama Laboratuvarı"
    sayfa_gec(at, SENARYO)

    assert not at.exception
    assert any("**Hasta:**" in yazi for yazi in yazilar(at))
    assert "Rota" in basliklar(at)
    assert at.number_input(key="_senaryo_tohum").value == 7
    assert at.selectbox(key="_senaryo_tani").value == "akut_mi_suphesi"
    assert at.multiselect(key="_senaryo_kapali").value == [40]


def test_radio_sayfa_degisince_korunur():
    at = uygulama_ac()
    at.radio(key="_senaryo_kaynak").set_value("Formdan hasta")
    at.run()
    sayfa_gec(at, ARAMA)
    sayfa_gec(at, SENARYO)
    assert at.radio(key="_senaryo_kaynak").value == "Formdan hasta"


def test_bacak_slider_degerleri():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at)
    for bacak in (1, 2, 3):
        at.slider[0].set_value(bacak)
        at.run()
        assert not at.exception
        satirlar = [y for y in yazilar(at) if y.startswith("- ")]
        assert len(satirlar[0].split("\n")) == bacak


def test_gercek_tani_gosterilir():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at)
    assert not any("Gerçek tanı:" in yazi for yazi in yazilar(at))
    tikla(at, "Gerçek tanıyı göster")
    assert any("**Gerçek tanı:** akut_mi_suphesi" in yazi for yazi in yazilar(at))


def test_formdan_hasta_gercek_tani_butonu_yok():
    at = uygulama_ac()
    at.radio(key="_senaryo_kaynak").set_value("Formdan hasta")
    at.run()
    tikla(at, "Senaryoyu çalıştır")
    assert not at.exception
    assert not dugme_var_mi(at, "Gerçek tanıyı göster")


def test_kapali_kenarla_calisir():
    at = uygulama_ac()
    at.multiselect(key="_senaryo_kapali").set_value([40])
    rastgele_senaryo_calistir(at)
    assert not at.exception
    assert at.session_state["senaryo_sonuc"].kapali_kenarlar == [("ASN_A_K1", "ASN_A_K2")]


def test_arama_laboratuvari_calisir():
    at = uygulama_ac()
    sayfa_gec(at, ARAMA)
    tikla(at, "Çalıştır")
    assert not at.exception
    assert len(at.dataframe) >= 1


def test_kiyaslama_seti_hatasiz_calisir():
    at = uygulama_ac()
    sayfa_gec(at, ARAMA)
    tikla(at, "Kıyaslamayı çalıştır")
    assert not at.exception
    satirlar = at.session_state["kiyaslama_satirlari"]
    assert len({satir["Rota"] for satir in satirlar}) == 5
    assert len(satirlar) >= 20


def test_arama_sonucu_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, ARAMA)
    tikla(at, "Çalıştır")
    sayfa_gec(at, SENARYO)
    sayfa_gec(at, ARAMA)
    assert not at.exception
    assert len(at.dataframe) >= 1


def test_tani_sonucu_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, TANI)
    tikla(at, "Hasta üret")
    tikla(at, "Çıkarım yap")
    assert any("**Ön tanılar:**" in yazi for yazi in yazilar(at))

    sayfa_gec(at, ARAMA)
    sayfa_gec(at, TANI)
    assert not at.exception
    assert any("**Hasta:**" in yazi for yazi in yazilar(at))
    assert any("**Ön tanılar:**" in yazi for yazi in yazilar(at))


def test_kaynak_sonucu_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, KAYNAK)
    at.slider[0].set_value(4)
    at.run()
    metrikler = [m.value for m in at.metric]
    assert metrikler

    sayfa_gec(at, ARAMA)
    sayfa_gec(at, KAYNAK)
    assert not at.exception
    assert at.slider[0].value == 4
    assert [m.value for m in at.metric] == metrikler


def test_form_degerleri_sayfa_degisince_korunur():
    at = uygulama_ac()
    at.radio(key="_senaryo_kaynak").set_value("Formdan hasta")
    at.run()
    at.number_input(key="_senaryo_yas").set_value(55)
    at.run()
    sayfa_gec(at, ARAMA)
    sayfa_gec(at, SENARYO)
    assert at.number_input(key="_senaryo_yas").value == 55


def test_gercek_pipeline_ornek_veri_kullanmaz():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at)
    for baslik in ("Rota", "Triyaj", "Tanı", "Kaynak kararı"):
        assert baslik in basliklar(at)
    tikla(at, "Gerçek tanıyı göster")
    assert not any("karşılaştırma anlamlı değil" in c.value for c in at.caption)


def test_kaynak_alan_hasta_okunur_gosterilir():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at, tohum=0, tani="sepsis_suphesi")
    assert not at.exception
    assert any(b.value.startswith("Bu hasta kaynak aldı: YBU_YATAGI") for b in at.success)
    assert any("**Oyun sonundaki atamalar:** Bu hasta: YBU_YATAGI" in yazi for yazi in yazilar(at))
    assert not any("AcilVaka(" in yazi for yazi in yazilar(at))


def test_kaynak_alamayan_hasta_icin_uyari_gosterilir():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at, tohum=0, tani="hemorajik_sok_suphesi")
    assert any("kaynak alamadı" in u.value for u in at.warning)
    assert any("**İlk hamle:** Acil vaka 1 (aciliyet 88" in yazi for yazi in yazilar(at))


def test_kaynak_gerekmeyen_hastada_ornek_karar_gosterilmez():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at, tani="basit_enfeksiyon")
    assert not at.exception
    assert "Kaynak kararı" in basliklar(at)
    assert any("Kaynak gerekmedi." in yazi for yazi in yazilar(at))


def test_gercek_veri_gelince_ornek_etiketleri_kalkar(monkeypatch):
    import src.gui.ornek_veri as ornek
    import src.pipeline as pipeline

    gercek_fonksiyon = pipeline.hasta_yolculugu

    def tam_dolu_yolculuk(*parametreler, **ayarlar):
        sonuc = gercek_fonksiyon(*parametreler, **ayarlar)
        sonuc.triyaj = ornek.ornek_triyaj()
        sonuc.tani_gecmisi = ornek.ornek_tani_gecmisi()
        sonuc.kaynak_karari = ornek.ornek_kaynak_karari()
        sonuc.yolculuk = ornek.ornek_yolculuk()
        return sonuc

    monkeypatch.setattr(pipeline, "hasta_yolculugu", tam_dolu_yolculuk)
    at = uygulama_ac()
    rastgele_senaryo_calistir(at)
    tikla(at, "Gerçek tanıyı göster")
    assert not any("(örnek)" in baslik for baslik in basliklar(at))
    assert not any("karşılaştırma anlamlı değil" in c.value for c in at.caption)
    assert not any("Pipeline henüz tamamlanmadı" in w.value for w in at.warning)


BULANIK = "sayfalar/bulanik.py"


def etiketle_bul(liste, etiket):
    for widget in liste:
        if widget.label == etiket:
            return widget
    raise AssertionError(f"'{etiket}' etiketli widget yok")


def test_arama_girdileri_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, ARAMA)
    at.selectbox(key="_arama_baslangic").set_value("ACIL")
    at.selectbox(key="_arama_hedef").set_value("POLIKLINIK")
    at.selectbox(key="_arama_sezgisel").set_value("SLD")
    at.checkbox(key="_algo_BFS").uncheck()
    tikla(at, "Örnek: A asansörü arızalı")
    assert at.multiselect(key="_arama_kapali").value == [40]
    assert at.selectbox(key="_arama_baslangic").value == "ACIL"
    tikla(at, "Çalıştır")
    at.selectbox(key="_arama_harita_algoritma").set_value("UCS")
    at.selectbox(key="_arama_adim_algoritma").set_value("IDS")
    at.run()
    at.slider[0].set_value(3)
    at.run()

    sayfa_gec(at, SENARYO)
    sayfa_gec(at, ARAMA)

    assert not at.exception
    assert at.selectbox(key="_arama_baslangic").value == "ACIL"
    assert at.selectbox(key="_arama_hedef").value == "POLIKLINIK"
    assert at.selectbox(key="_arama_sezgisel").value == "SLD"
    assert at.multiselect(key="_arama_kapali").value == [40]
    assert at.checkbox(key="_algo_BFS").value is False
    assert at.selectbox(key="_arama_harita_algoritma").value == "UCS"
    assert at.selectbox(key="_arama_adim_algoritma").value == "IDS"
    assert at.slider[0].value == 3


def test_tani_girdileri_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, TANI)
    at.selectbox(key="_tani_tani").set_value("sepsis_suphesi")
    at.number_input(key="_tani_tohum").set_value(7)
    at.run()
    tikla(at, "Hasta üret")
    tikla(at, "Çıkarım yap")
    olgu = etiketle_bul(at.selectbox, "Olgu")
    secilen = olgu.options[1]
    olgu.set_value(secilen)
    at.run()

    sayfa_gec(at, ARAMA)
    sayfa_gec(at, TANI)

    assert not at.exception
    assert at.selectbox(key="_tani_tani").value == "sepsis_suphesi"
    assert at.number_input(key="_tani_tohum").value == 7
    assert etiketle_bul(at.selectbox, "Olgu").value == secilen


def test_tani_radio_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, TANI)
    at.radio(key="_tani_hasta_kaynagi").set_value("Formdan hasta")
    at.run()
    sayfa_gec(at, ARAMA)
    sayfa_gec(at, TANI)
    assert at.radio(key="_tani_hasta_kaynagi").value == "Formdan hasta"


def test_bulanik_kaydiricilari_sayfa_degisince_korunur():
    at = uygulama_ac()
    sayfa_gec(at, BULANIK)
    degerler = [39.0, 120, 90, 90, 7]
    for kaydirici, deger in zip(at.slider, degerler):
        kaydirici.set_value(deger)
    at.run()
    aciliyet = [m.value for m in at.metric]

    sayfa_gec(at, ARAMA)
    sayfa_gec(at, BULANIK)

    assert not at.exception
    assert [k.value for k in at.slider] == degerler
    assert [m.value for m in at.metric] == aciliyet


def test_renk_secimi_tani_listesini_suzer():
    at = uygulama_ac()
    at.selectbox(key="_senaryo_renk").set_value("YESIL")
    at.run()
    assert not at.exception
    assert at.selectbox(key="_senaryo_tani").options == ["rastgele", "ust_solunum_yolu_enfeksiyonu",
                                                          "basit_enfeksiyon"]


def test_renk_ile_rastgele_tani_o_renkten_secilir():
    at = uygulama_ac()
    at.selectbox(key="_senaryo_renk").set_value("SARI")
    at.run()
    for tohum in (1, 2, 3):
        rastgele_senaryo_calistir(at, tohum=tohum, tani="rastgele")
        assert not at.exception
        assert at.session_state["senaryo_sonuc"].tani_gecmisi[-1].son_renk == "SARI"


def test_harita_varsayilan_olarak_tum_yolculugu_gosterir():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at, tohum=0, tani="akut_mi_suphesi")
    assert at.slider[0].value == 3
    satirlar = [y for y in yazilar(at) if y.startswith("- ")]
    assert len(satirlar[0].split("\n")) == 3


def test_ayni_unitede_kalinan_bacak_belirtilir():
    at = uygulama_ac()
    rastgele_senaryo_calistir(at, tohum=0, tani="diyabetik_ketoasidoz_suphesi")
    satirlar = [y for y in yazilar(at) if y.startswith("- ")]
    assert "**① ANA_GIRIS** · :gray[triyaj ve ilk çıkarım · aynı ünitede, yürüme yok" in satirlar[0]
    assert "**③ ACIL** · :gray[kan_sekeri tetkiki · aynı ünitede, yürüme yok" in satirlar[0]

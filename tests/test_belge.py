"""Belge okuyucu (belge.py) ve teknik yazımlar (teknik.py): makale, rapor ve README gibi metinler.

03.11.2026'da gerçek makalelerin seslendirilmesinde çıkan hatalardan: Markdown işaretleri okunuyordu, tablo tek
dev cümle oluyordu, tire duraklamaya dönüyordu, model adı ve birim okunmuyordu.
"""
import unittest

from turkce_normalize import normalize, okunur_metin, paragraflar, uzun_cumleyi_bol

MAKALE = """<!--
Yayın notu: okunmaz.
-->

# Türkçe modelleri ölçtük

Bu yazıda **altı modeli** ölçtüm. Ayrıntılar [burada](https://ornek.com/a/b).

## Sonuçlar

| Model | Doğruluk | Süre |
|---|---|---|
| model-a | %81,2 | 3,5 sn |
| model-b | **%77,2** | 4 sn |

**1. Bağlam verilince fark kapanıyor.** Bütün modeller yükseldi.

**3. Görev başına seçim.** Tek model yetmiyor.

- Birinci madde
- İkinci madde: ayrıntı

```python
print("kod okunmaz")
```

> Alıntı satırı

---

Veri: https://evren.ornek.org.tr/datasets/uzun-yol?x=1

#EVREN #LLM #Türkçe
"""


class Belge(unittest.TestCase):
    def setUp(self):
        self.p = paragraflar(MAKALE)

    def test_yorum_kod_ve_etiket_okunmaz(self):
        hepsi = " ".join(self.p)
        for parca in ("Yayın notu", "print", "kod okunmaz", "#EVREN", "#", "**", "|", "```", "<!--", "-->"):
            self.assertNotIn(parca, hepsi)

    def test_baslik_kendi_cumlesi(self):
        self.assertEqual(self.p[0], "Türkçe modelleri ölçtük.")
        self.assertIn("Sonuçlar.", self.p)

    def test_kalin_ve_baglanti_metni_kalir(self):
        self.assertIn("Bu yazıda altı modeli ölçtüm. Ayrıntılar burada.", self.p)

    def test_tablo_satir_satir(self):
        self.assertIn("model-a: Doğruluk, %81,2; Süre, 3,5 sn.", self.p)
        self.assertIn("model-b: Doğruluk, %77,2; Süre, 4 sn.", self.p)

    def test_numarali_madde_sira_sayisiyla(self):
        self.assertTrue(any(p.startswith("Birincisi: Bağlam verilince") for p in self.p))
        self.assertTrue(any(p.startswith("Üçüncüsü: Görev başına") for p in self.p))

    def test_numarali_baslik(self):
        p = paragraflar('## 2. "Bilmiyorum, sorayım" davranışını ölçün\n\nMetin.')
        self.assertEqual(p[0], 'İkincisi: "Bilmiyorum, sorayım" davranışını ölçün.')
        from turkce_normalize import cumleleri_ayir
        self.assertEqual(cumleleri_ayir('2. "Bilmiyorum" dedi. Sonra.'), ['2. "Bilmiyorum" dedi.', "Sonra."])

    def test_liste_maddesi_noktayla_biter(self):
        self.assertIn("Birinci madde.", self.p)
        self.assertIn("İkinci madde: ayrıntı.", self.p)

    def test_adres_yalniz_alan_adi(self):
        self.assertIn("Veri: evren nokta ornek nokta org nokta tere.", self.p)

    def test_semasiz_adresin_yolu_okunmaz(self):
        p = paragraflar("Veri: evren.ssyz.org.tr/users/u43bd0650c87e ve huggingface.co/datasets/mvdelibas/TR-CBS")
        self.assertEqual(p, ["Veri: evren nokta seseyeze nokta org nokta tere ve huggingface nokta ceo."])

    def test_okunur_metin_paragraf_boslugu(self):
        self.assertIn("\n\n", okunur_metin(MAKALE))

    def test_uzun_cumle_bolunur(self):
        cumle = "Bir, " * 120 + "son."
        parcalar = uzun_cumleyi_bol(cumle, 220)
        self.assertGreater(len(parcalar), 1)
        self.assertTrue(all(len(p) <= 220 for p in parcalar))
        self.assertEqual(" ".join(parcalar).split(), cumle.split())
        self.assertEqual(uzun_cumleyi_bol("Kısa cümle."), ["Kısa cümle."])


class Teknik(unittest.TestCase):
    def test_teknik_kisaltma(self):
        self.assertEqual(normalize("LLM'ler ve API"), "elelemler ve ey pi ay")
        self.assertEqual(normalize("CBS ile SQL"), "cebese ile es kü el")

    def test_sozcuk_ici_tire(self):
        self.assertEqual(normalize("Sentinel-2 ve e-Devlet"), "Sentinel iki ve e Devlet")

    def test_aralik_ve_tarih_bozulmaz(self):
        self.assertEqual(normalize("3-5 kişi"), "üç beş kişi")
        self.assertEqual(normalize("2026-03-15"), "on beş mart iki bin yirmi altı")

    def test_surum_ve_model_adi(self):
        self.assertEqual(normalize("v0.2.1"), "ve sıfır nokta iki nokta bir")
        self.assertEqual(normalize("Qwen2.5"), "kuven iki nokta beş")
        self.assertEqual(normalize("Llama 3.1"), "lama üç nokta bir")
        self.assertEqual(normalize("oran 0.75"), "oran sıfır virgül yetmiş beş")       # ondalık kalır

    def test_birim(self):
        self.assertEqual(normalize("10 m çözünürlük, 24 kHz"), "on metre çözünürlük, yirmi dört kilohertz")
        self.assertEqual(normalize("16 GB"), "on altı gigabayt")

    def test_simgeler(self):
        self.assertEqual(normalize("LinkedIn + Medium"), "linkdin ve midyım")
        self.assertEqual(normalize("1920x1080"), "bin dokuz yüz yirmi çarpı bin seksen")

    def test_kucuk_harfli_teknik_ad(self):
        self.assertEqual(normalize("seslen-tts PyPI'da"), "seslen te te se pay pi ayda")
        self.assertEqual(normalize("seslen-tr altında"), "seslen tere altında")
        self.assertEqual(normalize("5 km yol, vb. şeyler"), "beş kilometre yol, ve benzeri şeyler")

    def test_okunabilir_buyuk_harf_sozcuk_gibi(self):
        self.assertEqual(normalize("EVREN'in verisi"), "evrenin verisi")
        self.assertEqual(normalize("TÜİK ve ODTÜ"), "tüik ve odtü")
        self.assertEqual(normalize("TBMM, KPSS, EPDK, İETT"), "tebememe, kapesese, epedeka, ietete")

    def test_unluyle_biten_okunusa_kaynastirma(self):
        self.assertEqual(normalize("CBS'e bağlamak"), "cebeseye bağlamak")
        self.assertEqual(normalize("PDF'i aç"), "pe de feyi aç")
        self.assertEqual(normalize("Ankara'ya, İstanbul'a"), "Ankaraya, İstanbula")      # doğru yazım değişmez

    def test_ondalikli_aralik(self):
        self.assertEqual(normalize("2,5–5 katı"), "iki virgül beş ile beş katı")

    def test_cumle_sonu_noktali_ondalik(self):
        self.assertEqual(normalize("Lisans ODbL 1.0."), "Lisans odebele bir nokta sıfır.")
        self.assertEqual(normalize("Toplam 1.250."), "Toplam bin iki yüz elli.")          # binlik kalır

    def test_sifirla_biten_noktali_sayi_surum(self):
        self.assertEqual(normalize("Türkçe 27.0 sürümü"), "Türkçe yirmi yedi nokta sıfır sürümü")
        self.assertEqual(normalize("oran 0.75 ve 3.5 kat"), "oran sıfır virgül yetmiş beş ve üç virgül beş kat")

    def test_karisik_kisaltma_ve_paket_adlari(self):
        self.assertEqual(normalize("PhD ve PyPI"), "pehede ve pay pi ay")
        self.assertEqual(normalize("turkce-uslup ve turkce-tts-sinav"), "türkçe üslup ve türkçe te te se sınav")

    def test_kucuk_harfle_devam_eden_cumle_bolunmez(self):
        from turkce_normalize import cumleleri_ayir
        self.assertEqual(cumleleri_ayir('"1.250,50 ₺", "XX. yüzyıl" gibi gösterimler okunur. Sonra biter.'),
                         ['"1.250,50 ₺", "XX. yüzyıl" gibi gösterimler okunur.', "Sonra biter."])

    def test_iban_ve_roma_bozulmaz(self):
        self.assertTrue(normalize("TR33 0006 1005 1978 6457 8413 26").startswith("tere üç üç"))
        self.assertEqual(normalize("XX. yüzyıl"), "yirminci yüzyıl")


class Cosmos(unittest.TestCase):
    """COSMOS Speech Benchmark yöntemiyle (Whisper large-v3 hakem) 21.11.2026 ölçümünde çıkan okuma hataları."""

    def test_ondalik_yazildigi_gibi(self):
        self.assertEqual(normalize("3 adet 999,90 liralık"), "üç adet dokuz yüz doksan dokuz virgül doksan liralık")
        self.assertEqual(normalize("1.499,50 liralık"), "bin dört yüz doksan dokuz virgül elli liralık")
        self.assertEqual(normalize("17,0 derece"), "on yedi virgül sıfır derece")

    def test_noktali_saat_araligi(self):
        self.assertEqual(normalize("bugün 13.30 ile 17.00 arasında"), "bugün on üç otuz ile on yedi arasında")
        self.assertEqual(normalize("Mesai 09.00-12.30 arası"), "Mesai dokuz ile on iki otuz arası")
        self.assertEqual(normalize("Saat 13.30 ve 14.00 seansları"), "Saat on üç otuz ve on dört seansları")
        self.assertEqual(normalize("oran 1.25 ile 1.50 arasında"), "oran bir virgül yirmi beş ile bir virgül elli arasında")

    def test_noktali_kisaltma_cumleyi_bolmez(self):
        from turkce_normalize import cumleleri_ayir
        self.assertEqual(cumleleri_ayir("T.C. kimlik numaranız görünüyor. Sonra biter.", 0),
                         ["T.C. kimlik numaranız görünüyor.", "Sonra biter."])
        self.assertEqual(cumleleri_ayir("Şirket A.Ş. olarak kuruldu.", 0), ["Şirket A.Ş. olarak kuruldu."])
        self.assertEqual(cumleleri_ayir("M.Ö. 300 yılında kuruldu. Sonra biter.", 0),
                         ["M.Ö. 300 yılında kuruldu.", "Sonra biter."])
        self.assertEqual(cumleleri_ayir("Bitti. Yeni cümle.", 0), ["Bitti.", "Yeni cümle."])
        self.assertEqual(cumleleri_ayir("Ankara.Yarın gel.", 0), ["Ankara.", "Yarın gel."])   # boşluğu unutulmuş

    def test_kod_rakam_rakam(self):
        self.assertEqual(normalize("Doğrulama kodunuz 668866, bir kez daha söylüyorum, 668866."),
                         "Doğrulama kodunuz altı altı sekiz sekiz altı altı, bir kez daha söylüyorum, "
                         "altı altı sekiz sekiz altı altı.")
        self.assertEqual(normalize("Şifreniz: 4821"), "Şifreniz: dört sekiz iki bir")
        self.assertEqual(normalize("PIN 0912 girin"), "pin sıfır dokuz bir iki girin")
        self.assertEqual(normalize("Posta kodu 34000."), "Posta kodu otuz dört bin.")
        self.assertEqual(normalize("Kodlama 2024 yılında başladı"), "Kodlama iki bin yirmi dört yılında başladı")
        self.assertEqual(normalize("Kod 1.250 TL"), "Kod bin iki yüz elli lira")

    def test_tc_ve_sms(self):
        self.assertEqual(normalize("T.C. kimlik numaranız"), "tece kimlik numaranız")
        self.assertEqual(normalize("250 SMS ve SMS'e"), "iki yüz elli esemes ve esemese")


if __name__ == "__main__":
    unittest.main()

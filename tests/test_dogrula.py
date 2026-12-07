"""
dogrula(): okunuştaki değerlerin kaynaktaki rakamlarla karşılaştırılması.

Aynı değerleri söyleyen her okunuş kabul edilmeli, tek bir değeri farklı olan okunuş reddedilmeli. Bilinen sınırlar
da test edilir; biri düzelirse test kırılır ve modül başındaki not güncellenir.
"""
import unittest

from turkce_normalize import normalize
from turkce_normalize.dogrula import degerler, dogrula


class AyniDegerler(unittest.TestCase):
    def test_kabul(self):
        ornekler = [
            ("Borcunuz 3.250 TL.", "Borcunuz üç bin iki yüz elli lira."),
            ("Saat 14:30'da.", "Saat on dört buçukta."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli lira elli kuruş."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli virgül elli lira."),
            ("Kartınızdan 0,75 TL kesildi.", "Kartınızdan yetmiş beş kuruş kesildi."),
            ("Limitiniz 2,5 milyon TL.", "Limitiniz iki milyon beş yüz bin lira."),
            ("Limitiniz 2,5 milyon TL.", "Limitiniz iki buçuk milyon lira."),
            ("Ekstreniz 05.02.2027'de kesilecek.", "Ekstreniz beş şubat iki bin yirmi yedide kesilecek."),
            ("Saat 17:00'ye kadar.", "Saat on yediye kadar."),
            ("Sizi 14.30'da arayacağız.", "Sizi on dört buçukta arayacağız."),
            ("Çağrı merkezi 0850 222 0 333.", "Çağrı merkezi sıfır sekiz beş sıfır iki iki iki sıfır üç üç üç."),
            ("Çağrı merkezi 0850 222 0 333.", "Çağrı merkezi sıfır sekiz yüz elli, iki yüz yirmi iki, sıfır, üç yüz"
                                              " otuz üç."),
            ("Dışarısı -3 °C.", "Dışarısı eksi üç derece."),
            ("Faiz %3,5'ten %3,25'e indi.", "Faiz yüzde üç buçuktan yüzde üç virgül yirmi beşe indi."),
            ("2 bin 240 TL ceza.", "İki bin iki yüz kırk lira ceza."),
            ("Dahili 1234.", "Dahili on iki otuz dört."),
            ("Sonu 4521 ile biten kartınız.", "Sonu dört beş iki bir ile biten kartınız."),
            ("Görüşmeniz 10:15'te.", "Görüşmeniz on on beşte."),
            ("₺500 milyon tasarruf", "beş yüz milyon lira tasarruf"),
        ]
        for kaynak, okunus in ornekler:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertTrue(dogrula(kaynak, okunus))


class FarkliDeger(unittest.TestCase):
    def test_red(self):
        ornekler = [
            ("Borcunuz 3.250 TL.", "Borcunuz üç iki yüz elli lira."),
            ("Borcunuz 3250 TL.", "Borcunuz üç iki yüz elli lira."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli lira."),
            ("Bakiyeniz 1.250,50 TL.", "Bakiyeniz bin iki yüz elli kuruş elli lira."),
            ("Kartınızdan 0,75 TL kesildi.", "Kartınızdan yetmiş beş lira kesildi."),
            ("Ekstreniz 05.02.2027'de kesilecek.", "Ekstreniz beş mart iki bin yirmi yedide kesilecek."),
            ("Saat 17:00'ye kadar.", "Saat on yedi buçuğa kadar."),
            ("Görüşmeniz 10:15'te.", "Görüşmeniz on bir beşte."),
            ("Dışarısı -3 °C.", "Dışarısı üç derece."),
            ("Aylık faiz %4,25.", "Aylık faiz dört virgül yirmi beş."),
            ("Limitiniz 45.000 TL.", "Limitiniz kırk beş sıfır sıfır sıfır lira."),
            ("Nüfus 1.250.000.", "Nüfus bir milyon iki yüz elli."),
            # 0.1.11'in issue #3'teki okunuşları
            ("₺10,7 milyon", "on lira yetmiş kuruş milyon"),
            ("₺5 milyar", "beş lira milyar"),
            ("2012/3165 sayılı", "üç bin yüz altmış beşte iki bin on iki sayılı"),
            ("7/24 hizmet", "yirmi dörtte yedi hizmet"),
            ("3.250,00 TRY", "üç bin iki yüz elli virgül sıfır tereye"),
        ]
        for kaynak, okunus in ornekler:
            with self.subTest(kaynak=kaynak, okunus=okunus):
                self.assertFalse(dogrula(kaynak, okunus))


class Degerler(unittest.TestCase):
    def test_kelimeler_sayiya(self):
        self.assertEqual(degerler("bin dokuz yüz yetmiş beşte"), "1975")
        self.assertEqual(degerler("dördüncü onuncusu"), "4_10")
        self.assertEqual(degerler("artı doksan iki yüz on iki"), "90_212")
        self.assertEqual(degerler("iki virgül beş milyon lira"), "2,5_1000000L")

    def test_art_arda_sayilarin_arasi_korunur(self):
        self.assertEqual(degerler("üç iki yüz elli lira"), "3_250L")
        self.assertEqual(degerler("üç bin iki yüz elli lira"), "3250L")
        self.assertEqual(degerler("on on beşte"), "10_15")
        self.assertEqual(degerler("beş şubat iki bin yirmi yedi"), "5_2_2027")


class NormalizeCiktisi(unittest.TestCase):
    """README'deki örneklerin normalize() okunuşları kontrolden geçer."""

    def test_readme_ornekleri(self):
        for kaynak in [
            "Toplantı 14:30'da, %18 KDV dahil 1.250,50 ₺.",
            "Sözleşme 15.03.2026 tarihinde yenilenecek.",
            "Abdülhamit 1876-1909 arasında hüküm sürdü.",
            "3-5 kişilik ekip -5 derecede çalıştı.",
            "Doğrulama kodunuz 668866",
        ]:
            with self.subTest(kaynak=kaynak):
                self.assertTrue(dogrula(kaynak, normalize(kaynak)))


class BilinenSinirlar(unittest.TestCase):
    def test_yabanci_alt_birim_okunmaz(self):
        self.assertFalse(dogrula("1 USD = 0,83 EUR", "bir dolar eşittir seksen üç sent"))
        self.assertFalse(dogrula("10,5 GBP", "on sterlin elli peni"))

    def test_duz_rakam_dizisi_gruplanabilir(self):
        self.assertTrue(dogrula("MS 735", "MS yedi otuz beş"))
        self.assertTrue(dogrula("3250 adet", "üç iki yüz elli adet"))

    def test_sayi_gibi_baslayan_kelimeler(self):
        self.assertTrue(dogrula("Ona 3.250 TL ödendi.", "Ona üç bin iki yüz elli lira ödendi."))
        self.assertFalse(dogrula("Ona 3.250 TL ödendi.", "Kendisine üç bin iki yüz elli lira ödendi."))

    def test_bosluk_sayilari_ayirmaz(self):
        self.assertFalse(dogrula("532 123", "beş yüz otuz iki yüz yirmi üç"))
        self.assertTrue(dogrula("532 123", "beş yüz otuz iki, yüz yirmi üç"))

    def test_kesir_ve_roma_rakami_okunmaz(self):
        self.assertFalse(dogrula("3/4 su bardağı", "dörtte üç su bardağı"))
        self.assertFalse(dogrula("1/2 kilo", "yarım kilo"))
        self.assertFalse(dogrula("XX. yüzyıl", "yirminci yüzyıl"))


if __name__ == "__main__":
    unittest.main()

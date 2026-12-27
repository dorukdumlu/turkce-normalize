"""Sıra sayısının bitişik ve ekli yazımları: "7.sınıf", "3.sü", "1., 2. ve 3.", "5.-8."."""

import unittest

from turkce_normalize import normalize

# Bitişik yazımda tanınan adlar (sayilar._SIRA_ADI)
ADLAR = (
    "sınıf sıra kat dakika hafta gün ay yıl yüzyıl binyıl dönem sezon lig tur grup maç gol set yarı raunt çeyrek etap "
    "bölüm madde fıkra bent kısım cilt baskı sayı sayfa paragraf ünite ders sınav kitap seri nesil kuşak taksit sokak "
    "cadde bölge daire basamak kademe seviye derece aşama adım sefer defa kez kere el olimpiyat gişe doz oldu olmuş "
    "olarak olan sınıfımız sınıfınız haftada haftadan sıradaki sınıfın sınıfa sınıfı maddesiyle sınıfta sınıfları"
).split()
AYLAR = "ocak şubat mart nisan mayıs haziran temmuz ağustos eylül ekim kasım aralık ocağa aralığa".split()


class SiraSayisiYazimlari(unittest.TestCase):
    """25.12.2026: "7.sınıf" "yedisınıf", "3.sü" "üçsü", "1., 2. ve" "bir., ikinci ve" okunuyordu."""

    def test_bitisik_adlar(self):
        for ad in ADLAR:
            with self.subTest(ad=ad):
                self.assertEqual(normalize(f"3.{ad}"), f"üçüncü {ad}")

    def test_bitisik_aylar(self):
        for ay in AYLAR:
            with self.subTest(ay=ay):
                self.assertEqual(normalize(f"3.{ay} günü"), f"üç {ay} günü")

    def test_okunur(self):
        for metin, okunus in [
            ("7.sınıf öğrencisi", "yedinci sınıf öğrencisi"),
            ("Ligi 12.sırada bitirdi.", "Ligi on ikinci sırada bitirdi."),
            ("2.el araç", "ikinci el araç"),
            ("22.ve 23. maddeler", "yirmi ikinci ve yirmi üçüncü maddeler"),
            ("3.sınav haftası", "üçüncü sınav haftası"),
            ("3.ocak 2027", "üç ocak iki bin yirmi yedi"),
            ("Avrupa 3.sü oldu.", "Avrupa üçüncüsü oldu."),
            ("Türkiye 25.si oldu.", "Türkiye yirmi beşincisi oldu."),
            ("Yarışmanın 1.'sinde kazandı.", "Yarışmanın birincisinde kazandı."),
            ("Bu yıl 9.’su düzenlenen fuar", "Bu yıl dokuzuncusu düzenlenen fuar"),
            ("3.lük maçı", "üçüncülük maçı"),
            ("Lig 17.'liğine düştü.", "Lig on yedinciliğine düştü."),
            ("Yarışmada 1.ci oldum.", "Yarışmada birinci oldum."),
            ("4.cü kat", "dördüncü kat"),
            ("3üncü kat", "üçüncü kat"),
            ("3 üncü maddesinde", "üçüncü maddesinde"),
            ("68. nci", "altmış sekizinci"),
            ("15inci yıl", "on beşinci yıl"),
            ("5 inci maddesi", "beşinci maddesi"),
            ("4'ncü kat", "dördüncü kat"),
            ("1., 2. ve 3. sınıflar", "birinci, ikinci ve üçüncü sınıflar"),
            ("Ahmet 5., Ayşe 6. oldu.", "Ahmet beşinci, Ayşe altıncı oldu."),
            ("1.,2. ve 3. sınıflar", "birinci,ikinci ve üçüncü sınıflar"),
            ("5.-8. eşleşmesi", "beşinci ile sekizinci eşleşmesi"),
            ("1.-8., 2.-7. ve 3.-6. eşleşmeleri",
             "birinci ile sekizinci, ikinci ile yedinci ve üçüncü ile altıncı eşleşmeleri"),
            ("16. - 17. yüzyıllar", "on altıncı ile on yedinci yüzyıllar"),
            ("7-3. yüzyıllar arasında", "yedinci ile üçüncü yüzyıllar arasında"),
            ("5-7.sınıflar", "beşinci ile yedinci sınıflar"),
            ("90.dakikada gol", "doksanıncı dakikada gol"),
            ("35.km'de", "otuz beşinci kilometrede"),
            ("1.000. müşteri", "bininci müşteri"),
            ("Dersin 3.'sü", "Dersin üçüncüsü"),
            ("Yayın 3.sü oldu.", "Yayın üçüncüsü oldu."),
            ("19.mayısta kapalıyız", "on dokuz mayısta kapalıyız"),
            ("29.Ekimde kapalıyız", "yirmi dokuz Ekimde kapalıyız"),
            ("3.cüsü oldu", "üçüncüsü oldu"),
            ("1.cilik ödülü", "birincilik ödülü"),
            ("2ci el", "ikinci el"),
            ("1.,2.ve 3.taksitler", "birinci,ikinci ve üçüncü taksitler"),
            ("3.kat,5.daire", "üçüncü kat,beşinci daire"),
            ("1.ya da 2.kat", "birinci ya da ikinci kat"),
            ("Kanunun 5 inci ve 6 ncı maddeleri", "Kanunun beşinci ve altıncı maddeleri"),
            ("Kanunun 1 inci, 2 nci ve 3 üncü maddeleri", "Kanunun birinci, ikinci ve üçüncü maddeleri"),
            ("Avrupa 3.südür.", "Avrupa üçüncüsüdür."),
            ("Listenin 3.sündeki isim", "Listenin üçüncüsündeki isim"),
            ("Turnuvayı 3.lükle kapattı.", "Turnuvayı üçüncülükle kapattı."),
            ("5.'lik - 6.'lık maçında", "beşincilik - altıncılık maçında"),
            ("2.derece yanık", "ikinci derece yanık"),
            ("3.kat 5.daire", "üçüncü kat beşinci daire"),
            ("5.ile 8.sıra arası", "beşinci ile sekizinci sıra arası"),
            ("1.000., 2.000. gün", "bininci, iki bininci gün"),
            ("3.Lük Ödülü", "üçüncülük Ödülü"),
            ("7.SINIF ÖĞRENCİLERİ", "yedinci sınıf ÖĞRENCİLERİ"),
            ("MÖ 5.-4. yüzyıllarda", "milattan önce beşinci ile dördüncü yüzyıllarda"),
            ("4857 s.K. 25.maddesi", "dört bin sekiz yüz elli yedi se.K. yirmi beşinci maddesi"),
            ("Türkiye 2.si oldu.", "Türkiye ikincisi oldu."),
            ("Ligin 6.sı belli oldu.", "Ligin altıncısı belli oldu."),
            ("Bu yıl 22.si düzenlenen festival", "Bu yıl yirmi ikincisi düzenlenen festival"),
            ("Takım 7.likten 3.lüğe yükseldi.", "Takım yedincilikten üçüncülüğe yükseldi."),
            ("Okul 1.liği", "Okul birinciliği"),
            ("Türkiye 1., Rusya ise 2. oldu.", "Türkiye birinci, Rusya ise ikinci oldu."),
            ("1.taksit tutarı 500 TL", "birinci taksit tutarı beş yüz lira"),
            ("1.yarı 1-0 bitti.", "birinci yarı bir sıfır bitti."),
            ("2.bölüm 5 dakika sürdü.", "ikinci bölüm beş dakika sürdü."),
            ("Şu an 2.sıradasınız.", "Şu an ikinci sıradasınız."),
            ("2.doz aşı", "ikinci doz aşı"),
            ("5.gişeye gidin.", "beşinci gişeye gidin."),
            ("Adanalı (41.-42. Bölüm)", "Adanalı (kırk birinci ile kırk ikinci Bölüm)"),
            ("Bugün 5 inci sırada", "Bugün beşinci sırada"),
            ("1.,2.,3. taksitler", "birinci,ikinci,üçüncü taksitler"),
            ("1.si pahalı, 2.si küçük", "birincisi pahalı, ikincisi küçük"),
            ("Birincisi pahalı, 2.si gereksiz.", "Birincisi pahalı, ikincisi gereksiz."),
            ("1.lik, 2.lik ve 3.lük", "birincilik, ikincilik ve üçüncülük"),
            ("Ayın 1.si ile 20.si arasında", "Ayın birincisi ile yirmisi arasında"),
            ("Listenin 9.sundaki isim", "Listenin dokuzuncusundaki isim"),
            ("Takım 10.cuyken", "Takım onuncuyken"),
            ("12.km'de kaza", "on ikinci kilometrede kaza"),
            ("31.Aralık günü", "otuz bir Aralık günü"),
            ("Ligin 3.sü ve 6.sı play-off oynayacak.", "Ligin üçüncüsü ve altıncısı play off oynayacak."),
            ("C Grubu 3.sü ile D Grubu 2.si", "ce Grubu üçüncüsü ile de Grubu ikincisi"),
            ("Türkiye'nin 2.si", "Türkiyenin ikincisi"),
            ("A Blok 3.kat 12.daire", "A Blok üçüncü kat on ikinci daire"),
            ("MÖ 5. - 4. yüzyıl", "milattan önce beşinci ile dördüncü yüzyıl"),
            ("120.hafta", "yüz yirminci hafta"),
            ("9.derece", "dokuzuncu derece"),
            ("12.sınıf", "on ikinci sınıf"),
            ("3'cü kat", "üçüncü kat"),
            ("2'inci el", "ikinci el"),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)

    def test_yalniz_ayrilir(self):
        """Büyük harfli kelime sayıya yapışmaz; sıra sayısı olup olmadığına ayrıldıktan sonra bakılır."""
        for metin, okunus in [
            ("100.Yıl Mahallesi", "yüzüncü Yıl Mahallesi"),
            ("1.İdare", "bir. İdare"),
            ("3.TAKSİT ÖDEMENİZ GECİKTİ.", "üç. TAKSİT ÖDEMENİZ GECİKTİ."),
            ("Kod 458712.Nisan sonuna kadar geçerli.", "Kod dört beş sekiz yedi bir iki. Nisan sonuna kadar geçerli."),
            ("Tutar 500.Şubat ayında ödenecek.", "Tutar beş yüz. Şubat ayında ödenecek."),
            ("2.Sınıfta kaldı", "iki. Sınıfta kaldı"),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)

    def test_buyuk_harften_once(self):
        for metin, okunus in [
            ("Takım bu sezon 3. Lig'de oynuyor.", "Takım bu sezon üçüncü Ligde oynuyor."),
            ("Dosyanız 14. Asliye Hukuk Mahkemesinde.", "Dosyanız on dördüncü Asliye Hukuk Mahkemesinde."),
            ("Müzede 2. Dünya Savaşı sergisi var.", "Müzede ikinci Dünya Savaşı sergisi var."),
            ("61. Antalya Altın Portakal Film Festivali", "altmış birinci Antalya Altın Portakal Film Festivali"),
            ("Adresiniz 1456. Sokak, numara 8.", "Adresiniz bin dört yüz elli altıncı Sokak, numara sekiz."),
            ("Kargonuz 100. Yıl Mahallesi'nde.", "Kargonuz yüzüncü Yıl Mahallesinde."),
            ("9. Cumhurbaşkanı Süleyman Demirel", "dokuzuncu Cumhurbaşkanı Süleyman Demirel"),
            ("3. Selim döneminde", "üçüncü Selim döneminde"),
            ("Papa 16. Benedikt geldi.", "Papa on altıncı Benedikt geldi."),
            ("Törene 11. Cumhurbaşkanı Abdullah Gül", "Törene on birinci Cumhurbaşkanı Abdullah Gül"),
            ("Kanunun 5. Maddesi", "Kanunun beşinci Maddesi"),
            ("3. Adım: Kartınızı takın.", "üçüncü Adım: Kartınızı takın."),
            ("Hastanız 3. Dahiliye Servisi'nde.", "Hastanız üçüncü Dahiliye Servisinde."),
            ("Kaza 1432. Cadde'de oldu.", "Kaza bin dört yüz otuz ikinci Caddede oldu."),
            ("Araçlar 2. Boğaz Köprüsü'nden geçecek.", "Araçlar ikinci Boğaz Köprüsünden geçecek."),
            ("Takım Trendyol 1. Lig'de.", "Takım Trendyol birinci Ligde."),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)

    def test_buyuk_harften_once_cumle_sonu(self):
        """Sıra sayısından sonra da gelen bir ad yeni cümleyi başlatıyor: sayı asıl sayı kalır."""
        for metin, okunus in [
            ("Kodunuz 482. Bunu paylaşmayın.", "Kodunuz dört yüz seksen iki. Bunu paylaşmayın."),
            ("Kalan taksit sayınız 7. Taksit tutarınız", "Kalan taksit sayınız yedi. Taksit tutarınız"),
            ("Şu an skor 6-3. Set arasında", "Şu an skor altı üç. Set arasında"),
            ("Seçtiğiniz vade 24. Ay sonunda", "Seçtiğiniz vade yirmi dört. Ay sonunda"),
            ("Bugün hava 31. Gün boyu güneş var.", "Bugün hava otuz bir. Gün boyu güneş var."),
            ("Kulübün puanı 5. Lig bitiyor.", "Kulübün puanı beş. Lig bitiyor."),
            ("Toplam 3. Mehmet Bey arayacak.", "Toplam üç. Mehmet Bey arayacak."),
            ("Kat 2. Noter karşıda.", "Kat iki. Noter karşıda."),
            ("Yaş sınırı 18. Ulusal Tiyatro Festivali", "Yaş sınırı on sekiz. Ulusal Tiyatro Festivali"),
            ("Muhalefet 37. Cemil Tugay seçildi.", "Muhalefet otuz yedi. Cemil Tugay seçildi."),
            ("Depremde ölen kadın 5. Bölgesi", "Depremde ölen kadın beş. Bölgesi"),
            ("Can kaybı 12. Cumhurbaşkanı Erdoğan", "Can kaybı on iki. Cumhurbaşkanı Erdoğan"),
            ("Madde 17. İş Mahkemesi kararları", "Madde on yedi. İş Mahkemesi kararları"),
            ("Ben 45, eşim 42. Aile Mahkemesi", "Ben kırk beş, eşim kırk iki. Aile Mahkemesi"),
            ("1. Bordro 2. İş Mahkemesi kararı 3. Fotoğraf", "bir. Bordro iki. İş Mahkemesi kararı üç. Fotoğraf"),
            ("Doz: 2. Günde 3 kez alınız.", "Doz: iki. Günde üç kez alınız."),
            ("1. Şube Bul 2. Kart Limiti", "bir. Şube Bul iki. Kart Limiti"),
            ("Galatasaray 3, Fenerbahçe 1. Lig bitti.", "Galatasaray üç, Fenerbahçe bir. Lig bitti."),
            ("Zam yüzde 30. Cumhurbaşkanı açıkladı.", "Zam yüzde otuz. Cumhurbaşkanı açıkladı."),
            ("1. Charles Leclerc", "bir. Charles Leclerc"),
            ("Mayıs 2013. Sokaklar doluydu.", "Mayıs iki bin on üç. Sokaklar doluydu."),
            ("Kahvaltı 10. Caddebostan'da görüşürüz.", "Kahvaltı on. Caddebostanda görüşürüz."),
            ("Akşam 6. Sanayi Sitesi'nin önündeyiz.", "Akşam altı. Sanayi Sitesinin önündeyiz."),
            ("Dizi yarın 20. Bölümü kaçırmayın.", "Dizi yarın yirmi. Bölümü kaçırmayın."),
            ("Belge 3. Noteri arayın.", "Belge üç. Noteri arayın."),
            ("Samsun 22. Ordu'da yağmur var.", "Samsun yirmi iki. Orduda yağmur var."),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)

    def test_degismez(self):
        """Asıl sayı, numara, birim ya da yeni cümle: okunuş önceki sürümle aynı kalır."""
        for metin, okunus in [
            ("4.sinema salonu", "dörtsinema salonu"),
            ("3'üncü kat", "üçüncü kat"),
            ("9'uncusu", "dokuzuncusu"),
            ("2'nci", "ikinci"),
            ("YARIŞMADA 3'ÜNCÜ OLDU.", "YARIŞMADA üçüncü oldu."),
            ("Saat 10.da gel.", "Saat onda gel."),
            ("Toplantı 3.te.", "Toplantı üçte."),
            ("3.pdf dosyası", "üçpe de fe dosyası"),
            ("fatura3.pdf", "fatura üçpe de fe"),
            ("Kolyede 5 inci var.", "Kolyede beş inci var."),
            ("Kolyede 40 inci var.", "Kolyede kırk inci var."),
            ("Maç 3-1 bitti.", "Maç üç bir bitti."),
            ("Maç 3-1. bu sonuçla lider oldu", "Maç üç bir. bu sonuçla lider oldu"),
            ("Sırada 5.", "Sırada beş."),
            ("Kalan hakkınız 3. Yeniden deneyin.", "Kalan hakkınız üç. Yeniden deneyin."),
            ("Toplam 250.lira", "Toplam iki yüz elli lira"),
            ("Toplam 250.tl ödeyin", "Toplam iki yüz ellitele ödeyin"),
            ("1990., 1995. ve 2000. sayılar",
             "bin dokuz yüz doksan., bin dokuz yüz doksan beşinci ve iki bininci sayılar"),
            ("Oran 3,5., sonra düştü", "Oran üç virgül beş., sonra düştü"),
            ("Sürüm 2.0.beta", "Sürüm iki nokta sıfırbeta"),
            ("Madde 5.a", "Madde beşa"),
            ("0532.abc", "sıfır beş yüz otuz ikiabc"),
            ("5-10 Ocak", "beş on Ocak"),
            ("01.-05. Ocak", "sıfır bir.-sıfır beş. Ocak"),
            ("%5.artış", "yüzde beş.artış"),
            ("192.168.1.ağ", "bir milyon dokuz yüz yirmi bir bin altı yüz seksen birağ"),
            ("1.000.müşteri", "binmüşteri"),
            ("Kitabın 2.sinde", "Kitabın ikisinde"),
            ("Grubun 1.leri", "Grubun birleri"),
            ("Ayın 2.sinde öderim", "Ayın ikisinde öderim"),
            ("(10.-11.-12.-13. Bölüm)", "(on.-on bir.-on iki.-on üç. Bölüm)"),
            ("34.proxy.ornek.net", "otuz dörtproxy.ornek.net"),
            ("Ayın 15.inde ödeyin.", "Ayın on beşinde ödeyin."),
            ("Ayın 1.inden 5.ine kadar.", "Ayın birinden beşine kadar."),
            ("Ek 2.deki tablo", "Ek ikideki tablo"),
            ("Saat 10.daki toplantı", "Saat ondaki toplantı"),
            ("90.lı yıllar", "doksanlı yıllar"),
            ("İlaç 1.er ölçek alınır.", "İlaç birer ölçek alınır."),
            ("3.lü paket", "üçlü paket"),
            ("200.lük banknot", "iki yüzlük banknot"),
            ("5.lik damacana", "beşlik damacana"),
            ("Mart'ın 2.sinde ödeyin.", "Martın ikisinde ödeyin."),
            ("Ocak ayının 20.sinde ekstre kesilir.", "Ocak ayının yirmisinde ekstre kesilir."),
            ("Ayın 2.sinden 7.sine kadar açığız.", "Ayın ikisinden yedisine kadar açığız."),
            ("Mayısın 6.sında", "Mayısın altısında"),
            ("No:12.daire 5", "No:on ikidaire beş"),
            ("Kat 2.daire 5", "Kat ikidaire beş"),
            ("Borcunuz 1.250.lütfen ödeyin.", "Borcunuz bin iki yüz ellilütfen ödeyin."),
            ("Onay kodunuz 907.bu kodu paylaşmayın.", "Onay kodunuz dokuz yüz yedibu kodu paylaşmayın."),
            ("Paket 500.gr ağırlığında.", "Paket beş yüzgram ağırlığında."),
            ("10.kişi geldik", "onkişi geldik"),
            ("Kapı No 12., Kadıköy", "Kapı No on iki., Kadıköy"),
            ("Türk Dili, C. 3., s. 45", "Türk Dili, C. üç., s. kırk beş"),
            ("Üst üste 3.su faturası", "Üst üste üçsu faturası"),
            ("No: 8 İnci Sokak", "No: sekiz İnci Sokak"),
            ("No: 34 İncirli Caddesi", "No: otuz dört İncirli Caddesi"),
            ("No: 10 Uncular Caddesi", "No: on Uncular Caddesi"),
            ("KOLYEDE 5 İNCİ VAR", "KOLYEDE beş İNCİ VAR"),
            ("Maçın 90+3'üncü dakikasında", "Maçın doksan artı üçüncü dakikasında"),
            ("3 - 5'inci sınıflar", "üç beşinci sınıflar"),
            ("5.,5 lira", "beş lira elli kuruş"),
            ("5.-8. Kasım", "beş.-sekiz. Kasım"),
            ("27.TBMM", "yirmi yeditebememe"),
            ("2.yıldır bekliyorum", "ikiyıldır bekliyorum"),
            ("5.yıldız", "beşyıldız"),
            ("rapor 3.odt", "rapor üçodt"),
            ("İlk 3.gün ücretsiz", "İlk üçgün ücretsiz"),
            ("Son 5.dakika", "Son beşdakika"),
            ("Fırını 180.derecede ısıtın", "Fırını yüz seksenderecede ısıtın"),
            ("Madde 5.fıkra 2", "Madde beşfıkra iki"),
            ("s. 45., 46.", "s. kırk beş., kırk altı."),
            ("Temmuz 22.sine kadar", "Temmuz yirmi ikisine kadar"),
            ("Belleten, C. 12., s. 45", "Belleten, C. on iki., s. kırk beş"),
            ("Her ay 20.sinde ekstre kesilir.", "Her ay yirmisinde ekstre kesilir."),
            ("Faturanızı en geç 20.sine kadar ödeyin.", "Faturanızı en geç yirmisine kadar ödeyin."),
            ("Eylül'de 20.sine kadar", "Eylülde yirmisine kadar"),
            ("Gecenin 2.sinde aradılar.", "Gecenin ikisinde aradılar."),
            ("3 kişiden 2.si geldi.", "üç kişiden ikisi geldi."),
            ("Halkın yüzde 42.si oy verdi.", "Halkın yüzde kırk ikisi oy verdi."),
            ("Son 15 maçın 12.sini kazandı.", "Son on beş maçın on ikisini kazandı."),
            ("5.lik damacana aldım.", "beşlik damacana aldım."),
            ("100.lük sistemde 85 aldı.", "yüzlük sistemde seksen beş aldı."),
            ("6.lık kupa seti", "altılık kupa seti"),
            ("Bir 200.lüğü bozar mısınız?", "Bir iki yüzlüğü bozar mısınız?"),
            ("50.likle ödedim.", "ellilikle ödedim."),
            ("Şiirin son 4.lüğü", "Şiirin son dörtlüğü"),
            ("Son saniye 3.lüğü", "Son saniye üçlüğü"),
            ("Moda Cad. No.12.daire 5 Kadıköy", "Moda caddesi No.on ikidaire beş Kadıköy"),
            ("Numara:12.daire 5", "Numara:on ikidaire beş"),
            ("Atatürk Cad. 12.daire 5", "Atatürk caddesi on ikidaire beş"),
            ("Moda Cad. No. 12., Kadıköy", "Moda caddesi numara on iki., Kadıköy"),
            ("Türk Dili, Sayı 12., s. 45", "Türk Dili, Sayı on iki., s. kırk beş"),
            ("CMK 231., TCK 62.", "cemeka iki yüz otuz bir., teceka altmış iki."),
            ("s. 45., 46., 47.", "s. kırk beş., kırk altı., kırk yedi."),
            ("Sorular 3., 5., 7.", "Sorular üç., beş., yedi."),
            ("Kira 15.000., aidat 1.000 TL.", "Kira on beş bin., aidat bin lira."),
            ("Yaş 34., boy 180., kilo 75.", "Yaş otuz dört., boy yüz seksen., kilo yetmiş beş."),
            ("30.gün içinde iade edebilirsiniz.", "otuzgün içinde iade edebilirsiniz."),
            ("3.ayda bir ödeme", "üçayda bir ödeme"),
            ("2.yıl garanti", "ikiyıl garanti"),
            ("2025.yılında başladı.", "iki bin yirmi beşyılında başladı."),
            ("borcum 350.hafta sonu öderim", "borcum üç yüz ellihafta sonu öderim"),
            ("taksit tutarı 450.taksit sayısı 6", "taksit tutarı dört yüz ellitaksit sayısı altı"),
            ("Saat 14.ve 15 arası", "Saat on dörtve on beş arası"),
            ("Fatura 2026.Pdf", "Fatura iki bin yirmi altıpe de fe"),
            ("Tablo 3. - 8. sınıf matematik başarısı", "Tablo üç. - sekizinci sınıf matematik başarısı"),
            ("Madde 5. - 2. fıkra uyarınca", "Madde beş. - ikinci fıkra uyarınca"),
            ("Kat 3. - 12. dairede oturuyoruz.", "Kat üç. - on ikinci dairede oturuyoruz."),
            ("Kaç puan? 85. - 2. sırada kim var?", "Kaç puan? seksen beş. - ikinci sırada kim var?"),
            ("100. - 150. lira arası", "yüz. - yüz elli lira arası"),
            ("Sınav 3.-5. Sonra gelin.", "sınav üç.-beş. Sonra gelin."),
            ("Kolye 5 inciden oluşuyor.", "Kolye beş inciden oluşuyor."),
            ("Kolyenin 5 incisi eksik.", "Kolyenin beş incisi eksik."),
            ("Kolyede 5 inci, 3 incir yaprağı var.", "Kolyede beş inci, üç incir yaprağı var."),
            ("Sıralamada 10'uncudaki takım", "Sıralamada onuncudaki takım"),
            ("Listenin 10'uncusundaki isim", "Listenin onuncusundaki isim"),
            ("Takım 10'uncuyken", "Takım onuncuyken"),
            ("1.lik, 5.lik ve 10.luk damacana", "birlik, beşlik ve onluk damacana"),
            ("10 okulun 6.sı yıkıldı.", "on okulun altısı yıkıldı."),
            ("81 ilin 20.sinde kar yağışı var.", "seksen bir ilin yirmisinde kar yağışı var."),
            ("1453.yılında fethedildi", "bin dört yüz elli üçyılında fethedildi"),
            ("Her gün 5.km'lik yürüyüş", "Her gün beşkilometrelik yürüyüş"),
            ("Puanım 85.aynı kaldı", "Puanım seksen beşaynı kaldı"),
            ("Kira 15.000.oldu", "Kira on beş binoldu"),
            ("notum 70.sınıf ortalaması 60", "notum yetmişsınıf ortalaması altmış"),
            ("2024.sezonu kötü geçti.", "iki bin yirmi dörtsezonu kötü geçti."),
            ("10.dakikada bir otobüs var.", "ondakikada bir otobüs var."),
            ("Günde 2.defa kullanın.", "Günde ikidefa kullanın."),
            ("Kapı No 12., 3. kat", "Kapı No on iki., üçüncü kat"),
            ("Türk Dili, C. 3., 2. baskı", "Türk Dili, C. üç., ikinci baskı"),
            ("TCK md. 12., 3. fıkra", "teceka md. on iki., üçüncü fıkra"),
            ("s. 5.-8., 12", "s. beş.-sekiz., on iki"),
            ("%5.si", "yüzde beş.si"),
            ("1.5.si", "bir virgül beş.si"),
            ("3.kat@ornek.com", "üç nokta kat et ornek nokta kom"),
            ("Yaşı 12.sınıf 3", "Yaşı on ikisınıf üç"),
            ("Yarışta 6'ncıyken", "Yarışta altıncıyken"),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)

    def test_cumle_sonundan_sonra_kisaltma(self):
        """Sonraki kelime okunurken küçük harfe dönse de cümle sonu olduğu belli olan sayı asıl sayı kalır."""
        for metin, okunus in [
            ("Doluluk yüzde 31. İSKİ açıkladı.", "Doluluk yüzde otuz bir. iski açıkladı."),
            ("Kişi sayısı 8. Dr. Ali Bey sizi arayacak.", "Kişi sayısı sekiz. doktor Ali Bey sizi arayacak."),
            ("Odada 3 kişi, masada 5. Dr. Ali geldi.", "Odada üç kişi, masada beş. doktor Ali geldi."),
            ("Büyüklük 4,7. AFAD duyurdu.", "Büyüklük dört virgül yedi. afad duyurdu."),
            ("KALAN DAKİKANIZ: 140. DÖNEM SONU", "kalan DAKİKANIZ: yüz kırk. dönem sonu"),
            ("TAKİP NO: 770215. BÖLGE MERKEZİ", "takip neo: yedi yüz yetmiş bin iki yüz on beş. bölge MERKEZİ"),
            ("1. SMS 2. KDV", "bir. esemes iki. katma değer vergisi"),
            ("Baskı 2009. ISBN", "Baskı iki bin dokuz. ısebene"),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)

    def test_kisaltmadan_once_sira(self):
        for metin, okunus in [
            ("Vaka sayısı 3. COVID dalgasında arttı.", "Vaka sayısı üçüncü kovid dalgasında arttı."),
            ("SINAV NOTLARI 9. SINIF", "sınav NOTLARI dokuzuncu sınıf"),
            ("Türkiye'de yaşanan 2. COVID dalgası", "Türkiyede yaşanan ikinci kovid dalgası"),
            ("1. TBMM'nin açılışı, 2. TBMM binası", "birinci tebememenin açılışı, ikinci tebememe binası"),
            ("100.000. TOGG banttan indi.", "yüz bininci togg banttan indi."),
            ("Türkiye'nin 9. Prof. Dr. unvanlı bakanı", "Türkiyenin dokuzuncu profesör doktor unvanlı bakanı"),
            ("Trump 47. ABD Başkanı seçildi.", "Trump kırk yedinci abede Başkanı seçildi."),
            ("Hastaya 2. MR istendi.", "Hastaya ikinci emar istendi."),
            ("Adresiniz 3. Cad. numara 5.", "Adresiniz üçüncü caddesi numara beş."),
            ("ATATÜRK MAHALLESİ 1920. SOKAK", "ATATÜRK MAHALLESİ bin dokuz yüz yirminci sokak"),
            ("42. TÜYAP Kitap Fuarı", "kırk ikinci tüyap Kitap Fuarı"),
            ("9. Dr. Fazıl Küçük Oyunları", "dokuzuncu doktor Fazıl Küçük Oyunları"),
            ("7. SINIF ÖĞRENCİLERİ", "yedinci sınıf ÖĞRENCİLERİ"),
            ("1. DÖNEM 2. SINAV", "birinci dönem ikinci sınav"),
            ("1. TARAF KİRACI, 2. TARAF KİRALAYAN", "birinci taraf KİRACI, ikinci taraf KİRALAYAN"),
            ("Tutar 1.250. TL", "Tutar bin iki yüz elli lira"),
        ]:
            with self.subTest(metin=metin):
                self.assertEqual(normalize(metin), okunus)


if __name__ == "__main__":
    unittest.main()

"""
Türkçe sayı okuma — tek yer, tek kaynak.

Hem ``normalize.py`` hem ``cografi.py`` buna dayanır. Ayrı bir modülde
durmasının sebebi döngüsel bağımlılığı önlemek: coğrafi kurallar sayı
okumaya muhtaç, normalizasyon da coğrafi kurallara.

Bağımlılığı yoktur.
"""
from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation
from typing import Union

BIRLER = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ONLAR = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
GRUPLAR = ["", "bin", "milyon", "milyar", "trilyon", "katrilyon", "kentilyon"]

SIRA = {
    "bir": "birinci", "iki": "ikinci", "üç": "üçüncü", "dört": "dördüncü", "beş": "beşinci",
    "altı": "altıncı", "yedi": "yedinci", "sekiz": "sekizinci", "dokuz": "dokuzuncu",
    "on": "onuncu", "yirmi": "yirminci", "otuz": "otuzuncu", "kırk": "kırkıncı",
    "elli": "ellinci", "altmış": "altmışıncı", "yetmiş": "yetmişinci",
    "seksen": "sekseninci", "doksan": "doksanıncı", "yüz": "yüzüncü",
    "bin": "bininci", "milyon": "milyonuncu", "milyar": "milyarıncı", "sıfır": "sıfırıncı",
    "trilyon": "trilyonuncu", "katrilyon": "katrilyonuncu", "kentilyon": "kentilyonuncu",
}

#: Harflerin Türkçe okunuşu. Kısaltma, IBAN, pafta kodu ve alan adı
#: uzantısı ("tr" -> "tere") hep bu tabloyu kullanır (bitişik okunuş: harfleri_oku).
HARF_OKUNUSU = {
    "A": "a", "B": "be", "C": "ce", "Ç": "çe", "D": "de", "E": "e", "F": "fe", "G": "ge",
    # K: kısaltmalarda yaygın okunuş "ka" (KDV → ka de ve, PKK → pe ka ka); TDK alfabesinde "ke".
    "Ğ": "yumuşak ge", "H": "he", "I": "ı", "İ": "i", "J": "je", "K": "ka", "L": "le",
    "M": "me", "N": "ne", "O": "o", "Ö": "ö", "P": "pe", "R": "re", "S": "se", "Ş": "şe",
    "T": "te", "U": "u", "Ü": "ü", "V": "ve", "Y": "ye", "Z": "ze",
    # Türk alfabesinde olmayan ama kısaltmalarda geçen harfler
    "Q": "kü", "W": "çift ve", "X": "iks",
}

Sayi = Union[int, float, str, Decimal]


def turkce_buyuk(s: str) -> str:
    """Türkçe kurallarıyla büyük harfe çevirir: "i" -> "İ", "ı" -> "I"."""
    return s.replace("i", "İ").replace("ı", "I").upper()


def turkce_kucuk(s: str) -> str:
    """Türkçe kurallarıyla küçük harfe çevirir: "İ" -> "i", "I" -> "ı"."""
    return s.replace("İ", "i").replace("I", "ı").lower()


def harf_oku(harf: str) -> str:
    """Tek harfi okur: "K" -> "ka", "ğ" -> "yumuşak ge". Bilinmeyen harf küçülür."""
    return HARF_OKUNUSU.get(turkce_buyuk(harf), turkce_kucuk(harf))


def harfleri_oku(kelime: str) -> str:
    """Kısaltmayı harf harf, tek sözcük gibi bitişik okur: "TBMM" -> "tebememe", "TR" -> "tere". İki sözcüklü harf
    adı ve ünsüzle biten harf adının ardı ayrı kalır ("AĞ" -> "a yumuşak ge", "XQ" -> "iks kü"). 0.1.5'e kadar harf
    adları boşlukla ayrıydı ("te be me me"); ses modeli ayrık harf adlarında ünlüleri yutuyordu ("tbmmede", "ap elli"),
    bitişikte okunuş denetiminde takılan 21 → 5 / 72."""
    okunus = ""
    for h in kelime:
        o = harf_oku(h)
        if okunus and okunus[-1] not in "aeıioöuü ":
            okunus += " "
        okunus += f" {o} " if " " in o else o
    return " ".join(okunus.split())


def _tamsayi(deger: Sayi) -> int:
    """JavaScript'teki ``Math.trunc(Number(x))`` karşılığı: sıfıra doğru keser."""
    if isinstance(deger, bool):
        return int(deger)
    if isinstance(deger, int):
        return deger
    if isinstance(deger, (float, Decimal)):
        return int(deger)
    metin = str(deger).strip()
    if not metin:
        return 0
    try:
        return int(Decimal(metin))
    except InvalidOperation as hata:
        raise ValueError(f"Sayı değil: {deger!r}") from hata


def _uclu(n: int) -> str:
    parcalar = []
    yuz, kalan = divmod(n, 100)
    if yuz == 1:
        parcalar.append("yüz")                      # "bir yüz" denmez
    elif yuz > 1:
        parcalar += [BIRLER[yuz], "yüz"]
    on, bir = divmod(kalan, 10)
    if on:
        parcalar.append(ONLAR[on])
    if bir:
        parcalar.append(BIRLER[bir])
    return " ".join(parcalar)


def sayi_oku(deger: Sayi) -> str:
    """Tam sayıyı Türkçe okur. 1000 -> "bin", 1000000 -> "bir milyon".

    Ondalıklı değer verilirse kesir kısmı atılır (sıfıra doğru keser).
    Kentilyondan büyük sayılar rakam rakam okunur.
    """
    n = _tamsayi(deger)
    if n == 0:
        return "sıfır"
    onek = "eksi " if n < 0 else ""
    n = mutlak = abs(n)

    gruplar = []
    while n > 0:
        n, kalan = divmod(n, 1000)
        gruplar.append(kalan)
    if len(gruplar) > len(GRUPLAR):
        # Adı olmayan büyüklük: sayı olarak okumak anlamsız, kod gibi okunur.
        return onek + rakamlari_tek_tek(str(mutlak))

    parcalar = []
    for i in range(len(gruplar) - 1, -1, -1):
        grup = gruplar[i]
        if grup == 0:
            continue
        if i == 1 and grup == 1:
            parcalar.append("bin")                  # "bir bin" denmez
        else:
            parcalar.append(_uclu(grup))
            if i > 0:
                parcalar.append(GRUPLAR[i])
    return onek + " ".join(parcalar)


def sira_oku(n: Sayi) -> str:
    """3 -> "üçüncü", 21 -> "yirmi birinci", 100 -> "yüzüncü"."""
    kelimeler = sayi_oku(n).split(" ")
    son = kelimeler[-1]
    kelimeler[-1] = SIRA.get(son, son + "ıncı")
    return " ".join(kelimeler)


def ondalik_oku(tam: Sayi, kesir: str) -> str:
    """3,14 -> "üç virgül on dört"; 3,05 -> "üç virgül sıfır beş"; 3,50 -> "üç virgül elli".

    Kesir yazıldığı gibi okunur. Baştaki sıfırlar tek tek "sıfır" diye okunur; atılsalardı 3,05 ile 3,5 aynı
    duyulurdu. Sondaki sıfırlar 0.1.11'e dek atılıyordu: "999,90 liralık" "virgül dokuz" okunuyor, dinleyen ve
    tanıyıcı 999,9 duyuyordu (COSMOS ölçümü, 21.11.2026).
    """
    temiz = kesir if kesir.strip("0") else "0"
    bas_sifir = len(temiz) - len(temiz.lstrip("0"))
    if bas_sifir and temiz.strip("0"):
        kesir_okunusu = " ".join(["sıfır"] * bas_sifir + [sayi_oku(temiz[bas_sifir:])])
    else:
        kesir_okunusu = sayi_oku(temiz)
    return f"{sayi_oku(tam)} virgül {kesir_okunusu}"


def rakamlari_tek_tek(s: str) -> str:
    """"1250" -> "bir iki beş sıfır". Kod, kimlik ve koordinat kesirleri için."""
    return " ".join(sayi_oku(k) for k in s if k.isdigit())


def sayiyi_coz(s: str) -> int:
    """"1.250" -> 1250 (binlik ayırıcı nokta ve boşluklar atılır)."""
    return int(re.sub(r"[.\s]", "", s) or "0")


def saat_oku(saat: str, dakika: str) -> str:
    """("14", "30") -> "on dört otuz", ("14", "05") -> "on dört sıfır beş", ("09", "00") -> "dokuz".
    Tek haneli dakikada "sıfır" şart: 10:01 aksi halde "on bir" okunur, yani saat 11."""
    s = "sıfır sıfır" if int(saat) == 0 else sayi_oku(saat)
    d = int(dakika)
    if d == 0:
        return s                                     # 09:00 -> "dokuz", ekiyle "dokuzda"
    return f"{s} sıfır {sayi_oku(d)}" if d < 10 else f"{s} {sayi_oku(d)}"


def tam_sayi_oku(sayi: str, sifir_oku: bool = True) -> str:
    """"1.250" -> "bin iki yüz elli"; baştaki sıfırlar okunur: "042" -> "sıfır kırk iki", "007" -> "sıfır sıfır
    yedi" (kod ve numarada sıfır düşüyordu: "TR-042" -> "tere kırk iki", 17.11.2026). Tek "0", binlik ayırıcılı
    yazım ve sifir_oku=False (normalize: "/"den sonra, "15/03" günü ayı) değişmez."""
    sayi = re.sub(r"\.$", "", sayi)
    sifir = len(sayi) - len(sayi.lstrip("0"))
    if sifir_oku and sifir and len(sayi) > 1 and "." not in sayi:
        return " ".join(["sıfır"] * sifir + ([sayi_oku(int(sayi[sifir:]))] if sayi[sifir:] else []))
    return sayi_oku(sayiyi_coz(sayi))


_UNLULER = "aeıioöuü"
_ROMA_DEGER = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roma_coz(rakam: str) -> int:
    """"XIV" -> 14. Geçerlilik denetimi yapmaz; desen zaten yalnızca geçerlileri yakalar."""
    toplam = 0
    for i, h in enumerate(rakam):
        deger = _ROMA_DEGER[h]
        sonraki = _ROMA_DEGER[rakam[i + 1]] if i + 1 < len(rakam) else 0
        toplam += -deger if deger < sonraki else deger
    return toplam


def eki_uydur(kelime: str, ek: str) -> str:
    """Eki kelimeye ünlü ve ünsüz uyumuyla uydurur: ("lira", "den") -> "dan", ("kuruş", "den") -> "tan",
    ("kuruş", "yi") -> "u" (ünsüzle biten kelimede kaynaştırma harfi düşer), ("lira", "lik") -> "lık"."""
    ek = turkce_kucuk(ek)
    son = next((c for c in reversed(kelime) if c in _UNLULER), "e")
    kalin, yuvarlak = son in "aıou", son in "oöuü"
    if kelime[-1] not in _UNLULER:
        if len(ek) > 1 and ek[0] in "yns" and ek[1] in _UNLULER:
            ek = ek[1:]
        if kelime[-1] in "fstkçşhp" and ek[0] in "dc":
            ek = {"d": "t", "c": "ç"}[ek[0]] + ek[1:]
    cikti = []
    for h in ek:
        if h in "ea":
            h, yuvarlak = ("a" if kalin else "e"), False
        elif h in "ıiuü":
            h = {(True, True): "u", (True, False): "ı", (False, True): "ü", (False, False): "i"}[(kalin, yuvarlak)]
        elif h in "oö":
            kalin, yuvarlak = h == "o", True
        cikti.append(h)
    return "".join(cikti)


def roma_ekli_oku(deger: int, ek: str = "", sira: bool = False) -> str:
    """Roma rakamının değeri + kesmeden sonraki ek: (4, "e") -> "dörde", (3, "te") -> "üçte", (14, "ün", sira=True) ->
    "on dördüncünün". Ünlüyle biten okunuşa ünlüyle başlayan ek: ilgi eki "n", ötekiler "y" alır; ünlüden sonra
    "t" "d" olur; "dört" yumuşar."""
    okunus = sira_oku(deger) if sira else sayi_oku(deger)
    if okunus.endswith("dört") and ek[:1].lower() in _UNLULER:
        okunus = okunus[:-1] + "d"
    return ek_ekle(okunus, ek)


def ek_ekle(okunus: str, ek: str) -> str:
    """Kesmeden sonraki eki, başka bir yazıma göre yazılmış olsa da okunuşa ekler: ("yirmi beş avro", "e") ->
    "… avroya" (€25'e), ("beş dolar", "te") -> "… dolarda" ($5'te). Ünlüyle biten okunuşa ünlüyle başlayan ek: ilgi
    eki "n", ötekiler "y" alır; sert olmayan sesten sonra "t" "d", "ç" "c" olur."""
    ek = turkce_kucuk(ek)
    if not ek:
        return okunus
    if okunus.endswith("dört") and ek[0] in _UNLULER:
        okunus = okunus[:-1] + "d"                   # "7/24'e" -> "yedi yirmi dörde"
    if okunus[-1] in _UNLULER and ek[0] in _UNLULER:
        ek = ("n" if re.match(r"[ıiuü]n(?![aeıioöuü])", ek) else "y") + ek
    elif okunus[-1] not in "fstkçşhp" and ek[0] in "tç":
        ek = {"t": "d", "ç": "c"}[ek[0]] + ek[1:]
    return okunus + eki_uydur(okunus.split()[-1], ek)


#: Kalın ünlüler — ek uyumu için.
_KALIN = set("aıou")
_INCE = set("eiöü")
#: "Fıstıkçı Şahap" — bu ünsüzlerden sonra ekin "d"si "t" olur.
_SERT = set("çfhkpsşt")


def bulunma_eki(kelime: str) -> str:
    """Bulunma ekini ünlü ve ünsüz uyumuna göre seçer.

    "beş" -> "te", "altı" -> "da", "yüz" -> "de", "kırk" -> "ta".
    Kesirlerde ("dörtte üç") ve ölçekte ("milyonda bir") kullanılır.
    """
    kucuk = turkce_kucuk(kelime)
    unlu = next((h for h in reversed(kucuk) if h in _KALIN or h in _INCE), "e")
    sert = bool(kucuk) and kucuk[-1] in _SERT
    return ("t" if sert else "d") + ("a" if unlu in _KALIN else "e")


# --------------------------------------------------------------------------
# Para: lira, dolar, avro, sterlin (normalize adım 12)
# --------------------------------------------------------------------------

#: Para birimi yazımı -> (birim, alt birim). "Avro" TDK yazımı ve resmî kullanım ("euro" değil).
PARA_BIRIMLERI = {
    "₺": ("lira", "kuruş"), "TL": ("lira", "kuruş"), "lira": ("lira", "kuruş"),
    "$": ("dolar", "sent"), "USD": ("dolar", "sent"), "dolar": ("dolar", "sent"),
    "€": ("avro", "sent"), "EUR": ("avro", "sent"), "avro": ("avro", "sent"),
    "£": ("sterlin", "peni"), "GBP": ("sterlin", "peni"), "sterlin": ("sterlin", "peni"),
}
_PARA_EKI = r"(?:['’]([a-zA-ZçğıöşüÇĞİÖŞÜ]+))?"
# Ardında birim: "1.250,50 TL", "2450.75 $", "25 €'ya". Kesmeden sonraki ek yazılan birime göredir (TL'den = "tele"
# göre); okunuşta son sözcüğe uydurulur.
_PARA_ARDINDA = re.compile(r"\b([\d.]+?)(?:,(\d{1,2}))?\s?(₺|[$€£]|(?:TL|USD|EUR|GBP|lira|dolar|avro|sterlin)\b)"
                           + _PARA_EKI, re.ASCII)
# Önünde simge: "$100", "€1.250,50", "$2,450.75" (İngilizce yazım), "£5'a"
_PARA_ONUNDE = re.compile(r"(?<![\w$€£₺])([$€£₺])\s?(\d(?:[\d.,]*\d)?)" + _PARA_EKI)
_INGILIZCE_TUTAR = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?")
# Önünde simge, ardında ölçek: "₺10,7 milyon", "$1,5 milyar", "₺3 milyar 750 milyon", "₺5 milyarlık". Birim ölçekten
# sonra söylenir; virgül ondalıktır, kuruş değil. Ardından bir sayı daha gelirse ("₺10 bin 500") dokunulmaz.
_OLCEK = r"(?i:bin|milyon|milyar|trilyon)"
_PARA_ONUNDE_OLCEKLI = re.compile(
    r"(?<![\w$€£₺])([$€£₺])\s?(\d(?:[\d.,]*\d)?\s+" + _OLCEK + r"(?:\s+\d(?:[\d.,]*\d)?\s+" + _OLCEK + r")*)"
    r"(?:['’]?([a-zçğıöşü]+))?(?!\w|\s+\d)")


def tutar_oku(tam: str, kurus: str, birim: str, ek: str = "") -> str:
    """("1.250", "5", "TL") -> "bin iki yüz elli lira elli kuruş", ("2450.75", "", "$") -> "iki bin dört yüz elli
    dolar yetmiş beş sent", ("0", "99", "€") -> "doksan dokuz sent" (sıfır ana birim söylenmez)."""
    ana, alt = PARA_BIRIMLERI[birim]
    # "2450.75 TL": noktadan sonra 1-2 rakam binlik grup olamaz, İngilizce usulü kuruştur (önceden 245.075 lira)
    noktali = re.fullmatch(r"(\d+)\.(\d{1,2})", tam)
    if noktali and not kurus:
        tam, kurus = noktali.groups()
    if kurus and len(kurus) == 1:
        kurus += "0"  # "1,5 TL" bir lira elli kuruştur, beş kuruş değil
    deger = sayiyi_coz(tam)
    cikti = f"{sayi_oku(deger)} {ana}"
    if kurus and int(kurus):
        cikti = (f"{cikti} " if deger else "") + f"{sayi_oku(kurus)} {alt}"
    return ek_ekle(cikti, ek)


def _onunde_oku(e: re.Match) -> str:
    birim, tutar, ek = e.group(1), e.group(2), e.group(3) or ""
    if _INGILIZCE_TUTAR.fullmatch(tutar):
        tam, _, kurus = tutar.replace(",", "").partition(".")
    else:
        tam, _, kurus = tutar.rpartition(",") if "," in tutar else (tutar, "", "")
    if not re.fullmatch(r"[\d.]+", tam):
        return e.group(0)
    if len(kurus) > 2:  # "$3,14159": tutar değil ondalık sayı
        okunus = f"{ondalik_oku(sayiyi_coz(tam), kurus)} {PARA_BIRIMLERI[birim][0]}"
        return ek_ekle(okunus, ek)
    return tutar_oku(tam, kurus, birim, ek)


def para_oku(metin: str) -> str:
    """Tutarları okur: "1.250,50 ₺" -> "bin iki yüz elli lira elli kuruş", "$100'den" -> "yüz dolardan",
    "25 €" -> "yirmi beş avro", "10,5 GBP" -> "on sterlin elli peni"."""
    m = _PARA_ARDINDA.sub(lambda e: tutar_oku(e.group(1), e.group(2) or "", e.group(3), e.group(4) or ""), metin)
    # "₺10,7 milyon" -> "10,7 milyon lira"; sayıyı sonra ondalık ya da tam sayı kuralı okur.
    m = _PARA_ONUNDE_OLCEKLI.sub(lambda e: f"{e.group(2)} {ek_ekle(PARA_BIRIMLERI[e.group(1)][0], e.group(3) or '')}",
                                 m)
    return _PARA_ONUNDE.sub(_onunde_oku, m)


# Numara rakam rakam (07.12.2026, tr-tts-norm-bench): "Başvuru numaranız 20261114" büyük sayı ("yirmi milyon…") okunuyordu.
# "numara" sözcüğünden hemen sonra gelen ve en az 5 rakamlı ya da boşluk/tireyle gruplu dizi; gruplar virgülle ayrılır
# ("7340 1129 58" → "yedi üç dört sıfır, bir bir iki dokuz, beş sekiz"). Kapı ve daire numarası gibi kısa sayılar değişmez.
_NUMARA = re.compile(r"\b(numara(?:sı|nız|nızı|mız|mızı|yı|m|n|)\s*:?\s+)(\d+(?:[ \t]?[-–][ \t]?\d+|[ \t]\d+)*)(?![\d.,]\d|\d)",
                     re.IGNORECASE)


def _numara_oku(e: re.Match) -> str:
    gruplar = re.findall(r"\d+", e.group(2))
    if len(gruplar) == 1 and len(gruplar[0]) < 5:
        return e.group(0)
    return e.group(1) + ", ".join(rakamlari_tek_tek(g) for g in gruplar)


def numaralari_oku(metin: str) -> str:
    """"Müşteri numaranız 004512" -> "Müşteri numaranız sıfır sıfır dört beş bir iki"."""
    return _NUMARA.sub(_numara_oku, metin)


# --------------------------------------------------------------------------
# Sıra sayısının öteki yazımları (normalize adım 2b): "7.sınıf", "3.sü", "3 üncü", "1., 2. ve 3.", "5.-8."
# --------------------------------------------------------------------------

_SAYI = r"([1-9]\d{0,2}(?:\.\d{3})+|[1-9]\d*)"
_ONU = r"(?<![\w%₺$€£/])(?<!\d[.,])"
_AD_EKI = (r"(?:l[ae]r)?(?:[ıiuü][mn][ıiuü]z|s?[ıiuü])?(?:n?[dt][ae](?:n|ki\w*|y[ıi][mz]|s[ıi]n(?:[ıi]z)?|d[ıi]r)?"
           r"|n?[ıiuü]n|[yn]?[ae]|[yn]?[ıiuü]|yl[ae])?")
_AY_ADI = r"(?:oca[kğ]|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralı[kğ])"
# "7.sınıf", "90.dakikada", "22.ve 23.": bitişik kelime yalnız bu listedeyse sıra sayısı sayılır. Liste kapalıdır, çünkü
# başka kelime çoğu kez sayının eki, birim ya da yeni cümledir ("ayın 15.inde", "5.kg", "borcunuz 250.lütfen").
_SIRA_ADI = re.compile(
    r"(?!ayn[aı]|turna|yarına)"
    r"(?:(?:sınıf|sıra|kat|dakika|hafta|gün|ay|yıl|yüzyıl|binyıl|yy|dönem|sezon|lig|tur|gru[pb]|maç|gol|set|yarı|raunt"
    r"|çeyre[kğ]|eta[pb]|bölüm|madde|fıkra|ben[td]|kısım|kısm|cil[td]|baskı|sayı|sayfa|paragraf|ünite|ders|sınav"
    r"|kita[pb]|seri|nesil|kuşa[kğ]|taksit|soka[kğ]|cadde|bölge|daire|basama[kğ]|kademe|seviye|derece|aşama|adım|sefer"
    rf"|defa|kez|kere|el|olimpiyat|gişe|doz){_AD_EKI}|ol(?:du\w*|muş\w*|arak|an)"
    r"|(?:ve|veya|ya da|ile|ila|ilâ)(?=\s+\d+\.(?!\d))|km(?=['’](?!l)))(?!\w)")
_BITISIK = re.compile(_ONU + _SAYI + r"\.(?=([^\W\d_]{2,})(?!\w|@|\.[a-zçğıöşü]))")
_DOSYA = re.compile(r"(?:pdf|docx?|xlsx?|pptx?|jpe?g|png|gif|zip|rar|txt|csv)$", re.I)
# Bitişik yazımda sayıyı miktar yapan devam: "30.gün içinde", "3.ayda bir", "2.yıl garanti", "12.daire 5, Kadıköy"
_MIKTAR = re.compile(
    r"(?:gün|ay|yıl|hafta|dakika)\s+(?:içinde|sonra|önce|boyunca|garanti|vade|ücretsiz|taahhüt|süre|kaldı|geçti)"
    r"|(?:gün|ay|yıl|hafta|dakika)d[ae]\s+bir\b|hafta\s+(?:sonu|içi)"
    r"|(?:kat|daire|blok|madde|fıkra|ben[td]|bölüm|cilt|sayı|sayfa|ders|sıra)\s*(?::\s*)?\d+"
    r"(?![\d'’]|[.,:-]\w|\.?\s+[a-zçğıöşü])")
# Önündeki söz sayıyı numara ya da miktar yapıyorsa sıra sayısı değildir: "No:12.daire 5", "Tablo 3. - 8. sınıf",
# "ilk 3.gün". "3.kat 5.daire"deki kat ise kendi sıra sayısını almıştır.
_NUMARA_ADI = re.compile(
    r"(?<!\d\.)(?<!\d\.\s)(?<!\w)(?:no\.?|numara|kat|daire|kapı|oda|peron|koltuk|madde|cilt|sayı|bölüm|sayfa|tablo"
    r"|şekil|grafik|resim|ek|sezon|ünite|salon|saat|yaş\w*|yüzde|ilk|son|her|toplam|en az|en çok"
    r"|günde|haftada|ayda|yılda)\s*:?\s*$")
_ETIKET = re.compile(r"\b(?:[^\W\d_]|md|mad|sf|ss|sy|cad|mah|sk|sok|dk)\.\s*$")        # "C. 3., 2. baskı", "s. 5.-8."

# "3üncü", "4'ncü", "3 üncü", "68. nci", "2.ci", "2ci"
_NC = r"[ıiuü]?nc[ıiuü]"
_SIRA_EKLI = re.compile(
    _ONU + _SAYI + rf"(\.?['’]?(?:{_NC}|c[ıiuü])|\.? {_NC})"
    r"(s[ıiuü]\w{0,7}|l[ıiuü][kğ]\w*|l[ae]r\w*|[dt][ae]\w{0,3}|y\w{1,3}|n[ıiuü]n)?(?!\w)")
# "Kolyede 5 inci var": ayrı "inci" yalnız madde, sınıf gibi bir addan önce ya da "5 inci ve 6 ncı" dizisinde ektir
_INCI_EK = re.compile(
    r"\s+(?:madde|fıkra|ben[dt]|bölüm|kısım|kısm|sınıf|cümle|paragraf|dönem|yüzyıl|derece|sıra|kat|gün|yıl)"
    rf"{_AD_EKI}(?!\w)|(?:,|\s+(?:ve|veya|ile|ila|ilâ))\s+\d+\s?['’]?{_NC}(?!\w)")
# "3.sü", "1.'sinde", "1.liği". İki biçim asıl sayıyla da kurulur, onlar için sıralama sözü aranır:
# ünlüyle biten sayı + "si" ("her ay 20.sinde", "3 kişiden 2.si") ve birden büyük sayı + "lik" ("5.lik damacana").
_IYELIK = re.compile(
    _ONU + _SAYI + r"\.['’]?([sS][ıiuü](?:n(?:[ıiuü]n?|[ae]|d[ae](?:n|ki\w*)?)|yl[ae]|yd[ıiuü]|d[ıiuü]r)?"
    r"|[lL][ıiuü](?:ğ\w+|k(?:l[ae]\w*|t[ae]n?)?))(?!\w)")
_YARIS = r"\b(?<!\d\s)(?:türkiye|dünya|avrupa|balkan|olimpiyat|lig|turnuva|şampiyona|yarışma|sıralama|sezon"
_SI_ONCE = re.compile(
    _YARIS + r"|gru[pb]u?|sınıf|okul|il|ilçe|festival|fuar|şenlik|kongre|liste)(?:l[ae]r)?(?:['’]?n?[ıiuü]n)?\s+$")
_SI_SONRA = re.compile(r"\s+(?:düzenlen|gerçekleştiril)")
# Dizide öteki öge sıra sayısıysa bu da öyledir: "1.si pahalı, 2.si küçük", "ligin 3.sü ve 6.sı"
_DIZI = re.compile(r"(?:\b1\.['’]?|\bbirinci)(?:s[iı]|lik)\b|\b[34589]\.['’]?s[ıiuü]\s*(?:,|ve|ile)\s+$")
_LIK_BOY = re.compile(r"\W{1,3}(?:ve\s+)?(?:[4-9]|\d\d+)\.?['’]?l[ıiuü]k")              # "1.lik, 5.lik ve 10.luk"
_LIK_ONCE = re.compile(_YARIS + r")\w*\s+$")
_LIK_SONRA = re.compile(r"(?:\W{1,3}(?:ve\s+)?\d+\.['’]?l[ıiuü]\w+)*\s+(?:gibi\s+)?(?:maç|ödül|kupası|karşılaşma"
                        r"|mücadele|müsabaka|derece|unvan|madalya|kürsü|elde\b|kazan(?:dı|an|mış|ma))")
_LIK_EYLEM = re.compile(r"(?:\s+\d+\.['’]?l[ıiuü]ğ[ae])?\s+(?:yüksel|gerile|yetin|bitir|tamamla|kapat)")

_NOKTALI_ARALIK = re.compile(
    r"(?<![\w.,/–-])([1-9]\d{0,2})\.[ \t]?[-–][ \t]?([1-9]\d{0,2})\."
    rf"(?=,|\s+(?!(?i:{_AY_ADI}|lira|tl|dolar|euro|avro)\b)([^\W\d_]+))")
_CAG = re.compile(r"(?:yüzyıl|binyıl|bin$|asır|yy)")
# "N.," yalnız ardından gelen bir "N. kelime" ile sıra sayısıdır: "1., 2. ve 3. sınıf", ama "Kira 15.000., aidat"
_VIRGULLU = re.compile(r"(?<![\w./%₺$€£])(?<!\d[.,])([1-9]\d{0,2}(?:\.\d{3})*)\.(?=,(?!\d+(?![\d.]))"
                       r"[^!?\n]{0,80}?(?<![\d.])(?<!\d,)\d+(?:\.\d{3})*(?:\.\s+[a-zçğıöşü]|['’][ıiuü]?nc[ıiuü]))")


def _sirali_yaz(sayi: str, kuyruk: str = "") -> str:
    """("3", "sü") -> "3'üncüsü". Sayı rakam kalır ki sonraki kurallar ("90+3", aralık, "C. 3.,") onu görsün."""
    deger = sayiyi_coz(sayi)
    sira = sira_oku(deger)
    ek, uymayan = re.fullmatch(r"(.*?)(ki\w*|ken)?", kuyruk).groups()              # "-ki", "-ken" ses uyumuna girmez
    return f"{sayi}'{sira[len(sayi_oku(deger)):]}{eki_uydur(sira, ek) if ek else ''}{uymayan or ''}"


def _oncesi(e: re.Match) -> str:
    return turkce_kucuk(e.string[max(0, e.start() - 24):e.start()])


def _sonrasi(e: re.Match) -> str:
    return turkce_kucuk(e.string[e.end():e.end() + 40])


def _bitisik_ayir(e: re.Match) -> str:
    kelime, sonra, deger = e.group(2), _sonrasi(e), sayiyi_coz(e.group(1))
    if deger <= 31 and re.fullmatch(_AY_ADI + _AD_EKI, turkce_kucuk(kelime)):
        return e.group(1) + " "                      # "29.ekimde"
    if _SIRA_ADI.match(sonra):
        miktar = (_MIKTAR.match(e.string, e.end()) or _NUMARA_ADI.search(_oncesi(e))
                  or deger > 9 and sonra.startswith("derece")                      # "180.derecede"
                  or deger > 12 and sonra.startswith("sınıf")                      # "notum 70.sınıf ortalaması"
                  or deger > 120 and re.match(r"taksit|hafta|ay|ol", sonra)        # "borcum 350.hafta başı öderim"
                  or 1000 <= deger < 2100 and re.match(r"yıl|sezon|dönem", sonra))  # "2025.yılında"
        return e.group(0) + ("" if miktar else " ")
    # Büyük harfli ad yalnız ayrılır: "100.Yıl", "30.Muğla"
    ad = len(kelime) > 2 and kelime[0].isupper() and kelime[1:].islower() and not _DOSYA.match(kelime)
    return e.group(0) + (" " if ad else "")


def _ekli_yaz(e: re.Match) -> str:
    if e.group(1) + e.group(2).replace("’", "'") == _sirali_yaz(e.group(1)):
        return e.group(0)                            # "10'uncudaki": doğru yazım, sonraki kurallar okur
    if e.group(2).lstrip(".") == " inci" and not (e.group(3) is None and _INCI_EK.match(e.string, e.end())):
        return e.group(0)
    return _sirali_yaz(e.group(1), e.group(3) or "")


def _iyelik_yaz(e: re.Match) -> str:
    sayi, ek, deger = e.group(1), turkce_kucuk(e.group(2)), sayiyi_coz(e.group(1))
    once, sonra = _oncesi(e), _sonrasi(e)
    dizi = deger < 10 and _DIZI.search(once) and not re.search(r"\bay", once)
    if ek[0] == "s":
        if sayi_oku(deger)[-1] in _UNLULER:
            sirali = dizi or _SI_ONCE.search(once) or len(ek) == 2 and _SI_SONRA.match(sonra)
        else:
            sirali = ek != "su" or eki_uydur(sira_oku(deger), ek) == ek            # "3.su faturası"
    else:
        ekli = len(ek) > 3 and (_LIK_ONCE.search(once) or _LIK_EYLEM.match(sonra))
        sirali = deger == 1 and not _LIK_BOY.match(sonra) or deger < 4 and dizi or _LIK_SONRA.match(sonra) or ekli
    return _sirali_yaz(sayi, ek) if sirali else e.group(0)


def _noktali_aralik_yaz(e: re.Match) -> str:
    a, b, ad = int(e.group(1)), int(e.group(2)), e.group(3) or ""
    baslik = ad[:1].isupper() and not _SIRA_ADI.match(turkce_kucuk(ad))            # "3.-5. Sonra gelin"
    cag, once = _CAG.match(ad), _oncesi(e)
    if baslik or not cag and (a > b or _ETIKET.search(once)) or _NUMARA_ADI.search(once):
        return e.group(0)
    return f"{_sirali_yaz(e.group(1))} ile {_sirali_yaz(e.group(2))}"


def _virgullu_yaz(e: re.Match) -> str:
    once = _oncesi(e)
    if _NUMARA_ADI.search(once) or _ETIKET.search(once):
        return e.group(0)
    return _sirali_yaz(e.group(1))


def sira_yazimlarini_ac(metin: str) -> str:
    """Sıra sayısını sonraki kuralların okuduğu biçimde yazar: "7.sınıf" -> "7. sınıf", "3 üncü" -> "3'üncü",
    "3.sü" -> "3'üncüsü", "1., 2. ve 3." -> "1'inci, 2. ve 3.", "5.-8. sıra" -> "5'inci ile 8'inci sıra"."""
    m = _SIRA_EKLI.sub(_ekli_yaz, metin)
    m = _BITISIK.sub(_bitisik_ayir, _IYELIK.sub(_iyelik_yaz, m))
    return _VIRGULLU.sub(_virgullu_yaz, _NOKTALI_ARALIK.sub(_noktali_aralik_yaz, m))

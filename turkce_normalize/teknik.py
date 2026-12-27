"""
Teknik metin — makale, rapor ve belgelerde sık geçen ama genel kuralların yanlış okuduğu yazımlar.

Sorun (03.11.2026, gerçek makalelerden): "Sentinel-2" → "sentinel, iki" (tire duraklama oldu), "Qwen2.5" →
"qweniki virgül beş", "v0.2.1" → "vsıfır nokta…", "10 m" → "on m", "24 kHz" → "khz", "LinkedIn + Medium" → "+"
okunmadı, "LLM" → "le le me". Bu modül normalize()'nin 4. adımından (telaffuz sözlüğü) hemen sonra, sayı
kurallarından önce çalışır:

  1. sürüm: "v0.2.1" → "ve 0 nokta 2 nokta 1"; harfe bitişik noktalı sayı "Qwen2.5" → "Qwen 2 nokta 5"
  2. sözcük içi kısa çizgi boşluk olur: "Sentinel-2" → "Sentinel 2", "e-Devlet" → "e Devlet"
     (sayı aralığı "3-5" ve tarih "2026-03-15" dokunulmadan kalır; onları sonraki kurallar okur)
  3. harf-rakam bitişiği ayrılır: "4o" → "4 o", "GPT4" → "GPT 4" (birim ve terimler hariç: "m2", "wgs84")
  4. sayıdan sonra birim: "10 m" → "10 metre", "24 kHz" → "24 kilohertz", "16 GB" → "16 gigabayt"
  5. simgeler: sözcükler arası "+" → "ve", "→" → virgül, sayılar arası "×" → "çarpı"

Büyük harfli teknik kısaltmaların yerleşik okunuşu TEKNIK_KISALTMALAR'da (kisaltmalari_oku kullanır); İngilizce
teknik terimlerin Türkçe okunuşu TEKNIK_TERIMLER'de (varsayılan telaffuz sözlüğüne katılır).
"""
from __future__ import annotations

import re

#: Harf harf okunduğunda yerleşik okunuştan ayrılan teknik kısaltmalar. Geri kalanı Türkçe harf adlarıyla okunur
#: ("CBS" → "ce be se", "GPU" → "ge pe u"). Ek kesmeden sonra eklenir: "LLM'ler" → "el el emler".
TEKNIK_KISALTMALAR = {
    "LLM": "elelem", "API": "ey pi ay", "AI": "ey ay", "NLP": "en el pi", "ML": "em el", "RAG": "rag",
    "GIS": "cis", "SQL": "es kü el", "HTTP": "ha te te pe", "HTTPS": "ha te te pe es", "GPS": "ce pe es",
    "UI": "yu ay", "UX": "yu eks", "PR": "pi ar", "MIT": "em ay ti", "CC": "si si", "BY": "bay",
    "SA": "es ey", "MOS": "mos", "GGUF": "ce ce yu ef", "ONNX": "oniks", "CUDA": "kuda", "JSON": "ceyson", "WER": "ve e re",
    "SMS": "esemes",       # harf harf "semese": ardından gelen ünlüyle "SMS'e" duyuluyordu (21.11.2026)
    "PIN": "pin",          # harf harf "peıne" okunuyordu
}

#: İngilizce teknik terimler → Türk kulağına doğru gelen yazım (CBS_TERIMLERI ile aynı kural: anahtar küçük harf,
#: değer modelin doğru okuyacağı yazım).
TEKNIK_TERIMLER = {
    # yapay zekâ
    "prompt engineering": "prompt encinıring", "fine-tuning": "fayn tuning", "fine tuning": "fayn tuning",
    "finetuning": "fayn tuning", "benchmark": "bençmark", "dataset": "deyta set", "transformer": "transformır",
    "transformers": "transformırs", "inference": "inferıns", "agent": "eycınt", "agents": "eycınts",
    "reasoning": "riizıning", "open source": "opın sors", "open-source": "opın sors", "deep learning": "dip lörning",
    "machine learning": "maşin lörning", "deepseek": "dipsik", "flash": "fleş", "gemma": "cema", "qwen": "kuven",
    "llama": "lama", "claude": "klod", "gemini": "cemini", "chatgpt": "çet ce pe te", "gpt": "ce pe te",
    "openai": "opın ey ay", "anthropic": "antropik", "hugging face": "haging feys", "huggingface": "haging feys",
    "whisper": "visper", "next": "nekst", "plus": "plas", "common voice": "komın voys", "voice": "voys", "mediaspeech": "midiya spiç", "iot": "ay o ti", "saas": "sas", "lora": "lora", "llms": "el el emler",
    # yazılım
    "python": "paytın", "pytorch": "paytorç", "github": "githab", "docker": "dokır", "pipeline": "payplayn",
    "framework": "freymvörk", "backend": "bekend", "server": "sörvır", "deploy": "diploy", "open": "opın",
    "software": "softver", "hardware": "hardver", "online": "onlayn", "offline": "oflayn", "streaming": "striming",
    "repository": "repozitori", "postgresql": "postgre es kü el", "linux": "linuks", "javascript": "cavaskript",
    "typescript": "tayp skript", "react": "riekt", "node": "nod", "runtime": "rantaym", "pypi": "pay pi ay",
    "pip": "pip", "espeak": "i spik", "tts": "te te se", "stt": "es te te", "g2p": "ce tu pi", "ipa": "i pe a",
    "utmos": "yu ti mos", "wav2vec2": "veyv tu vek tu", "wav2vec": "veyv tu vek", "styletts2": "stayl te te se iki",
    "voxcpm2": "voks ce pe me iki", "readme": "ridmi", "changelog": "çeynclog",
    "turkce": "türkçe",                                  # paket adı "turkce-vurgu"
    "uslup": "üslup", "sinav": "sınav", "plbert": "pe le bert",     # paket adları "turkce-uslup", "turkce-tts-sinav"
    # lisans ve atıf satırları ("Contains modified Copernicus Sentinel data", "© OpenStreetMap katkıda bulunanlar")
    "contains": "kınteyns", "modified": "modifayd", "copernicus": "kopernikus", "openstreetmap": "opın strit mep",
    # platformlar
    "linkedin": "linkdin", "medium": "midyım", "kaggle": "kegıl", "runpod": "ran pod", "colab": "kolab",
    "notebook": "notbuk", "podcast": "podkast", "startup": "startap", "feedback": "fidbek", "workshop": "vörkşop",
}

#: Noktalı sayıdan önce gelince sayının sürüm olduğunu gösteren adlar ("Llama 3.1", "Python 3.12"): nokta okunur.
SURUMLU_ADLAR = {"llama", "lama", "qwen", "kuven", "gemma", "cema", "gpt", "python", "paytın", "claude", "klod",
                 "gemini", "cemini", "mistral", "phi", "deepseek", "dipsik", "glm", "ubuntu", "android", "ios",
                 "windows", "vindovs", "sürüm", "sürümü", "version"}

_UNLULER = set("AEIİOÖUÜ")


def okunabilir(kelime: str) -> bool:
    """4-5 harfli büyük harfli yazım Türkçe sözcük gibi okunabilir mi ("EVREN", "NATO", "TÜİK", "ODTÜ"; harf harf
    okunur: "TBMM", "KPSS", "EPDK", "İETT"). Başta ünsüz kümesi, üç ünsüz yan yana, sonda aynı ünsüz iki kez ya da
    her üç harfte birden az ünlü varsa okunamaz. 03.11.2026: "EVREN" "e ve re e ne" diye harf harf okunuyordu."""
    if not 4 <= len(kelime) <= 5 or not kelime.isalpha() or set(kelime) <= set("IVXLCDM") or len(set(kelime)) < 3:
        return False
    unlu = [c in _UNLULER for c in kelime]
    if sum(unlu) * 3 < len(kelime) or (not unlu[0] and not unlu[1]):
        return False
    if any(not (unlu[i] or unlu[i + 1] or unlu[i + 2]) for i in range(len(kelime) - 2)):
        return False
    return not (not unlu[-1] and kelime[-1] == kelime[-2])


_SURUM = re.compile(r"(?<![^\W\d_])[vV](\d+(?:\.\d+)+)(?![\d.]*\d)")
_HARFE_BITISIK_NOKTALI = re.compile(r"(?<=[A-Za-zÇĞİÖŞÜçğıöşü])(\d+)\.(\d+)(?![\d.,]*\d)")
_ADDAN_SONRA_NOKTALI = re.compile(r"(?<![^\W_])([^\W\d_]+)[ \t]+(\d+)\.(\d+)(?![\d.,]*\d)")
_TIRELI = re.compile(r"[^\s]*[-‐‑][^\s]*")
_HARF = re.compile(r"[^\W\d_]")
#: Ekli eksi sayı ("-5'e"). Aynı yazım konuşma çizgisi, madde imi ya da ayraç da olabilir ("-7'de gel", "Toplantı
#: -3'te"), o yüzden tire yalnız bu kalıplarda eksidir; ötekilerde _tire onu siler. Eşleşen parçadaki her tire eksi
#: olur.
_EKSI_SAYI = r"-(?:[1-9]\d{0,2}(?:\.\d{3})*|0)(?:,\d+)?['’]"
_INCI = r"['’][ıiuü]?nc[ıiuü]"
_OLCU = (r"(?<!\w)(?:(?:hava[ \t]+)?sıcaklı[kğ]\w{0,6}|ısı|hava(?:nın|sı|lar)?|termometre\w{0,6}|dondurucu\w{0,4}"
         r"|averaj\w{0,4}|bakiye(?:m|si|niz)?|büyüme(?:si)?)")
#: "Hava -5'e düştü" eksidir, "Hava -3'e kadar açık" ve "Bakiye -3'e bölündü" değil: ekten sonra öbek bitmeli ya da ilk
#: üç sözden biri ölçüye uymalı. "-5'ti", "-5'lik", "-5'miş" gibi eklerde devam aranmaz.
_IN = r"in(?:di|er|e[cn]|iyor|ebil|miş|ip|ince|in\b|sin|se|mez|me)"
_YON = rf"düş|gerile|{_IN}|ulaş|dayan|yaklaş|yakın|var(?:an|acak|dı|ıyor|ır)|çık|yüksel"
_EKSI_DEVAM = [(re.compile(rf"(?:l[ae]r)?{ek}(?!\w)", re.I),
                re.compile(rf"(?:\s+[^\s,.;:!?-]+){{0,2}}\s+(?:{soz})", re.I))
               for ek, soz in (
                   ("y?[ae]", _YON + "|çek|ayar|getir|sabit|soğu|takıl|alın|çakıl|vur"),
                   ("[dt][ae]", "sabit|kal|seyr|ol[amds]|don|sakla|tut|görün|ölç|bile|gez|göster|takıl|dur[du]|çalış"
                                 "|bulun|eşit|bekle"),
                   ("[dt][ae]n", rf"\+?\d|-\d|aşağı|yukarı|düşük|yüksek|soğuk|sıcak|kötü|sıfır|artı|başl|kurtul"
                                 rf"|{_YON}"),
                   ("y?[ıiuü]", "gör|bul|göster|aş|geç|işaret"),
                   ("n?[ıiuü]n", "alt|üst|üzer"),
               )]
_EKSI_YALIN = re.compile(r"(?:l[ae]r)?(?:y?[dt][ıiuü]|y?m[ıiuü]ş|y?ken|y?s[ae]|y?l[ae]|l[ıiuü][kğ]|l[ıiuü] derece"
                         r"|[dt][ae](?:ki|y))", re.I)
_OBEK_SONU = re.compile(r"\s*(?:[,.;:!?)…/]|$)")
_OLCULU = re.compile(rf"({_OLCU}|(?<!\w)asansörle)[:=]?[ \t]+((?:[^\W\d_]+(?:['’][^\W\d_]+)?[ \t]+){{0,4}})\(?"
                     rf"(?={_EKSI_SAYI})", re.I)
#: "X sıcaklığı" yalnız bunlarla eksi olabilir: "Fırın sıcaklığı -200'e", "suyun sıcaklığı -60'ta" ayraçtır.
_SOGUK_AD = re.compile(r"(?:(?<!\w)(?:hava|dış|gece|sabah|gündüz|hissedilen|düşük|ortalama|minimum|asgari|derin|soğuk"
                       r"|donma|kar|buz|için|\w{3,}[dt][ae]|dondurucu(?:nun)?|buzluk|buzluğun|depo(?:nun|su)?"
                       r"|saklama|muhafaza|taşıma|çalışma|depolama|yer|yol|pist|zemin)"
                       r"|['’]n?[ıiuü]n|^)[ \t]*$", re.I)
_SICAK_YER = re.compile(r"(?<!\w)(?:fırın|sauna|sera|klima|kombi|ısıtıcı|kalorifer|ütü|kuluçka|benmari|hamam)", re.I)
_YAZ = re.compile(r"(?<!\w)(?:yaz(?:ın|da)?(?!\w)|yaz ortası|haziran|temmuz|ağustos|gölgede|güneşte|plaj|kavur|kavrul"
                  r"|bunaltıcı)", re.I)
_BASKA_BUYUKLUK = re.compile(r"(?<!\w)(?:(?:sayı|süre|kademe)si\w*|yüksekli[kğ]\w*"
                             r"|(?:nem|limit|fiyat|ücret|puan|saat)i?|hızı|yaşı|adedi|fiyatı|puanı|yüzde)(?!\w)", re.I)
_DUSUS = re.compile(rf"(?:l[ae]r)?y?[ae]\s+(?:[^\s,.;:!?]+\s+)?(?:düş|gerile|{_IN})|n?[ıiuü]n\s+alt", re.I)
_SATIR_ICI = r"(?<![^\s(])"
_EKSILER = [re.compile(desen, re.I) for desen in (
    # "-5'ten -10'a", "-10'lara varan soğuk", "Faiz -0,5'te"
    rf"{_SATIR_ICI}{_EKSI_SAYI}[dt][ae]n[ \t]+{_EKSI_SAYI}(?=y?[ae](?!\w))",
    rf"{_SATIR_ICI}{_EKSI_SAYI}(?=(?:l[ae]r)?[ae][ \t]+(?:kadar[ \t]+)?var(?:an|acak|dı|ıyor)(?!\w))",
    r"(?<=[^\W\d_][ \t])-(?=0,\d+['’])",
    # "Otopark -2'de"
    r"(?<!\w)otopark(?:ın|ta)?[ \t]+\(?-[1-4]['’](?=(?:[dt][ae]|y?[ae])(?:n|ki\w*)?(?!\w|[ \t]+(?:kadar|sonra)))",
    # "-1'inci kat", "-1'inci, -2. ve -3. katlar", "AVM'nin -2'nci katı"; "Kadıköy -3'üncü kat" ve madde imleri değil
    r"(?:\A(?![^\n]*\n-)|(?<=n[ıiuü]n )|(?<=['’][ıiuü]n )|(?<=otopark )|(?<=otoparkın )|(?<=\())"
    rf"-[1-5](?:{_INCI}|(?=,? (?:ve )?-))"
    rf"(?:(?:,|[ \t]+(?:ve|veya|ile))[ \t]+-[1-9](?:\.|{_INCI})){{0,5}}"
    r"(?=[ \t]+(?:bodrum[ \t]+)?kat(?:lar)?(?:ta\w*|a|ı|ın\w*)?(?![\w-]))",
)]
_HARF_RAKAM = re.compile(r"(?<=[A-Za-zÇĞİÖŞÜçğıöşü])(?=\d)|(?<=\d)(?=[A-Za-zÇĞİÖŞÜçğıöşü])")
#: Harf-rakam bitişiği ayrılmayan yazımlar: birim (m², cm3), sayıya kesmesiz ek yok sayılır, IBAN başı (TR33).
_BITISIK_KALIR = re.compile(r"^(?:[ckm]?m[23²³]|TR\d{2}|\d+'[a-zçğıöşü]{1,6})$")
#: Tek başına ünsüz harf: küçük harf yalnız sayıdan sonra ("gemma-4-31b" → "31 b" → "31 be"; adres okunuşundaki
#: "a bölü b" dokunulmaz), büyük harf her yerde ("B planı"); ardında nokta olan büyük harf (Roma rakamı "V.", baş
#: harf "M.") dokunulmaz.
_TEK_HARF = re.compile(r"(?:(?<=\d )([b-df-hj-np-tv-zçğş])(?![^\W_]|['’])"
                       r"|(?<![^\W_]|['’.])([BCDFGHJ-NP-TV-ZÇĞŞ])(?![^\W_]|['’.]))")

BIRIM_OKUNUSU = {
    "m": "metre", "kHz": "kilohertz", "Hz": "hertz", "MHz": "megahertz", "GHz": "gigahertz",
    "KB": "kilobayt", "kB": "kilobayt", "MB": "megabayt", "GB": "gigabayt", "TB": "terabayt",
    "ms": "milisaniye", "W": "vat", "kW": "kilovat", "kWh": "kilovatsaat", "MW": "megavat", "mAh": "miliamper saat",
    "g": "gram", "mg": "miligram", "ml": "mililitre",
    "V": "volt", "dB": "desibel", "fps": "efpiyes", "bit": "bit", "bayt": "bayt", "px": "piksel", "ha": "hektar",
}
_BIRIM = re.compile(r"(?<=\d)[ \t]?(" + "|".join(sorted(map(re.escape, BIRIM_OKUNUSU), key=len, reverse=True))
                    + r")(?![^\W_]|[²³])")
#: Ondalıklı aralık "2,5–5 katı" (tamsayı aralıklarını normalize.araliklari_oku okur).
_ONDALIK_ARALIK = re.compile(r"(?<![\d.,])(\d+,\d+|\d+)[ \t]?[–-][ \t]?(\d+,\d+|\d+)(?![\d.,]*\d)")
#: Ünlüsüz küçük harf kümesi Türkçe sözcük olamaz, harf harf okunur ("seslen-tr" → "seslen tere"); birim ve
#: noktalı kısaltmalar (km, kg, vb.) sonraki kurallara kalır.
_UNSUZ_KUME = re.compile(r"(?<![^\W_]|['’])([b-df-hj-np-tv-zçğş]{2,4})(?![^\W_]|['’]?\.)")
_UNSUZ_KALIR = {"km", "cm", "mm", "kg", "gr", "lt", "ml", "mg", "kb", "mb", "gb", "tb", "ms", "kwh", "kw", "mw",
                "hz", "khz", "mhz", "ghz", "db", "px", "fps", "sn", "dk", "vb", "vs", "vd", "bkz", "nm", "pp"}
_SOZCUK_ARTI = re.compile(r"(?<=[^\W\d_])[ \t]+\+[ \t]+(?=[^\W\d_])")
_OK = re.compile(r"[ \t]*(?:→|⇒|->|=>)[ \t]*")
_CARPI = re.compile(r"(?<=\d)[ \t]*[×x][ \t]*(?=\d)")
#: Arasında tek küçük harf olan büyük harfli kısaltma ("ODbL", "PhD"): büyük harfe çevrilip kısaltma gibi okunur
#: (03.11.2026: "ODbL" "odbu" duyuluyordu). Teknik terimler ("PyPI") kendi okunuşunu korur.
_KARISIK_KISALTMA = re.compile(r"(?<![^\W_])([A-ZÇĞİÖŞÜ]{1,3}[a-zçğıöşü][A-ZÇĞİÖŞÜ]{1,3})(?![^\W_])")


def _surum(e: re.Match) -> str:
    return "ve " + " nokta ".join(e.group(1).split("."))


def _addan_sonra(e: re.Match) -> str:
    """"Llama 3.1", "CC BY 4.0", "ODbL 1.0", "Common Voice 27.0": ad sürümlüyse, en az iki büyük harfli kısaltmaysa
    ya da sayı ".0" ile bitiyorsa (Türkçede ondalık virgülle yazılır; "27.0" sürümdür) nokta okunur; yoksa ondalık."""
    ad, a, b = e.groups()
    if ad.lower() in SURUMLU_ADLAR or sum(c.isupper() for c in ad) >= 2 or b == "0":
        return f"{ad} {a} nokta {b}"
    return e.group(0)


def _ayrac_olcusu(e: re.Match, olcu: str, kalan: str) -> bool:
    """Ölçü sözü var ama değer eksi olamaz: fırın sıcaklığı, yaz havası, 90 ve üstü, araya giren başka büyüklük."""
    if _BASKA_BUYUKLUK.search(e.group(2)):
        return True
    if not olcu.startswith(("sıcaklı", "ısı", "hava", "termometre")):
        return False
    once = re.split(r"[.!?\n]", e.string[max(0, e.start() - 120):e.start()])[-1]
    sonra = re.split(r"[.!?\n]", kalan)[0]
    if olcu.startswith("sıcaklığ") and not _SOGUK_AD.search(once):
        return True
    if float(re.match(r"-(\d+)", e.string[e.end():]).group(1)) >= 90 or _SICAK_YER.search(once.split(",")[-1]):
        return True
    return bool(_YAZ.search(once + " " + e.group(2) + " " + sonra)) and not _DUSUS.match(kalan)


def _olculu_eksi(e: re.Match) -> str:
    """Ölçü sözünden sonraki "-5'e": ekin devamı ölçüye uyuyorsa tire eksi olur, uymuyorsa ayraçtır."""
    olcu, ara, kalan = e.group(1).lower(), e.group(2), e.string[e.end():e.end() + 120]
    kalan = kalan[re.match(_EKSI_SAYI, kalan).end():]
    if _ayrac_olcusu(e, olcu, kalan):
        return e.group(0)
    eksi = bool(_EKSI_YALIN.match(kalan)) and not ara
    for sira, (ek, devam) in enumerate(_EKSI_DEVAM):
        if (m := ek.match(kalan)) is None:
            continue
        eksi = bool(devam.match(kalan, m.end()) or not ara and _OBEK_SONU.match(kalan, m.end()))
        if ara and sira in (1, 2) or ara.lower().endswith("derece "):
            eksi = False                                          # "Hava güzel -5'te", "20 derece -25'e"
        if olcu.startswith("büyüme") and re.match(r"\s+aş", kalan[m.end():]):
            eksi = False                                          # "Büyüme -4,5'i aştı"
        if olcu == "asansörle":
            eksi = sira == 0 and not re.search(r"\sçık", kalan)
        break
    return e.group(0) + ("\0" if eksi else "")


def ekli_eksileri_oku(metin: str) -> str:
    """"Hava -5'e düştü" -> "Hava eksi 5'e düştü", "-1'inci kat" -> "eksi 1'inci kat"; "-7'de gel" değişmez."""
    for desen in _EKSILER:
        metin = desen.sub(lambda e: e.group(0).replace("-", "eksi "), metin)
    return _OLCULU.sub(_olculu_eksi, metin).replace("\0-", "eksi ")


def _tire(e: re.Match) -> str:
    """Harf içeren tireli yazımda ("Sentinel-2", "e-Devlet", "gemma-4-31b") tire boşluk olur. Harfsiz olanlar
    (aralık "3-5", tarih "2026-03-15", telefon) sonraki kurallara kalır."""
    t = e.group(0)
    return re.sub(r"[-‐‑]", " ", t) if _HARF.search(t) else t


def _ayir(e: re.Match) -> str:
    t = e.group(0)
    return t if _BITISIK_KALIR.match(t) else _HARF_RAKAM.sub(" ", t)


def teknik_uygula(metin: str) -> str:
    """Sürüm, sözcük içi tire, harf-rakam bitişiği, birim ve simgeler (bkz. modül açıklaması)."""
    from .sayilar import harf_oku, harfleri_oku
    m = _SURUM.sub(_surum, metin)
    m = _KARISIK_KISALTMA.sub(lambda e: e.group(1) if e.group(1).lower() in TEKNIK_TERIMLER
                              else e.group(1).replace("i", "İ").replace("ı", "I").upper(), m)
    m = _HARFE_BITISIK_NOKTALI.sub(lambda e: f" {e.group(1)} nokta {e.group(2)}", m)
    m = _TIRELI.sub(_tire, ekli_eksileri_oku(m))
    m = _ADDAN_SONRA_NOKTALI.sub(_addan_sonra, m)
    m = re.sub(r"[^\s.,;:!?()\[\]\"]+", _ayir, m)
    m = _BIRIM.sub(lambda e: " " + BIRIM_OKUNUSU[e.group(1)], m)
    m = _CARPI.sub(" çarpı ", m)
    m = _ONDALIK_ARALIK.sub(lambda e: f"{e.group(1)} ile {e.group(2)}" if "," in e.group(0) else e.group(0), m)
    m = _UNSUZ_KUME.sub(lambda e: e.group(1) if e.group(1) in _UNSUZ_KALIR
                        else harfleri_oku(e.group(1)), m)
    m = _TEK_HARF.sub(lambda e: harf_oku(e.group(1) or e.group(2)), m)    # tek başına ünsüz: "31 b" → "31 be"
    m = _SOZCUK_ARTI.sub(" ve ", m)
    return _OK.sub(", ", m)

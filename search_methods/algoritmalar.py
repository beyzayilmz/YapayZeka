# UCS, IDS, BDS, A*, SMA* ve RBFS algoritmalari

import time
from harita import komsular, h, BASLANGIC, HEDEF

def adim_ekle(adimlar, secilen, ardillar, fringe, not_=""):
    adimlar.append({
        "secilen": secilen,
        "ardillar": ardillar,
        "fringe": fringe,
        "not": not_,
    })


def sonuc_yap(ad, adimlar, yol, maliyet, baslama):
    sure = time.perf_counter() - baslama
    return {"ad": ad, "adimlar": adimlar, "yol": yol, "maliyet": maliyet, "sure": sure}


# ---------------------------------------------------------------- UCS
def ucs(baslangic=BASLANGIC, hedef=HEDEF):
    baslama = time.perf_counter()
    adimlar = []

    # fringe elemani: [g, sehir, yol]
    fringe = [[0, baslangic, [baslangic]]]
    kapali = set()

    while fringe:
        # en dusuk g secilir (esitlikte alfabetik)
        fringe.sort(key=lambda x: (x[0], x[1]))
        g, sehir, yol = fringe.pop(0)

        if sehir == hedef:
            adim_ekle(adimlar, sehir, [], ucs_fringe(fringe), "Hedef secildi, arama bitti")
            return sonuc_yap("UCS", adimlar, yol, g, baslama)

        kapali.add(sehir)
        ardillar = []

        for komsu, maliyet in komsular[sehir]:
            if komsu in kapali:
                continue
            yeni_g = g + maliyet

            # komsu zaten fringe'deyse daha ucuz yol bulunduysa guncelle
            var_mi = False
            for eleman in fringe:
                if eleman[1] == komsu:
                    var_mi = True
                    if yeni_g < eleman[0]:
                        eleman[0] = yeni_g
                        eleman[2] = yol + [komsu]
                    break
            if not var_mi:
                fringe.append([yeni_g, komsu, yol + [komsu]])
            ardillar.append(komsu)

        fringe.sort(key=lambda x: (x[0], x[1]))
        adim_ekle(adimlar, sehir, ardillar, ucs_fringe(fringe),
                  sehir + " genisletildi (g=" + str(g) + ")")

    return sonuc_yap("UCS", adimlar, [], None, baslama)


def ucs_fringe(fringe):
    satirlar = []
    for g, sehir, yol in sorted(fringe, key=lambda x: (x[0], x[1])):
        satirlar.append(sehir + "  g=" + str(g))
    return satirlar


# ---------------------------------------------------------------- IDS
# Iteratif derinlestirmeli arama
# derinlik siniri 0'dan baslar, hedef bulunamazsa 1 artirilir ve arama bastan baslar
def ids(baslangic=BASLANGIC, hedef=HEDEF):
    baslama = time.perf_counter()
    adimlar = []
    limit = 0

    while True:
        # fringe burada bir yigin (stack), son eklenen ilk cikar
        # her eleman: [sehir, derinlik, g, yol]
        fringe = [[baslangic, 0, 0, [baslangic]]]

        # limit yuzunden genisletemedigimiz dugum oldu mu?
        # olmadiysa limiti artirmanin anlami yok, cozum yok demektir
        sinira_takildi = False

        adim_ekle(adimlar, None, [], ids_fringe(fringe, limit),
                  "Derinlik siniri = " + str(limit) + ", arama bastan basliyor")

        while len(fringe) > 0:
            # yiginin en ustundeki eleman alinir
            eleman = fringe.pop()
            sehir = eleman[0]
            derinlik = eleman[1]
            g = eleman[2]
            yol = eleman[3]

            # hedef mi?
            if sehir == hedef:
                adim_ekle(adimlar, sehir, [], ids_fringe(fringe, limit),
                          "Hedef secildi, arama bitti (limit=" + str(limit) + ")")
                return sonuc_yap("IDS", adimlar, yol, g, baslama)

            # sinira geldiysek bu dugumun cocuklarina bakmiyoruz
            if derinlik == limit:
                sinira_takildi = True
                adim_ekle(adimlar, sehir, [], ids_fringe(fringe, limit),
                          sehir + " sinirda, genisletilmedi")
                continue

            # komsulari yigina ekle
            # ters sirayla ekliyoruz ki alfabetik olarak ilk komsu en uste gelsin
            ardillar = []
            ters_komsular = komsular[sehir][::-1]
            for komsu, maliyet in ters_komsular:
                # ayni yol uzerinde ayni sehre tekrar gitmeyelim (dongu olmasin)
                if komsu in yol:
                    continue
                fringe.append([komsu, derinlik + 1, g + maliyet, yol + [komsu]])
                ardillar.insert(0, komsu)   # ekranda alfabetik gorunsun

            adim_ekle(adimlar, sehir, ardillar, ids_fringe(fringe, limit),
                      sehir + " genisletildi (derinlik=" + str(derinlik) + ")")

        # bu limitte hedef bulunamadi
        if sinira_takildi == False:
            adim_ekle(adimlar, None, [], [], "Cozum yok")
            return sonuc_yap("IDS", adimlar, [], None, baslama)

        limit = limit + 1


# IDS fringe'ini ekranda gostermek icin yaziya cevirir
# yiginin ustu listenin sonunda oldugu icin tersten yaziyoruz
def ids_fringe(fringe, limit):
    satirlar = ["(limit = " + str(limit) + ", ustteki ilk secilir)"]
    for i in range(len(fringe) - 1, -1, -1):
        sehir = fringe[i][0]
        derinlik = fringe[i][1]
        satirlar.append(sehir + "  d=" + str(derinlik))
    return satirlar


# ---------------------------------------------------------------- A*
# UCS'e cok benziyor, tek fark secimi g yerine f = g + h degerine gore yapmasi
def astar(baslangic=BASLANGIC, hedef=HEDEF):
    baslama = time.perf_counter()
    adimlar = []

    # fringe elemani: [f, g, sehir, yol]
    fringe = [[h(baslangic), 0, baslangic, [baslangic]]]
    kapali = set()   # genisletilmis sehirler

    while len(fringe) > 0:
        # en kucuk f secilir (esitlikte alfabetik)
        fringe.sort(key=lambda x: (x[0], x[2]))
        eleman = fringe.pop(0)
        f = eleman[0]
        g = eleman[1]
        sehir = eleman[2]
        yol = eleman[3]

        # hedef fringe'den secildiginde dur
        if sehir == hedef:
            adim_ekle(adimlar, sehir, [], astar_fringe(fringe), "Hedef secildi, arama bitti")
            return sonuc_yap("A*", adimlar, yol, g, baslama)

        kapali.add(sehir)
        ardillar = []

        for komsu, maliyet in komsular[sehir]:
            # daha once genisletildiyse atla
            if komsu in kapali:
                continue

            yeni_g = g + maliyet
            yeni_f = yeni_g + h(komsu)

            # komsu zaten fringe'de mi?
            var_mi = False
            for e in fringe:
                if e[2] == komsu:
                    var_mi = True
                    # daha ucuz bir yol bulduysak guncelle
                    if yeni_g < e[1]:
                        e[0] = yeni_f
                        e[1] = yeni_g
                        e[3] = yol + [komsu]
                    break

            # fringe'de yoksa ekle
            if var_mi == False:
                fringe.append([yeni_f, yeni_g, komsu, yol + [komsu]])

            ardillar.append(komsu)

        adim_ekle(adimlar, sehir, ardillar, astar_fringe(fringe),
                  sehir + " genisletildi (f=" + str(f) + ")")

    # fringe bosaldi, hedefe ulasilamadi
    return sonuc_yap("A*", adimlar, [], None, baslama)


# A* fringe'ini g, h ve f degerleriyle yaziya cevirir
def astar_fringe(fringe):
    satirlar = []
    sirali = sorted(fringe, key=lambda x: (x[0], x[2]))
    for e in sirali:
        sehir = e[2]
        satirlar.append(sehir + "  g=" + str(e[1]) + " h=" + str(h(sehir)) + " f=" + str(e[0]))
    return satirlar


# ---------------------------------------------------------------- RBFS
# Ozyinelemeli en iyi oncelikli arama (Recursive Best-First Search)
# her cagri bir f_limit ile calisir. en iyi ardilin f degeri bu limiti asarsa
# geri donulur ve o dalin f degeri en iyi ardilin f degeriyle guncellenir.
# bellekte sadece su anki yol ve o yoldaki dugumlerin ardillari tutulur.
SONSUZ = float("inf")


def rbfs(baslangic=BASLANGIC, hedef=HEDEF):
    baslama = time.perf_counter()
    adimlar = []

    # yigin: ozyineleme cagrilarini ekranda gostermek icin tutuyoruz
    # her eleman: {"sehir": ..., "f_limit": ..., "ardillar": [[f, g, sehir, yol], ...]}
    yigin = []

    yol, g, f = rbfs_ara(baslangic, 0, h(baslangic), [baslangic], SONSUZ,
                         hedef, adimlar, yigin)

    if yol is None:
        adim_ekle(adimlar, None, [], [], "Cozum yok")
        return sonuc_yap("RBFS", adimlar, [], None, baslama)
    return sonuc_yap("RBFS", adimlar, yol, g, baslama)


# asil ozyinelemeli fonksiyon
# basarili olursa (yol, g, f), basarisiz olursa (None, g, yeni_f) dondurur
def rbfs_ara(sehir, g, f, yol, f_limit, hedef, adimlar, yigin):
    # hedef mi?
    if sehir == hedef:
        adim_ekle(adimlar, sehir, [], rbfs_fringe(yigin), "Hedef secildi, arama bitti")
        return yol, g, f

    # ardillari olustur
    ardillar = []
    for komsu, maliyet in komsular[sehir]:
        # ayni yol uzerinde ayni sehre tekrar gitmeyelim
        if komsu in yol:
            continue
        yeni_g = g + maliyet
        # ardilin f degeri ebeveyninkinden kucuk olamaz
        yeni_f = max(yeni_g + h(komsu), f)
        ardillar.append([yeni_f, yeni_g, komsu, yol + [komsu]])

    # ardil yoksa bu dal cikmaz
    if len(ardillar) == 0:
        adim_ekle(adimlar, sehir, [], rbfs_fringe(yigin), sehir + " cikmaz, ardili yok")
        return None, g, SONSUZ

    # bu cagriyi yigina ekle
    yigin.append({"sehir": sehir, "f_limit": f_limit, "ardillar": ardillar})

    isimler = []
    for a in ardillar:
        isimler.append(a[2])
    adim_ekle(adimlar, sehir, isimler, rbfs_fringe(yigin),
              sehir + " genisletildi (f_limit=" + sayi_yaz(f_limit) + ")")

    while True:
        # en kucuk f'li ardil en iyisi (esitlikte alfabetik)
        ardillar.sort(key=lambda x: (x[0], x[2]))
        en_iyi = ardillar[0]

        # en iyi ardil bile limiti asiyorsa geri don
        if en_iyi[0] > f_limit:
            adim_ekle(adimlar, sehir, [], rbfs_fringe(yigin),
                      "En iyi ardil " + en_iyi[2] + " f=" + sayi_yaz(en_iyi[0]) + " > f_limit="
                      + sayi_yaz(f_limit) + ", geri donuluyor")
            yigin.pop()
            return None, g, en_iyi[0]

        # ikinci en iyi ardil alternatif olarak bekler
        if len(ardillar) > 1:
            alternatif = ardillar[1][0]
        else:
            alternatif = SONSUZ

        # en iyi ardille devam et, limiti alternatife gore daralt
        sonuc_yol, sonuc_g, yeni_f = rbfs_ara(en_iyi[2], en_iyi[1], en_iyi[0], en_iyi[3],
                                              min(f_limit, alternatif), hedef, adimlar, yigin)
        # donen f degerini kaydet (geri donuldugunde bu dal unutulmaz, f'i guncellenir)
        en_iyi[0] = yeni_f

        if sonuc_yol is not None:
            return sonuc_yol, sonuc_g, yeni_f


# sonsuz degerini ekranda guzel gostermek icin
def sayi_yaz(deger):
    if deger == SONSUZ:
        return "sonsuz"
    return str(deger)


# RBFS fringe'i: ozyineleme yigini ve her seviyede bekleyen alternatifler
def rbfs_fringe(yigin):
    satirlar = ["Ozyineleme yigini (ustte ilk cagri):"]
    for i in range(len(yigin)):
        seviye = yigin[i]
        satirlar.append(str(i) + ") " + seviye["sehir"] + "   f_limit=" + sayi_yaz(seviye["f_limit"]))

        # bir alt seviyede hangi sehre inildi?
        inilen = None
        if i + 1 < len(yigin):
            inilen = yigin[i + 1]["sehir"]

        sirali = sorted(seviye["ardillar"], key=lambda x: (x[0], x[2]))
        for a in sirali:
            if a[2] == inilen:
                satirlar.append("      -> " + a[2] + "  f=" + sayi_yaz(a[0]))
            else:
                satirlar.append("         " + a[2] + "  f=" + sayi_yaz(a[0]) + "  (bekliyor)")
    return satirlar


# ---------------------------------------------------------------- SMA*
# Basitlestirilmis bellek sinirli A* (Simplified Memory-Bounded A*)
# A* gibi en kucuk f'li yapragi genisletir ama bellekte en fazla BELLEK kadar dugum tutar.
# bellek dolunca en kotu yaprak (en buyuk f) silinir, f degeri ebeveyninde hatirlanir.
# boylece gerekirse o dal daha sonra yeniden uretilebilir.
BELLEK = 6


def sma_yildiz(baslangic=BASLANGIC, hedef=HEDEF):
    baslama = time.perf_counter()
    adimlar = []

    # her dugum bir sozluk
    # "unutulan": silinen cocuklarin son f degerleri {sehir: f}
    kok = {"sehir": baslangic, "g": 0, "f": h(baslangic), "derinlik": 0,
           "yol": [baslangic], "ebeveyn": None, "cocuklar": [], "unutulan": {}}

    bellek = [kok]   # bellekteki tum dugumler
    acik = [kok]     # genisletilebilecek yapraklar (fringe)

    while True:
        if len(acik) == 0:
            adim_ekle(adimlar, None, [], [], "Fringe bos, cozum yok")
            return sonuc_yap("SMA*", adimlar, [], None, baslama)

        # en kucuk f'li yaprak secilir, esitlikte en derin olan, sonra alfabetik
        acik.sort(key=lambda d: (d["f"], -d["derinlik"], d["sehir"]))
        secilen = acik[0]

        # en iyi dugumun f'i sonsuzsa bellege sigan cozum yok
        if secilen["f"] == SONSUZ:
            adim_ekle(adimlar, None, [], sma_fringe(acik, bellek), "Tum f degerleri sonsuz, cozum yok")
            return sonuc_yap("SMA*", adimlar, [], None, baslama)

        if secilen["sehir"] == hedef:
            acik.remove(secilen)
            adim_ekle(adimlar, secilen["sehir"], [], sma_fringe(acik, bellek), "Hedef secildi, arama bitti")
            return sonuc_yap("SMA*", adimlar, secilen["yol"], secilen["g"], baslama)

        # secilen dugum artik yaprak degil, acik listeden cikar
        acik.remove(secilen)
        notlar = []

        # ardillari olustur
        ardillar = []
        for komsu, maliyet in komsular[secilen["sehir"]]:
            if komsu in secilen["yol"]:
                continue
            g = secilen["g"] + maliyet
            derinlik = secilen["derinlik"] + 1

            # bellege sigmayacak kadar derinse ve hedef degilse f = sonsuz
            if komsu != hedef and derinlik >= BELLEK - 1:
                f = SONSUZ
            else:
                f = max(g + h(komsu), secilen["f"])

            # daha once silinmis bir cocuksa hatirlanan f'i kullan
            if komsu in secilen["unutulan"]:
                f = max(f, secilen["unutulan"][komsu])
                del secilen["unutulan"][komsu]

            cocuk = {"sehir": komsu, "g": g, "f": f, "derinlik": derinlik,
                     "yol": secilen["yol"] + [komsu], "ebeveyn": secilen,
                     "cocuklar": [], "unutulan": {}}
            secilen["cocuklar"].append(cocuk)
            bellek.append(cocuk)
            acik.append(cocuk)
            ardillar.append(komsu)

        if len(ardillar) == 0:
            # cikmaz sokak: f sonsuz olur, ebeveynlere bildirilir
            secilen["f"] = SONSUZ
            notlar.append(secilen["sehir"] + " cikmaz")
            ebeveyn = secilen["ebeveyn"]
            if ebeveyn is not None:
                sil(secilen, bellek, acik)
                guncelle(ebeveyn, acik)
        else:
            # ebeveyn ve atalarinin f degerlerini cocuklara gore guncelle
            guncelle(secilen, acik)

        # bellek tasti mi? tastiysa en kotu yapraklari sil
        while len(bellek) > BELLEK:
            en_kotu = silinecek_yaprak(acik)
            ebeveyn = en_kotu["ebeveyn"]
            notlar.append("bellek doldu, " + en_kotu["sehir"] + " silindi (f=" + sayi_yaz(en_kotu["f"])
                          + ", " + ebeveyn["sehir"] + " hatirliyor)")
            ebeveyn["unutulan"][en_kotu["sehir"]] = en_kotu["f"]
            sil(en_kotu, bellek, acik)
            guncelle(ebeveyn, acik)

        yazi = secilen["sehir"] + " genisletildi"
        if len(notlar) > 0:
            yazi = yazi + ", " + ", ".join(notlar)
        adim_ekle(adimlar, secilen["sehir"], ardillar, sma_fringe(acik, bellek), yazi)


# dugumu bellekten ve acik listeden siler
def sil(dugum, bellek, acik):
    bellek.remove(dugum)
    if dugum in acik:
        acik.remove(dugum)
    dugum["ebeveyn"]["cocuklar"].remove(dugum)


# silinecek yaprak: en buyuk f, esitlikte en sigi (kok silinmez)
def silinecek_yaprak(acik):
    adaylar = []
    for d in acik:
        if d["ebeveyn"] is not None:
            adaylar.append(d)
    adaylar.sort(key=lambda d: (d["f"], -d["derinlik"], d["sehir"]))
    return adaylar[-1]


# bir dugumun f degerini cocuklarina (ve unutulan cocuklarina) gore gunceller,
# degisirse ayni islemi ebeveyni icin de yapar
def guncelle(dugum, acik):
    while dugum is not None:
        degerler = []
        for c in dugum["cocuklar"]:
            degerler.append(c["f"])
        for sehir in dugum["unutulan"]:
            degerler.append(dugum["unutulan"][sehir])

        if len(degerler) == 0:
            return

        # bellekte hic cocugu kalmadiysa tekrar genisletilebilsin diye acik listeye doner
        if len(dugum["cocuklar"]) == 0 and dugum not in acik:
            acik.append(dugum)

        yeni_f = min(degerler)
        if yeni_f == dugum["f"]:
            return
        dugum["f"] = yeni_f
        dugum = dugum["ebeveyn"]


# SMA* fringe'i: acik yapraklar, bellek durumu ve hatirlanan (silinmis) dugumler
def sma_fringe(acik, bellek):
    satirlar = ["Bellek: " + str(len(bellek)) + " / " + str(BELLEK) + " dugum"]
    sirali = sorted(acik, key=lambda d: (d["f"], -d["derinlik"], d["sehir"]))
    for d in sirali:
        satirlar.append(d["sehir"] + "  g=" + str(d["g"]) + " f=" + sayi_yaz(d["f"])
                        + " d=" + str(d["derinlik"]))
    # silinmis ama ebeveyninde hatirlanan dugumler
    for d in bellek:
        for sehir in d["unutulan"]:
            satirlar.append("(silindi) " + sehir + " f=" + sayi_yaz(d["unutulan"][sehir])
                            + "  <- " + d["sehir"])
    return satirlar


# ---------------------------------------------------------------- BDS
# Cift yonlu arama (Bidirectional Search)
# bir arama baslangictan ileri, bir arama hedeften geri dogru ilerler.
# iki taraf da UCS gibi en kucuk g'li dugumu secer, sirayla bir ileri bir geri genisletilir.
# iki aramanin ulastigi ortak bir sehir bulununca bu bir aday yoldur (bulusma).
# ileri fringe'in en kucuk g'si + geri fringe'in en kucuk g'si en iyi adaydan kucuk
# olmadigi anda daha iyi bir yol bulunamaz, arama durur.
def bds(baslangic=BASLANGIC, hedef=HEDEF):
    baslama = time.perf_counter()
    adimlar = []

    # ileri taraf (baslangictan)
    ileri_fringe = [[0, baslangic]]       # eleman: [g, sehir]
    ileri_g = {baslangic: 0}              # bilinen en iyi g degerleri
    ileri_ebeveyn = {baslangic: None}     # yolu geri olusturmak icin
    ileri_kapali = set()

    # geri taraf (hedeften)
    geri_fringe = [[0, hedef]]
    geri_g = {hedef: 0}
    geri_ebeveyn = {hedef: None}
    geri_kapali = set()

    en_iyi = SONSUZ     # su ana kadar bulunan en iyi yolun maliyeti
    bulusma = None      # o yolun iki aramanin bulustugu sehri

    # baslangic ve hedef ayni sehirse
    if baslangic == hedef:
        en_iyi = 0
        bulusma = baslangic

    sira = "ileri"

    while len(ileri_fringe) > 0 and len(geri_fringe) > 0:
        ileri_fringe.sort(key=lambda x: (x[0], x[1]))
        geri_fringe.sort(key=lambda x: (x[0], x[1]))

        # durma kosulu
        if ileri_fringe[0][0] + geri_fringe[0][0] >= en_iyi:
            break

        # bu adimda hangi taraf genisletilecek?
        if sira == "ileri":
            fringe = ileri_fringe
            g_tablo = ileri_g
            ebeveyn = ileri_ebeveyn
            kapali = ileri_kapali
            diger_g = geri_g
            taraf_adi = "Ileri"
        else:
            fringe = geri_fringe
            g_tablo = geri_g
            ebeveyn = geri_ebeveyn
            kapali = geri_kapali
            diger_g = ileri_g
            taraf_adi = "Geri"

        g, sehir = fringe.pop(0)
        kapali.add(sehir)
        ardillar = []

        for komsu, maliyet in komsular[sehir]:
            if komsu in kapali:
                continue
            yeni_g = g + maliyet

            # komsuya daha ucuz bir yol bulduysak kaydet
            if komsu not in g_tablo or yeni_g < g_tablo[komsu]:
                g_tablo[komsu] = yeni_g
                ebeveyn[komsu] = sehir

                # fringe'de varsa g'sini guncelle, yoksa ekle
                var_mi = False
                for e in fringe:
                    if e[1] == komsu:
                        e[0] = yeni_g
                        var_mi = True
                        break
                if var_mi == False:
                    fringe.append([yeni_g, komsu])

            ardillar.append(komsu)

            # diger arama da bu sehre ulastiysa bir bulusma var
            if komsu in diger_g:
                toplam = g_tablo[komsu] + diger_g[komsu]
                if toplam < en_iyi:
                    en_iyi = toplam
                    bulusma = komsu

        yazi = taraf_adi + ": " + sehir + " genisletildi (g=" + str(g) + ")"
        adim_ekle(adimlar, sehir, ardillar,
                  bds_fringe(ileri_fringe, geri_fringe, bulusma, en_iyi, baslangic, hedef), yazi)

        # sirayi degistir
        if sira == "ileri":
            sira = "geri"
        else:
            sira = "ileri"

    # hic bulusma olmadiysa cozum yok
    if bulusma is None:
        adim_ekle(adimlar, None, [], [], "Iki arama bulusmadi, cozum yok")
        return sonuc_yap("BDS", adimlar, [], None, baslama)

    # yolu olustur: baslangic -> bulusma (ileri ebeveynlerden, ters cevirerek)
    yol = []
    sehir = bulusma
    while sehir is not None:
        yol.insert(0, sehir)
        sehir = ileri_ebeveyn[sehir]
    # bulusma -> hedef (geri ebeveynlerden)
    sehir = geri_ebeveyn[bulusma]
    while sehir is not None:
        yol.append(sehir)
        sehir = geri_ebeveyn[sehir]

    adim_ekle(adimlar, bulusma, [],
              bds_fringe(ileri_fringe, geri_fringe, bulusma, en_iyi, baslangic, hedef),
              "Durma kosulu saglandi, iki arama " + bulusma + " sehrinde bulustu")
    return sonuc_yap("BDS", adimlar, yol, en_iyi, baslama)


# BDS fringe'i: iki yonun listeleri ayri ayri ve en iyi bulusma
def bds_fringe(ileri_fringe, geri_fringe, bulusma, en_iyi, baslangic, hedef):
    satirlar = ["Ileri fringe (" + baslangic + "'dan):"]
    for g, sehir in sorted(ileri_fringe, key=lambda x: (x[0], x[1])):
        satirlar.append("     " + sehir + "  g=" + str(g))
    if len(ileri_fringe) == 0:
        satirlar.append("     (bos)")

    satirlar.append("Geri fringe (" + hedef + "'ten):")
    for g, sehir in sorted(geri_fringe, key=lambda x: (x[0], x[1])):
        satirlar.append("     " + sehir + "  g=" + str(g))
    if len(geri_fringe) == 0:
        satirlar.append("     (bos)")

    if bulusma is None:
        satirlar.append("Henuz bulusma yok")
    else:
        satirlar.append("En iyi bulusma: " + bulusma + "  (toplam=" + str(en_iyi) + ")")
    return satirlar


# konsoldan deneme
# dosya dogrudan calistirilirsa her algoritmanin adimlarini yazdirir
if __name__ == "__main__":
    for fonksiyon in [ucs, ids, bds, astar, rbfs, sma_yildiz]:
        s = fonksiyon()
        print("==========", s["ad"], "==========")

        for i in range(len(s["adimlar"])):
            a = s["adimlar"][i]
            print("Adim", i + 1, "-", a["not"])
            print("   ardillar:", a["ardillar"])
            print("   fringe  :", a["fringe"])

        if len(s["yol"]) > 0:
            print("Yol:", " -> ".join(s["yol"]))
            print("Maliyet:", s["maliyet"])
        else:
            print("Cozum bulunamadi")

        print("Sure: %.6f s" % s["sure"])
        print()

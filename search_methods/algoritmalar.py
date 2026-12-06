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


# konsoldan deneme
# dosya dogrudan calistirilirsa her algoritmanin adimlarini yazdirir
if __name__ == "__main__":
    for fonksiyon in [ucs, ids, astar]:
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

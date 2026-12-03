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


# konsoldan deneme
if __name__ == "__main__":
    s = ucs()
    for i, a in enumerate(s["adimlar"]):
        print("Adim", i + 1, "-", a["not"])
        print("   ardillar:", a["ardillar"])
        print("   fringe  :", a["fringe"])
    print("Yol:", " -> ".join(s["yol"]))
    print("Maliyet:", s["maliyet"])
    print("Sure: %.6f s" % s["sure"])

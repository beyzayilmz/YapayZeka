# Arama algoritmalari - grafik arayuz (pygame)
# calistirmak icin: python arayuz.py
#
# kontroller:
#   ust butonlar      -> algoritma secimi ve karsilastirma ekrani
#   Geri / Ileri      -> bir adim geri / ileri (klavyede sol / sag ok)
#   Oynat / Durdur    -> adimlari otomatik oynatir (klavyede bosluk)
#   Basa Don          -> ilk adima doner

import pygame
from harita import konumlar, yollar, BASLANGIC, HEDEF
from algoritmalar import ucs, ids, bds, astar, rbfs, sma_yildiz

# ---------------------------------------------------------------- ayarlar
GENISLIK = 1200
YUKSEKLIK = 720
OYNATMA_HIZI = 700   # otomatik oynatmada iki adim arasi bekleme (ms)

# renkler
BEYAZ = (255, 255, 255)
SIYAH = (30, 30, 30)
ARKA_PLAN = (245, 245, 240)
PANEL = (230, 232, 236)
CIZGI = (170, 170, 170)
NORMAL = (210, 210, 210)        # henuz dokunulmamis sehir
GENISLETILMIS = (120, 120, 120)  # daha once genisletilmis sehir
SECILEN = (255, 200, 0)          # bu adimda secilen sehir
ARDIL = (80, 150, 255)           # bu adimda incelenen ardillar
HEDEF_RENK = (220, 50, 50)       # hedef sehir
BASLANGIC_RENK = (60, 170, 90)   # baslangic sehri
YOL_RENK = (40, 180, 70)         # bulunan yol
BUTON = (200, 205, 215)
BUTON_AKTIF = (120, 160, 230)


# ---------------------------------------------------------------- algoritmalari calistir
# tum algoritmalar program acilirken bir kere calisir, adimlari kaydedilir.
# ekranda sadece bu kayitlar oynatilir, yani beklemeler sureye karismaz.
sonuclar = {}
sonuclar["UCS"] = ucs()
sonuclar["IDS"] = ids()
sonuclar["BDS"] = bds()
sonuclar["A*"] = astar()
sonuclar["SMA*"] = sma_yildiz()
sonuclar["RBFS"] = rbfs()

# karsilastirma tablosunda olacak algoritmalar (BDS haric)
tablo_sirasi = ["UCS", "IDS", "A*", "SMA*", "RBFS"]


# ---------------------------------------------------------------- yardimci fonksiyonlar
# harita koordinatlarini ekran koordinatina cevirir
# (AIMA koordinatlarinda y yukari dogru artiyor, ekranda asagi dogru)
def ekran_konumu(sehir):
    x, y = konumlar[sehir]
    ekran_x = 40 + (x - 80) * 1.35
    ekran_y = 90 + (580 - y) * 1.75
    return int(ekran_x), int(ekran_y)


def yazi_yaz(ekran, yazi, font, renk, x, y):
    resim = font.render(yazi, True, renk)
    ekran.blit(resim, (x, y))


def buton_ciz(ekran, font, dikdortgen, yazi, aktif):
    if aktif:
        renk = BUTON_AKTIF
    else:
        renk = BUTON
    pygame.draw.rect(ekran, renk, dikdortgen, border_radius=6)
    pygame.draw.rect(ekran, SIYAH, dikdortgen, 1, border_radius=6)
    resim = font.render(yazi, True, SIYAH)
    ekran.blit(resim, resim.get_rect(center=dikdortgen.center))


# uzun bir yaziyi verilen genislige sigacak sekilde satirlara boler
def satirlara_bol(yazi, font, genislik):
    kelimeler = yazi.split(" ")
    satirlar = []
    satir = ""
    for kelime in kelimeler:
        deneme = (satir + " " + kelime).strip()
        if font.size(deneme)[0] > genislik and satir != "":
            satirlar.append(satir)
            satir = kelime
        else:
            satir = deneme
    satirlar.append(satir)
    return satirlar


# bu adima kadar genisletilmis sehirleri bulur (gri boyamak icin)
def genisletilenler(adimlar, adim_no):
    liste = set()
    for i in range(adim_no):
        if adimlar[i]["secilen"] is not None:
            liste.add(adimlar[i]["secilen"])
    return liste


# ---------------------------------------------------------------- harita cizimi
def harita_ciz(ekran, font, kucuk_font, sonuc, adim_no):
    adimlar = sonuc["adimlar"]
    adim = adimlar[adim_no]
    son_adim_mi = (adim_no == len(adimlar) - 1)

    # once yollar (cizgiler)
    for a, b, maliyet in yollar:
        pygame.draw.line(ekran, CIZGI, ekran_konumu(a), ekran_konumu(b), 2)
        # maliyeti cizginin ortasina yaz
        ax, ay = ekran_konumu(a)
        bx, by = ekran_konumu(b)
        yazi_yaz(ekran, str(maliyet), kucuk_font, (110, 110, 110), (ax + bx) // 2 + 3, (ay + by) // 2 - 8)

    # son adimdaysak bulunan yolu yesil ve kalin ciz
    if son_adim_mi and len(sonuc["yol"]) > 0:
        yol = sonuc["yol"]
        for i in range(len(yol) - 1):
            pygame.draw.line(ekran, YOL_RENK, ekran_konumu(yol[i]), ekran_konumu(yol[i + 1]), 6)

    # sonra sehirler (daireler)
    eskiler = genisletilenler(adimlar, adim_no)
    for sehir in konumlar:
        # rengi belirle, oncelik sirasi onemli
        if sehir == adim["secilen"]:
            renk = SECILEN
        elif sehir in adim["ardillar"]:
            renk = ARDIL
        elif sehir == HEDEF:
            renk = HEDEF_RENK
        elif sehir == BASLANGIC:
            renk = BASLANGIC_RENK
        elif sehir in eskiler:
            renk = GENISLETILMIS
        else:
            renk = NORMAL

        x, y = ekran_konumu(sehir)
        pygame.draw.circle(ekran, renk, (x, y), 11)
        pygame.draw.circle(ekran, SIYAH, (x, y), 11, 1)

        # hedef her zaman belli olsun diye kirmizi halka
        if sehir == HEDEF:
            pygame.draw.circle(ekran, HEDEF_RENK, (x, y), 15, 3)

        yazi_yaz(ekran, sehir, font, SIYAH, x + 14, y - 22)


# renklerin ne anlama geldigini gosteren kucuk aciklama
def renk_aciklamasi_ciz(ekran, kucuk_font):
    aciklamalar = [
        (SECILEN, "Secilen"),
        (ARDIL, "Incelenen ardil"),
        (GENISLETILMIS, "Genisletilmis"),
        (BASLANGIC_RENK, "Baslangic"),
        (HEDEF_RENK, "Hedef"),
        (YOL_RENK, "Bulunan yol"),
    ]
    x = 20
    for renk, yazi in aciklamalar:
        pygame.draw.circle(ekran, renk, (x + 7, 652), 7)
        yazi_yaz(ekran, yazi, kucuk_font, SIYAH, x + 18, 644)
        x = x + 125


# ---------------------------------------------------------------- sag panel
def panel_ciz(ekran, font, kalin_font, sonuc, adim_no):
    adimlar = sonuc["adimlar"]
    adim = adimlar[adim_no]

    pygame.draw.rect(ekran, PANEL, (780, 60, 400, 560), border_radius=8)

    y = 70
    yazi_yaz(ekran, sonuc["ad"] + "  -  Adim " + str(adim_no + 1) + " / " + str(len(adimlar)),
             kalin_font, SIYAH, 795, y)
    y = y + 30
    # aciklama uzunsa birkac satira bolunur
    for satir in satirlara_bol(adim["not"], font, 370):
        yazi_yaz(ekran, satir, font, SIYAH, 795, y)
        y = y + 21
    y = y + 3

    if len(adim["ardillar"]) > 0:
        for satir in satirlara_bol("Ardillar: " + ", ".join(adim["ardillar"]), font, 370):
            yazi_yaz(ekran, satir, font, ARDIL, 795, y)
            y = y + 21
    y = y + 13

    yazi_yaz(ekran, "Fringe:", kalin_font, SIYAH, 795, y)
    y = y + 28

    # fringe satirlarini yaz, sigmazsa kalanini "..." ile goster
    satirlar = adim["fringe"]
    if len(satirlar) == 0:
        yazi_yaz(ekran, "(bos)", font, SIYAH, 805, y)
    for i in range(len(satirlar)):
        if y > 590:
            yazi_yaz(ekran, "... (" + str(len(satirlar) - i) + " satir daha)", font, SIYAH, 805, y)
            break
        yazi_yaz(ekran, satirlar[i], font, SIYAH, 805, y)
        y = y + 21


# son adimda alt kisma yol, maliyet ve sure yazilir
def sonuc_satiri_ciz(ekran, font, sonuc, adim_no):
    if adim_no != len(sonuc["adimlar"]) - 1:
        yazi_yaz(ekran, "Arama devam ediyor...", font, SIYAH, 20, 680)
        return

    if len(sonuc["yol"]) > 0:
        yazi = "Yol: " + " -> ".join(sonuc["yol"]) + "   |   Maliyet: " + str(sonuc["maliyet"])
    else:
        yazi = "Cozum bulunamadi"
    yazi = yazi + "   |   Sure: %.6f s" % sonuc["sure"]
    yazi_yaz(ekran, yazi, font, SIYAH, 20, 680)


# ---------------------------------------------------------------- karsilastirma ekrani
def karsilastirma_ciz(ekran, font, kalin_font):
    yazi_yaz(ekran, "Toplu Karsilastirma (BDS haric)", kalin_font, SIYAH, 40, 80)

    # sutun basliklari ve x konumlari
    basliklar = ["Algoritma", "Bulunan yol", "Toplam yol maliyeti", "Calisma suresi (s)"]
    sutun_x = [40, 170, 760, 960]

    y = 130
    pygame.draw.rect(ekran, PANEL, (30, y - 8, 1140, 36))
    for i in range(len(basliklar)):
        yazi_yaz(ekran, basliklar[i], kalin_font, SIYAH, sutun_x[i], y)
    y = y + 45

    for ad in tablo_sirasi:
        yazi_yaz(ekran, ad, font, SIYAH, sutun_x[0], y)

        if ad not in sonuclar:
            # bu algoritma henuz yazilmadi
            yazi_yaz(ekran, "-", font, SIYAH, sutun_x[1], y)
            yazi_yaz(ekran, "-", font, SIYAH, sutun_x[2], y)
            yazi_yaz(ekran, "-", font, SIYAH, sutun_x[3], y)
        else:
            s = sonuclar[ad]
            if len(s["yol"]) > 0:
                yazi_yaz(ekran, " -> ".join(s["yol"]), font, SIYAH, sutun_x[1], y)
                yazi_yaz(ekran, str(s["maliyet"]), font, SIYAH, sutun_x[2], y)
            else:
                yazi_yaz(ekran, "Cozum yok", font, SIYAH, sutun_x[1], y)
                yazi_yaz(ekran, "-", font, SIYAH, sutun_x[2], y)
            yazi_yaz(ekran, "%.6f" % s["sure"], font, SIYAH, sutun_x[3], y)

        pygame.draw.line(ekran, CIZGI, (30, y + 30), (1170, y + 30), 1)
        y = y + 45


# ---------------------------------------------------------------- ana program
def main():
    pygame.init()
    ekran = pygame.display.set_mode((GENISLIK, YUKSEKLIK))
    pygame.display.set_caption("Arama Algoritmalari - Romanya Haritasi")
    saat = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 16)
    kucuk_font = pygame.font.SysFont("arial", 13)
    kalin_font = pygame.font.SysFont("arial", 18, bold=True)

    # ust butonlar: her algoritma icin bir tane + karsilastirma
    ust_butonlar = []
    x = 20
    for ad in list(sonuclar.keys()) + ["Karsilastirma"]:
        genislik = 140 if ad == "Karsilastirma" else 80
        ust_butonlar.append((ad, pygame.Rect(x, 12, genislik, 34)))
        x = x + genislik + 10

    # alt butonlar
    geri_butonu = pygame.Rect(780, 635, 90, 34)
    ileri_butonu = pygame.Rect(880, 635, 90, 34)
    oynat_butonu = pygame.Rect(980, 635, 90, 34)
    basa_butonu = pygame.Rect(1080, 635, 100, 34)

    secili = "UCS"      # su an gosterilen algoritma ya da "Karsilastirma"
    adim_no = 0
    oynatiliyor = False
    son_gecis = 0       # otomatik oynatmada son adim gecisinin zamani

    calisiyor = True
    while calisiyor:
        # ---------------- olaylar
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False

            if olay.type == pygame.MOUSEBUTTONDOWN:
                fare = olay.pos

                # ust butonlardan birine tiklandi mi?
                for ad, dikdortgen in ust_butonlar:
                    if dikdortgen.collidepoint(fare):
                        secili = ad
                        adim_no = 0
                        oynatiliyor = False

                # alt butonlar sadece algoritma ekraninda calisir
                if secili != "Karsilastirma":
                    son = len(sonuclar[secili]["adimlar"]) - 1
                    if geri_butonu.collidepoint(fare) and adim_no > 0:
                        adim_no = adim_no - 1
                    if ileri_butonu.collidepoint(fare) and adim_no < son:
                        adim_no = adim_no + 1
                    if oynat_butonu.collidepoint(fare):
                        oynatiliyor = not oynatiliyor
                    if basa_butonu.collidepoint(fare):
                        adim_no = 0
                        oynatiliyor = False

            if olay.type == pygame.KEYDOWN and secili != "Karsilastirma":
                son = len(sonuclar[secili]["adimlar"]) - 1
                if olay.key == pygame.K_LEFT and adim_no > 0:
                    adim_no = adim_no - 1
                if olay.key == pygame.K_RIGHT and adim_no < son:
                    adim_no = adim_no + 1
                if olay.key == pygame.K_SPACE:
                    oynatiliyor = not oynatiliyor

        # ---------------- otomatik oynatma
        if oynatiliyor and secili != "Karsilastirma":
            simdi = pygame.time.get_ticks()
            if simdi - son_gecis > OYNATMA_HIZI:
                son_gecis = simdi
                if adim_no < len(sonuclar[secili]["adimlar"]) - 1:
                    adim_no = adim_no + 1
                else:
                    oynatiliyor = False   # sona gelince dur

        # ---------------- cizim
        ekran.fill(ARKA_PLAN)

        for ad, dikdortgen in ust_butonlar:
            buton_ciz(ekran, font, dikdortgen, ad, ad == secili)

        if secili == "Karsilastirma":
            karsilastirma_ciz(ekran, font, kalin_font)
        else:
            sonuc = sonuclar[secili]
            harita_ciz(ekran, font, kucuk_font, sonuc, adim_no)
            panel_ciz(ekran, font, kalin_font, sonuc, adim_no)
            renk_aciklamasi_ciz(ekran, kucuk_font)
            sonuc_satiri_ciz(ekran, font, sonuc, adim_no)

            buton_ciz(ekran, font, geri_butonu, "< Geri", False)
            buton_ciz(ekran, font, ileri_butonu, "Ileri >", False)
            if oynatiliyor:
                buton_ciz(ekran, font, oynat_butonu, "Durdur", True)
            else:
                buton_ciz(ekran, font, oynat_butonu, "Oynat", False)
            buton_ciz(ekran, font, basa_butonu, "Basa Don", False)

        pygame.display.flip()
        saat.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()

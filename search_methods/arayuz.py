# Arama algoritmalari - grafik arayuz (matplotlib + numpy)
# calistirmak icin: python arayuz.py
#
# kontroller:
#   ust butonlar      -> secilen algoritmayi calistirir, adimlari ekranda gezilir
#                        algoritma son adima gelince sonucu alttaki tabloya eklenir
#   Geri / Ileri      -> bir adim geri / ileri (klavyede sol / sag ok)
#   Oynat / Durdur    -> adimlari otomatik oynatir (klavyede bosluk)
#   Basa Don          -> ilk adima doner

import textwrap
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button
from matplotlib.lines import Line2D

from harita import konumlar, yollar, BASLANGIC, HEDEF
from algoritmalar import ucs, ids, bds, astar, rbfs, sma_yildiz

# ---------------------------------------------------------------- ayarlar
OYNATMA_HIZI = 700   # otomatik oynatmada iki adim arasi bekleme (ms)

# renkler
NORMAL = "#d2d2d2"         # henuz dokunulmamis sehir
GENISLETILMIS = "#787878"  # daha once genisletilmis sehir
SECILEN = "#ffc800"        # bu adimda secilen sehir
ARDIL = "#5096ff"          # bu adimda incelenen ardillar
HEDEF_RENK = "#dc3232"     # hedef sehir
BASLANGIC_RENK = "#3caa5a" # baslangic sehri
YOL_RENK = "#28b446"       # bulunan yol
CIZGI = "#aaaaaa"


# ---------------------------------------------------------------- algoritmalar
# butonlar ve calisacak fonksiyonlar
# bir butona basilinca algoritma bastan sona calisir ve adimlari kaydedilir.
# ekranda sadece bu kayitlar oynatilir, yani beklemeler sureye karismaz.
algoritmalar = {
    "UCS": ucs,
    "IDS": ids,
    "BDS": bds,
    "A*": astar,
    "SMA*": sma_yildiz,
    "RBFS": rbfs,
}

# son adimina kadar gosterilmis (tamamlanmis) algoritmalarin sonuclari, tablo buradan dolar
tamamlananlar = {}

# karsilastirma tablosunda olacak algoritmalar (BDS haric)
tablo_sirasi = ["UCS", "IDS", "A*", "SMA*", "RBFS"]

# sehir isimleri ve koordinatlari numpy dizisi olarak
# (AIMA koordinatlarinda y yukari dogru artiyor, matplotlib'de de oyle, cevirmeye gerek yok)
sehirler = list(konumlar.keys())
noktalar = np.array([konumlar[s] for s in sehirler])

# ekranin o anki durumu
# sonuc: secili algoritmanin son calistirilmasinin sonucu (henuz secilmediyse None)
durum = {"secili": None, "sonuc": None, "adim": 0, "oynuyor": False}


# ---------------------------------------------------------------- yardimci fonksiyonlar
# bu adima kadar genisletilmis sehirleri bulur (gri boyamak icin)
def genisletilenler(adimlar, adim_no):
    liste = set()
    for i in range(adim_no):
        if adimlar[i]["secilen"] is not None:
            liste.add(adimlar[i]["secilen"])
    return liste


# her sehrin bu adimdaki rengini belirler, oncelik sirasi onemli
def renkleri_bul(adim, eskiler):
    renkler = []
    for sehir in sehirler:
        if sehir == adim["secilen"]:
            renkler.append(SECILEN)
        elif sehir in adim["ardillar"]:
            renkler.append(ARDIL)
        elif sehir == HEDEF:
            renkler.append(HEDEF_RENK)
        elif sehir == BASLANGIC:
            renkler.append(BASLANGIC_RENK)
        elif sehir in eskiler:
            renkler.append(GENISLETILMIS)
        else:
            renkler.append(NORMAL)
    return renkler


# ---------------------------------------------------------------- harita cizimi
def harita_ciz(ax, sonuc, adim_no):
    if sonuc is None:
        # henuz algoritma secilmedi, bos harita
        adimlar = [{"secilen": None, "ardillar": [], "fringe": [], "not": ""}]
        sonuc = {"adimlar": adimlar, "yol": []}
        adim_no = 0
    adimlar = sonuc["adimlar"]
    adim = adimlar[adim_no]
    son_adim_mi = (adim_no == len(adimlar) - 1)

    ax.clear()

    # yollar ve maliyetleri
    for a, b, maliyet in yollar:
        x = [konumlar[a][0], konumlar[b][0]]
        y = [konumlar[a][1], konumlar[b][1]]
        ax.plot(x, y, color=CIZGI, linewidth=1.5, zorder=1)
        ax.text(np.mean(x), np.mean(y), str(maliyet), fontsize=8, color="#666666", zorder=2)

    # son adimdaysak bulunan yolu yesil ve kalin ciz
    if son_adim_mi and len(sonuc["yol"]) > 0:
        yol_noktalari = np.array([konumlar[s] for s in sonuc["yol"]])
        ax.plot(yol_noktalari[:, 0], yol_noktalari[:, 1], color=YOL_RENK, linewidth=5, zorder=3)

    # sehirler
    renkler = renkleri_bul(adim, genisletilenler(adimlar, adim_no))
    ax.scatter(noktalar[:, 0], noktalar[:, 1], s=180, c=renkler, edgecolors="black", zorder=4)

    # hedef her zaman belli olsun diye kirmizi halka
    hx, hy = konumlar[HEDEF]
    ax.scatter([hx], [hy], s=420, facecolors="none", edgecolors=HEDEF_RENK, linewidths=2.5, zorder=5)

    # sehir isimleri
    for i in range(len(sehirler)):
        ax.text(noktalar[i, 0] + 7, noktalar[i, 1] + 7, sehirler[i], fontsize=9, zorder=6)

    # renklerin anlami
    aciklama = []
    for renk, yazi in [(SECILEN, "Secilen"), (ARDIL, "Incelenen ardil"),
                       (GENISLETILMIS, "Genisletilmis"), (BASLANGIC_RENK, "Baslangic"),
                       (HEDEF_RENK, "Hedef")]:
        aciklama.append(Line2D([0], [0], marker="o", color="w", markerfacecolor=renk,
                               markeredgecolor="black", markersize=9, label=yazi))
    aciklama.append(Line2D([0], [0], color=YOL_RENK, linewidth=4, label="Bulunan yol"))
    ax.legend(handles=aciklama, loc="lower center", bbox_to_anchor=(0.5, -0.08),
              ncol=6, fontsize=8, frameon=False)

    ax.set_xlim(60, 600)
    ax.set_ylim(250, 590)
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------- sag panel
def panel_ciz(ax, sonuc, adim_no):
    ax.clear()
    ax.axis("off")

    if sonuc is None:
        ax.text(0.02, 0.98, "Calistirmak icin ustten bir algoritma secin.", va="top",
                ha="left", fontsize=10, transform=ax.transAxes)
        return

    adimlar = sonuc["adimlar"]
    adim = adimlar[adim_no]

    satirlar = []
    satirlar.append(sonuc["ad"] + "  -  Adim " + str(adim_no + 1) + " / " + str(len(adimlar)))
    satirlar.append("")
    # uzun aciklamalari satirlara bol
    satirlar = satirlar + textwrap.wrap(adim["not"], 52)
    if len(adim["ardillar"]) > 0:
        satirlar = satirlar + textwrap.wrap("Ardillar: " + ", ".join(adim["ardillar"]), 52)
    satirlar.append("")
    satirlar.append("Fringe:")

    if len(adim["fringe"]) == 0:
        satirlar.append("  (bos)")
    for satir in adim["fringe"]:
        satirlar.append("  " + satir)

    ax.text(0.02, 0.98, "\n".join(satirlar), va="top", ha="left", family="monospace",
            fontsize=9, transform=ax.transAxes,
            bbox=dict(boxstyle="round", facecolor="#e6e8ec", edgecolor="none", pad=0.8))


# son adimda alt satira yol, maliyet ve sure yazilir
def sonuc_yazisi(sonuc, adim_no):
    if sonuc is None:
        return ""
    if adim_no != len(sonuc["adimlar"]) - 1:
        return "Arama devam ediyor..."
    if len(sonuc["yol"]) > 0:
        yazi = "Yol: " + " -> ".join(sonuc["yol"]) + "   |   Maliyet: " + str(sonuc["maliyet"])
    else:
        yazi = "Cozum bulunamadi"
    return yazi + "   |   Sure: %.6f s" % sonuc["sure"]


# ---------------------------------------------------------------- karsilastirma tablosu
# ekranin altinda durur, sadece tamamlanan algoritmalarin satirlari doludur
def tablo_ciz(ax):
    ax.clear()
    ax.axis("off")

    satirlar = []
    for ad in tablo_sirasi:
        if ad not in tamamlananlar:
            # bu algoritma henuz calistirilip bitirilmedi
            satirlar.append([ad, "-", "-", "-"])
            continue
        s = tamamlananlar[ad]
        if len(s["yol"]) > 0:
            satirlar.append([ad, " -> ".join(s["yol"]), str(s["maliyet"]), "%.6f" % s["sure"]])
        else:
            satirlar.append([ad, "Cozum yok", "-", "%.6f" % s["sure"]])

    tablo = ax.table(cellText=satirlar,
                     colLabels=["Algoritma", "Bulunan yol", "Toplam yol maliyeti", "Calisma suresi (s)"],
                     colWidths=[0.1, 0.55, 0.17, 0.18], loc="upper center", cellLoc="left")
    tablo.auto_set_font_size(False)
    tablo.set_fontsize(9)
    tablo.scale(1, 1.25)
    # hucre ici bosluk genis sutunlarda cok buyuk oluyor, kucultuyoruz
    for hucre in tablo.get_celld().values():
        hucre.PAD = 0.02
    # baslik satirini renklendir
    for j in range(4):
        tablo[0, j].set_facecolor("#e6e8ec")
        tablo[0, j].set_text_props(fontweight="bold")
    ax.set_title("Toplu Karsilastirma (BDS haric)", fontsize=10, fontweight="bold", loc="left")


# ---------------------------------------------------------------- ana ekran
def ekran_olustur():
    fig = plt.figure(figsize=(14, 9.5))
    fig.canvas.manager.set_window_title("Arama Algoritmalari - Romanya Haritasi")

    ax_harita = fig.add_axes([0.01, 0.34, 0.6, 0.58])
    ax_panel = fig.add_axes([0.62, 0.34, 0.37, 0.58])
    ax_tablo = fig.add_axes([0.02, 0.01, 0.96, 0.22])
    alt_yazi = fig.text(0.02, 0.27, "", fontsize=10)

    # ekrani su anki duruma gore yeniden cizer
    def ciz():
        sonuc = durum["sonuc"]

        # son adima gelindiyse algoritma tamamlandi, sonucu tabloya ekle
        if sonuc is not None and durum["adim"] == son_adim():
            if durum["secili"] in tablo_sirasi:
                tamamlananlar[durum["secili"]] = sonuc

        harita_ciz(ax_harita, sonuc, durum["adim"])
        panel_ciz(ax_panel, sonuc, durum["adim"])
        tablo_ciz(ax_tablo)
        alt_yazi.set_text(sonuc_yazisi(sonuc, durum["adim"]))
        if durum["oynuyor"]:
            oynat_butonu.label.set_text("Durdur")
        else:
            oynat_butonu.label.set_text("Oynat")
        fig.canvas.draw_idle()

    def son_adim():
        if durum["sonuc"] is None:
            return 0
        return len(durum["sonuc"]["adimlar"]) - 1

    # ---------------- buton islemleri
    def algoritma_sec(ad):
        # her buton icin ayri fonksiyon dondurur
        def tikla(olay):
            durum["secili"] = ad
            durum["sonuc"] = algoritmalar[ad]()   # algoritma burada calisir, sure burada olculur
            durum["adim"] = 0
            durum["oynuyor"] = False
            zamanlayici.stop()
            ciz()
        return tikla

    def geri(olay):
        if durum["adim"] > 0:
            durum["adim"] = durum["adim"] - 1
            ciz()

    def ileri(olay):
        if durum["adim"] < son_adim():
            durum["adim"] = durum["adim"] + 1
            ciz()

    def oynat(olay):
        if durum["sonuc"] is None:
            return
        durum["oynuyor"] = not durum["oynuyor"]
        if durum["oynuyor"]:
            zamanlayici.start()
        else:
            zamanlayici.stop()
        ciz()

    def basa_don(olay):
        durum["adim"] = 0
        durum["oynuyor"] = False
        zamanlayici.stop()
        ciz()

    # otomatik oynatmada her tikte bir adim ilerle, sona gelince dur
    def zamanlayici_tik():
        if durum["adim"] < son_adim():
            durum["adim"] = durum["adim"] + 1
        else:
            durum["oynuyor"] = False
            zamanlayici.stop()
        ciz()

    # klavye: sol / sag ok ve bosluk
    def tus_basildi(olay):
        if olay.key == "left":
            geri(olay)
        elif olay.key == "right":
            ileri(olay)
        elif olay.key == " ":
            oynat(olay)

    # ---------------- butonlari olustur
    # butonlar silinmesin diye listede tutuyoruz (yoksa tiklama calismiyor)
    butonlar = []
    x = 0.01
    for ad in algoritmalar:
        b = Button(fig.add_axes([x, 0.94, 0.06, 0.045]), ad)
        b.on_clicked(algoritma_sec(ad))
        butonlar.append(b)
        x = x + 0.065

    geri_butonu = Button(fig.add_axes([0.62, 0.26, 0.08, 0.045]), "< Geri")
    ileri_butonu = Button(fig.add_axes([0.71, 0.26, 0.08, 0.045]), "Ileri >")
    oynat_butonu = Button(fig.add_axes([0.80, 0.26, 0.08, 0.045]), "Oynat")
    basa_butonu = Button(fig.add_axes([0.89, 0.26, 0.09, 0.045]), "Basa Don")
    geri_butonu.on_clicked(geri)
    ileri_butonu.on_clicked(ileri)
    oynat_butonu.on_clicked(oynat)
    basa_butonu.on_clicked(basa_don)
    butonlar = butonlar + [geri_butonu, ileri_butonu, oynat_butonu, basa_butonu]

    zamanlayici = fig.canvas.new_timer(interval=OYNATMA_HIZI)
    zamanlayici.add_callback(zamanlayici_tik)

    # matplotlib'in kendi kisayolu (sol ok = geri git) karismasin diye kapatiyoruz
    for tus in ["left", "right", " "]:
        for ayar in ["keymap.back", "keymap.forward"]:
            if tus in plt.rcParams[ayar]:
                plt.rcParams[ayar].remove(tus)
    fig.canvas.mpl_connect("key_press_event", tus_basildi)

    fig.butonlar = butonlar   # referans kaybolmasin
    fig.ciz = ciz
    ciz()
    return fig


def main():
    ekran_olustur()
    plt.show()


if __name__ == "__main__":
    main()
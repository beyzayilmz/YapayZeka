# Arama Algoritmaları

Yapay Zekâya Giriş dersi 3. projesi. UCS, IDS, BDS, A*, SMA* ve RBFS algoritmaları aynı problem üzerinde kodlandı ve her algoritmanın çalışması grafik arayüzde adım adım gösteriliyor.

## Problem

AIMA kitabındaki Romanya haritası kullanıldı (20 şehir, 23 yol).

- Başlangıç: **Arad**
- Hedef: **Bucharest**
- Sezgisel fonksiyon: Bucharest'e kuş uçuşu mesafe. A*, SMA* ve RBFS aynı sezgiseli kullanıyor.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `harita.py` | Şehirler, yollar, maliyetler, şehir koordinatları ve sezgisel değerler |
| `algoritmalar.py` | Altı algoritma. Her biri adımlarını, bulduğu yolu, maliyeti ve süreyi döndürüyor |
| `arayuz.py` | matplotlib ile grafik arayüz ve karşılaştırma tablosu |
| `requirements.txt` | Gerekli kütüphaneler |

## Kurulum ve Çalıştırma

```bash
pip install -r requirements.txt
python arayuz.py
```

Algoritmaların adımlarını arayüz olmadan konsolda görmek için:

```bash
python algoritmalar.py
```

## Kullanım

- Üstteki butonlardan bir algoritma seçilince algoritma çalışır ve süresi ölçülür.
- **Geri / İleri** butonları (klavyede sol / sağ ok) ile adımlar tek tek gezilir.
- **Oynat** (klavyede boşluk) adımları otomatik oynatır, **Başa Dön** ilk adıma döner.
- Algoritma son adıma gelince bulunan yol, toplam maliyet ve çalışma süresi ekrana yazılır ve sonuç alttaki karşılaştırma tablosuna eklenir. BDS tabloya eklenmez.

Haritadaki renkler:

| Renk | Anlamı |
|---|---|
| Sarı | O adımda seçilen düğüm |
| Mavi | O adımda incelenen ardıllar |
| Gri | Daha önce genişletilmiş düğümler |
| Yeşil | Başlangıç düğümü ve bulunan yol |
| Kırmızı | Hedef düğüm |

## Fringe Gösterimi

| Algoritma | Sağ panelde gösterilen |
|---|---|
| UCS | Öncelik kuyruğu, her düğümün g değeriyle |
| IDS | Yığın, her düğümün derinliğiyle ve o anki derinlik sınırıyla |
| BDS | İleri ve geri yönün fringe listeleri ayrı ayrı ve en iyi buluşma noktası |
| A* | Öncelik kuyruğu, her düğümün g, h ve f değerleriyle |
| SMA* | Bellek doluluğu, açık yapraklar ve bellekten silinip ebeveyninde f değeri saklanan düğümler |
| RBFS | Özyineleme yığını (her seviyede f_limit) ve bekleyen alternatifler |

## Notlar

- Algoritma önce kendi başına sonuna kadar çalışıp her adımı kaydediyor, arayüz daha sonra bu kayıtları oynatıyor. Bu yüzden görselleştirme beklemeleri ve kullanıcının adımlar arasında beklediği süre çalışma süresine dahil değil.
- Maliyetler eşit olduğunda düğümler alfabetik sırayla seçiliyor. Böylece tüm algoritmalar aynı sırayla ilerliyor.
- SMA* için bellek sınırı `algoritmalar.py` içinde `BELLEK = 6` olarak tanımlı. Bellek 5 düğümün altına inerse optimal yol belleğe sığmadığı için SMA* daha pahalı bir yol bulur ya da çözüm bulamaz.
- IDS en az adımlı yolu bulduğu için sonucu (450) diğer algoritmaların bulduğu optimal yoldan (418) farklı.
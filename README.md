# 🎮 TactPad · PC Remote

Telefonunu bilgisayarın için **düşük gecikmeli bir oyun koluna** çevirir. Windows telefonu
gerçek bir **Xbox 360** ya da **DualShock 4 (PS4)** kolu olarak görür, yani kol destekleyen her oyunda
(EA FC / FIFA, Rocket League, yarış oyunları, emülatörler…) çalışır.

**Site:** https://pc-remote-two.vercel.app

```
 iPhone (ana ekran uygulaması)          Bilgisayar (baslat.bat)
 ┌───────────────────────┐   WebRTC P2P   ┌───────────────────────────┐
 │  TactPad kol arayüzü  │ ─────────────▶ │ pcremote.py               │
 │  125 Hz, 18 bayt      │  aynı Wi-Fi,   │  → ViGEmBus sanal kol     │──▶ Oyun
 │  7 tema, düzen slotu  │  sırasız, UDP  │  → TactPad paneli (3D)    │
 └───────────────────────┘                └───────────────────────────┘
          ▲  yalnızca ilk eşleşme için: açık PeerJS sunucusu (0.peerjs.com)
```

## Öne çıkanlar (v4.0)

* **12 premium tema:** TactPad Original, **Mercedes-Benz**, **BMW M**, Spider-Man, Iron-Man, Hulk, Thor, Batman,
  Barbie, Beşiktaş, Fenerbahçe, Galatasaray. Her temada hareketli efektler ve gerçek logolar.
* **Tema paketi (gerçek logolar):** Logolar depoda veya herkese açık sitede **tutulmaz**. `pc/themepack.json` yalnızca
  Wikimedia bağlantılarını içerir; bilgisayar uygulaması ilk açılışta görselleri indirip `pc/themepack/` klasörüne
  saklar (git dışında) ve bağlanan telefona aktarır. Telefon paketi kendi hafızasında tutar. Paket yoksa temalar
  özgün yedek amblemlerle çalışır.
* **Touchpad = bilgisayar faresi:** Tek parmak gezdir = imleç, dokun = sol tık, iki parmak dokun = sağ tık,
  üç parmak dokun = orta tık, iki parmak kaydır = tekerlek. Ayarlar → Touchpad: DPI (400–3200), doğal kaydırma,
  istenirse eski "kol tuşu" modu.
* **Yumuşak geçişler:** Tema değişiminde akıcı geçiş, butonlarda basınca anında / bırakınca yumuşak renk geçişi,
  sekme ve menü animasyonları.
* **Kendi logonu ekle**, **her zaman yatay**, **tuş düzenleyici + 3 düzen slotu**, **titreşim**,
  **60/125/250 Hz akış**, **tek pencereye sığan panel**.

## Neden hızlı?

* **WebRTC DataChannel, sırasız ve yeniden göndermesiz**: TCP'deki gibi kaybolan bir paket arkadakileri bekletmez.
  Veri telefon ile bilgisayar arasında **doğrudan yerel ağda** akar; internet sunucusundan geçmez.
* **Her paket kolun tam durumunu taşır** (18 bayt). Bir paket kaybolursa bir sonraki onu zaten düzeltir.
  Bu yüzden takılı kalan tuş ya da "drop" olmaz.
* Dokunuş geldiği an gönderilir (kare beklenmez); boştayken de her 40 ms'de bir durum tekrarlanır.
* Bilgisayar tarafında sıra numarası kontrolü (eski paket atılır), 350 ms güvenlik kilidi
  (bağlantı koparsa kol kendiliğinden bırakılır), Windows zamanlayıcısı 1 ms'ye ayarlanır.
* Yerel testte gidiş-dönüş süresi ~1 ms ölçüldü. Gerçek Wi-Fi'da tipik olarak 3–10 ms.

## Kurulum: adım adım

### 1. Bilgisayar (Windows 10/11)

1. Bu depoyu indirin: GitHub'da **Code → Download ZIP**, ardından ZIP'i bir klasöre çıkarın.
2. **`baslat.bat`** dosyasına çift tıklayın. İlk açılışta şunlar otomatik yapılır:
   * Python 3.12 yoksa kurulur (winget ile).
   * Gerekli paketler yüklenir (`aiohttp`, `aiortc`, `vgamepad`).
   * **ViGEmBus** sanal kol sürücüsünün kurulum penceresi açılır: **Next → Install** deyin (yönetici onayı ister).
3. **Windows Güvenlik Duvarı** sorarsa **"Erişime izin ver"** deyin (Özel ağlar işaretli olsun).
4. Yönetim paneli ayrı bir pencerede açılır. Panelde **6 haneli bağlantı kodu** ve bir **QR kod** görürsünüz.

Sonraki açılışlarda `baslat.bat` doğrudan uygulamayı açar (birkaç saniye).

**Güncelleme:** PC Remote penceresini kapatıp **`guncelle.bat`**'ı çalıştırın. En son sürüm GitHub'dan indirilir;
kurulumunuz ve bağlantı kodunuz korunur.

### 2. Telefon (iPhone)

1. Telefon ile bilgisayar **aynı Wi-Fi ağında** olsun (mümkünse 5 GHz).
2. Paneldeki QR kodu iPhone kamerasıyla okutun **veya** https://pc-remote-two.vercel.app adresini açıp kodu girin.
3. Safari'de **Paylaş → Ana Ekrana Ekle** deyin. Bundan sonra uygulamayı **ana ekrandaki ikondan** açın:
   tam ekran açılır, adres çubuğu olmaz ve kod hatırlanır.
4. Telefonu **yatay** çevirin. Üstteki yeşil nokta ve "x ms" bağlantının hazır olduğunu gösterir.

### 3. Oyunda (EA FC / FIFA testi)

1. Oyunu açın. Kol, Windows'ta **Xbox 360 Controller** olarak görünür.
2. Oyun kolu algılamazsa Steam'de **Ayarlar → Kumanda → Steam Input**'u bu oyun için kapatmayı deneyin.
3. PlayStation tuş simgelerini görmek isterseniz panelden kol tipini **DualShock 4** yapın
   (bazı oyunlar Xbox 360 tipinde daha uyumludur; sorun olursa Xbox 360'a geri dönün).

## Kol düzeni

| Bölge | Tuşlar |
|---|---|
| Üst köşeler | L2 · L1 ··· R1 · R2 |
| Sol | **Sol analog** (dokunduğun yerde açılır), altında **yön tuşları** |
| Orta | SHARE · **Touchpad** · OPTIONS · **PS/Home** · L3 · R3 · bağlantı durumu ⚙️ |
| Sağ | △ ○ ✕ □ (parmağı kaydırarak tuşlar arasında geçilebilir), altında **sağ analog** |

⚙️ **Ayarlar** (ortadaki bağlantı göstergesine dokunun, tam ekran açılır):

* **Tuş düzeni:** *Düzenle* ile her tuşu sürükleyip taşıyın ve boyutunu %60–160 arasında ayarlayın.
  Tuşlar **üst üste binemez**: çakışacak yere taşınan tuş kenar boyunca kayar. *Varsayılan* ile sıfırlanır.
* **Görünüm:** PlayStation / Xbox simgeleri, tuş saydamlığı.
* **Analog:** dokunduğun yerde açılan / sabit, doğrusal / hassas tepki, ölü bölge.
* **Titreşim:** oyundan gelen titreşim (profil: **FIFA / EA FC**, Genel, Güçlü + güç ayarı),
  tuşa basınca tık, bağlanınca titreşim, test butonu.

### iPhone'da Bildirim / Denetim Merkezi'ni kilitlemek
Web uygulamaları ekran kenarı hareketlerini kendisi engelleyemez. iPhone'un **Rehberli Erişim** özelliği engeller:
Ayarlar → Erişilebilirlik → **Rehberli Erişim**'i açın. TactPad açıkken **yan tuşa 3 kez** basıp **Başlat** deyin.
Çıkmak için yine 3 kez basın.

### Titreşim hakkında
Oyun kola titreşim gönderdiğinde (FIFA'da şut, sert müdahale, direk, gol…) bilgisayar bunu telefona aktarır.
**FIFA / EA FC** profili kısa ve net vuruşlar verir, zayıf arka plan titreşimini yok sayar.

* **Android:** gerçek titreşim motoru kullanılır.
* **iPhone:** Safari web sitelerine titreşim motoru erişimi vermez. iOS 18 – 26.4'te ekrana dokunduğunuz anlarda
  hafif "tık" verilebiliyordu; **Apple iOS 26.5'te bunu da kapattı** ve açılabilecek bir izin ya da ayar yok.
  Bu yüzden iPhone'da titreşim anında **ekranda titreşim efekti** (kol sarsılır, kenarlar parlar) kullanılır.
  Gerçek motor titreşimi için yerel bir iOS uygulaması gerekir.

## Wi-Fi doğrudan mod (yedek yol)

İnternet yoksa ya da eşleşme sunucusuna erişilemiyorsa panelde **"Wi-Fi doğrudan"** sekmesindeki QR'ı okutun.
Telefon sayfayı doğrudan bilgisayardan açar ve WebSocket ile bağlanır. İnternet gerekmez.

## Sorun giderme

| Belirti | Çözüm |
|---|---|
| Telefonda "Bilgisayar cevap vermedi / çevrimdışı" | `baslat.bat` açık mı? Paneldeki "Eşleşme: çevrimiçi" yeşil mi? Kod doğru mu? |
| "Bilgisayar bulundu ama doğrudan bağlantı kurulamadı" | Aynı Wi-Fi ağında olun (misafir ağı ve VPN engeller), güvenlik duvarında Python'a izin verin. Paneldeki *Olay günlüğü* ayrıntı gösterir. |
| Bağlanıyor ama hiç bağlanmıyor | Telefon ile PC aynı Wi-Fi'da mı? Misafir ağlarında cihazlar birbirini göremez. Güvenlik duvarında Python'a izin verin. |
| Panelde "Sanal kol sürücüsü yok" | Uygulamayı kapatıp `baslat.bat`'ı yeniden çalıştırın; ViGEmBus kurulumu açılır. |
| Oyun kolu görmüyor | Steam Input'u kapatın; panelde kol tipini Xbox 360 yapın. |
| Gecikme yüksek | 5 GHz Wi-Fi kullanın; telefonun Düşük Güç Modu'nu kapatın. |

## Proje yapısı

```
web/            Telefondaki kol arayüzü (Vercel bu klasörü yayınlar)
  index.html    ekranlar: masaüstü uyarısı, kurulum, kol, ayarlar
  app.js        dokunma motoru + WebRTC/WebSocket bağlantısı + ikili protokol
  style.css     kol yapısı (renkler tema değişkenlerinden)
  themes.css    7 tema (tools/build_themes.py üretir, elle düzenlemeyin)
pc/
  pcremote.py   bilgisayar uygulaması (sanal kol, WebRTC, panel sunucusu)
  panel.html    TactPad paneli
  assets/       3D kol (three.js), 2D yedek kol
  requirements.txt
tools/
  build_themes.py  tema desenlerini SVG olarak çizip web/themes.css üretir
baslat.bat      tek tıkla kurulum + çalıştırma
guncelle.bat    tek tıkla güncelleme
vercel.json     Vercel ayarları (çıktı klasörü: web)
```

### Paket formatı (telefon → PC, 18 bayt, little-endian)

`u8 tip=1 · u8 - · u16 sıra · u32 tuşlar · i16 lx · i16 ly · i16 rx · i16 ry · u8 L2 · u8 R2`

Tuş bitleri: `0 ✕/A · 1 ○/B · 2 □/X · 3 △/Y · 4 L1 · 5 R1 · 6 Share · 7 Options · 8 L3 · 9 R3 · 10 PS · 11-14 ↑↓←→ · 15 Touchpad`

## v7 · Direksiyon Seti modu

Uygulama artık **ana menü** ile açılır: **Gamepad** veya **Direksiyon Seti** seçilir (Klavye ve Touchpad yakında).

### Bilgisayarın direksiyon seti görmesi (vJoy)
1. PC panelinde **Ayarlar → Direksiyon seti sürücüsü (vJoy) → Kur**'a basın. Windows yönetici izni ister; vJoy indirilir, sessizce kurulur ve cihaz 1 direksiyon için yapılandırılır (5 eksen, 32 düğme).
2. vJoy yoksa direksiyon modu yine çalışır: Xbox 360 kolu üzerinden (sol çubuk X = direksiyon, RT = gaz, LT = fren, sağ çubuk Y = debriyaj, RB/LB = vites).

### Eksen ve düğmeler (vJoy Device)
| Eksen | Görev | Düğme | Görev |
|---|---|---|---|
| X | Direksiyon | 1 / 2 | Vites yükselt / düşür |
| Y | Gaz | 3–9 | 1.–7. vites (H kalıbı) |
| Z | Fren | 10 | Geri vites |
| X Rot | Debriyaj | 11–14 | P · R · N · D |
| Y Rot | El freni | 15–27 | El freni, korna, farlar, sol/sağ sinyal, dörtlü, motor, kamera, silecek, hız sabitleyici, menü, ekstra 1–2 |

**Euro Truck Simulator 2:** Seçenekler → Kontroller → *Klavye + Direksiyon* profili → giriş cihazı **vJoy Device**. Direksiyon = X, Gaz = Y, Fren = Z, Debriyaj = X Rot. H kalıbı için *Şanzıman: H-shifter* seçip 3–10 düğmelerini atayın ya da telefonda *Vites → H vitesi oyuna: Sıralı darbe* seçin. Otomatik şanzımanda *Otomatikte vites darbesi* açık kalsın.

**Assetto Corsa (Content Manager):** Ayarlar → Assetto Corsa → Kontroller → *Direksiyon* → cihaz **vJoy Device**; Steering = X, Throttle = Y, Brakes = Z, Clutch = X Rot, Handbrake = Y Rot. *Shifter* bölümünde 1.–7. vites ve geri için 3–10 düğmeleri, *Gear up/down* için 1 / 2. Telefonda dönüş açısını (Direksiyon → Tam dönüş açısı) beğeninize göre ayarlayın.

### v7.1 · Ergonomik ve düzenlenebilir direksiyon (gerçek cihazda henüz test edilmedi)
- Varsayılan düzen: direksiyon solda (sol başparmak), pedallar sağ altta ve daha kısa, vites kolu pedalların üstünde (sağ başparmak), tuşlar ortada.
- **Ayarlar → Tuşlar**: her öğe (direksiyon, pedallar, vites, kulakçıklar, gösterge, tek tek tüm tuşlar) ayrı ayrı açılır/kapanır ve boyutlanır; tuşlar *Basılı* veya *Aç-kapa* çalışabilir.
- **Düzeni düzenle**: her öğe sürüklenip taşınır, − / + ile tek tek boyutlanır; öğeler üst üste binemez. *Solak düzen* tüm düzeni aynalar. 3 düzen kayıt yeri.
- **Çevirme şekli**: *Kaydır* (varsayılan; parmağı direksiyon üstünde sağa-sola kaydırmak) veya *Döndür*.
- Sıralı viteste direksiyon yanına koyulabilen **vites kulakçıkları** (− / +); otomatik P-R-N-D kolu yatay.

### v7.2 · Direksiyon temaları ve ETS2 kolaylıkları
- **Direksiyon Temaları** (Ayarlar → Temalar → Direksiyon Temaları): BMW M, BMW M G serisi, Mercedes-Maybach, Porsche Panamera, Ferrari, Audi R8, VW GTI, VW R-Line, Mercedes Tourismo. Her birinde markaya özgü direksiyon çizimi, göbekte gerçek logo, araç içi arka plan ve pedal malzemesi var. Direksiyon ve gamepad temaları ayrı seçilir.
- **Döndür** (varsayılan): ekrandaki direksiyon parmağı birebir izler; merkezde ölü alan sayesinde sapma olmaz.
- **Oyuna bağla** sayfası: oyunun kontrol ekranında bir işlev seçip telefonda *Gönder*'e dokunmak yeterli (eksenler süpürülür, düğmelere kısa basılır).
- **Oyun profili** (Vites sekmesi): ETS2/ATS veya Assetto Corsa seçince önerilen ayarlar yapılır ve oyunda neyi bağlamanız gerektiği yazılır.
- **Kontak** düğmesi (yeşil, el freninin yanında); el freni ve kontak *Aç-kapa*: her dokunuş oyuna bir basış gönderir, ışığı açık kalır.
- Ayarlardaki seçenekler artık küçük görsel önizlemeli kartlar.

## v8 · Windows uygulaması (tek dosya kurulum)
1. **[TactPad-Setup.exe](https://github.com/Arda8789/pc-remote/releases/latest/download/TactPad-Setup.exe)** dosyasını indirip çalıştırın (Windows 10 / 11).
2. Kurulum her şeyi kendisi yapar: uygulama, sanal kol sürücüsü (ViGEmBus), sanal direksiyon (vJoy, cihaz 1-2 yapılandırılır), güvenlik duvarı izni, ETS2/ATS telemetri eklentisi.
3. Masaüstünde **TactPad - PC Remote** simgesi oluşur. Açınca güncellemeler kontrol edilir; yeni sürüm varsa küçük bir pencerede yüzdelik çubukla indirilip uygulanır, sonra uygulama açılır.
4. Uygulama sistem tepsisinde (saatin yanında) çalışır: sağ tık → **Open** (pencereyi açar) / **Exit** (her şeyi kapatır).

Geliştirici notu: kurulum dosyası `.github/workflows/windows-installer.yml` ile GitHub'ın Windows makinesinde derlenir (PyInstaller + Inno Setup) ve Releases'a konur.
Yalnızca kod değişikliklerinde yeni kurulum gerekmez (uygulama kendini günceller); yeni Python paketi eklenirse `web/version.json` içindeki `runtime` artırılır ve kullanıcılar yeni kurulumu otomatik alır.

## v8.1
- Pedallar bırakılınca 1 saniyede yumuşakça iner; inerken tekrar tutulursa o değerden devam eder.
- Daha küçük, modern pedallar: renkli dolum, parlayan dokunma çizgisi, yeni yüzde göstergesi. Artık vitesle çakışmıyor.
- Vites kolu: sürüklerken oyuna hiçbir şey gitmez, vites topuz bırakıldığı an gönderilir. Oyunda vites atamaları artık doğru çalışır.
- ETS2/ATS: H vitesi yeniden "vites düğmeleri" olarak gider (H-shifter, debriyajla).
- Aktarmalı vites (varsayılan kapalı · Ayarlar → Vites):
  - Range (LO/HI): Düğme 29
  - Splitter (L/H): Düğme 30
  - Gönderim şekli: "Aç-kapa" veya "Konum".
- Üst orta gösterge: hız, vites, devir şeridi, hız sınırı, hız sabitleyici ve yakıt.
- PC paneli:
  - pencereyi tam doldurur
  - pencere durumunda yuvarlak köşeli
  - üst çubuk daha geniş, uygulama adı daha büyük
- Mercedes Tourismo teması sıfırdan: gece seferinde lüks yolcu salonu.

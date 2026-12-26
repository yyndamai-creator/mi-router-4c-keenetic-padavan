# Xiaomi Flash Studio

**Xiaomi Mi Router 4C**'yi (ve MT7628 akrabalarını) Çin stok yazılımından
**KeeneticOS 5.2.2**, **OpenWrt / ImmortalWrt** ya da **Padavan**'a geçiren —
istersen stoka geri döndüren — küçük bir Windows programı. Router'ı tak, ne
istediğini seç, START'a bas. Lehim yok, seri kablo yok.

**Diller:** [English](README.md) · [Русский](README.ru.md) · Türkçe

![Xiaomi Flash Studio](docs/screenshot.png)

> ⚠️ Router flash'lamak cihazı tuğlaya çevirebilir. Program her zaman önce tam
> yedek alır ve her yazmayı doğrular, ama yine de riski sana ait. Başlamadan
> güvenlik notlarını oku.

## Neden yaptım

Elimde bir sürü ucuz Mi 4C birikmişti ve evin her yerinde stok yazılımdan daha
iyisini çalıştırmak istiyordum. Bunu elle yapmak zahmetli: cihazı rootlamak,
Breed yazmak, Wi-Fi sağır kalmasın diye doğru EEPROM'u yerleştirmek, factory-mode
kilidini açmak, ana router'la olan `192.168.1.1` çakışmasını aşmak… Hata yapmak
çok kolay. Ben de bütün bu dansı tek pencereye topladım — sıkıcı ve hataya açık
adımları her seferinde aynı şekilde yapıyor.

## Neler yapar

- **KeeneticOS 5.2.2'ye geçir** — topluluğun KN-2212 yapısı.
- **OpenWrt / ImmortalWrt / Padavan'a geçir** — bu donanıma uygun her imaj.
- **Stoka geri dön** (ya da elindeki herhangi bir tam yedeğe).
- **Mevcut KeeneticOS cihazını yapılandır** — CLI üzerinden (web paneli LAN
  tarafında kapalıyken işe yarar).
- İstediğin an **tam 16 MB yedek**.
- **Sadece Breed kur** (tek seferlik root + bootloader adımı).
- **Toplu mod** — birden çok cihazı aynı ayarlarla sırayla geçir; her cihazı
  taktığında devam et, istersen birini atla ya da dur.
- **Yedek yöneticisi** — aldığın yedekleri listele (MAC, boyut, tür, tarih),
  birini geri yükle, yenisini al ya da sil.
- **Flash sonrası doğrulama** — işlemden sonra cihazı yeniden okur ve beklenen
  durum/host/SSID tutuyor mu yeşil/kırmızı ekranda gösterir.
- **Model güvenlik kontrolü** — START'tan önce cihazın bu araçla uyumlu olup
  olmadığını denetler; riskli bir durumda uyarır ya da durdurur.

Her router'ın **kendi MAC'ini ve Wi-Fi kalibrasyonunu** (cihaza özel RF-EEPROM)
korur, başkasınınkini kopyalamaz; böylece Wi-Fi menzili normal kalır. Ayrıca
tek ve temiz bir SSID kurar — **WPA2 / WPA2+WPA3 / WPA3** seçimiyle —, WPS'i ve
bazı telefonları düşüren dolaşım yönlendirmesini kapatır, saat/NTP'yi ayarlar.

## Desteklenen donanım

Xiaomi **Mi Router 4C (R4CM / KN-1310)** ve diğer MediaTek **MT7628** modelleri —
4A 100M, R4AC vb. (16 MB flash, 64 MB RAM, 2,4 GHz). Exploit ve gömülü Breed bu
kartlar içindir. AC/gigabit modellerde kullanma — çip farklı.

## Hızlı başlangıç (hazır sürüm)

1. [Releases](../../releases) sayfasından son ZIP'i indir ve aç. `firmware/`
   klasörü hazır dolu gelir, hiçbir şey aramana gerek yok.
2. `XiaomiFlashStudio.exe`'yi **Yönetici olarak** çalıştır (ağ ayarlarını değiştirir).
3. Router'ı PC'ye bir **LAN** portundan Ethernet kablosuyla bağla.
4. Üstten kablolu adaptörü seç → **Cihazı algıla**.
5. Ne istediğini seç (ör. *KeeneticOS'a dönüştür*), Wi-Fi adı ve şifresini gir,
   **START**'a bas.
6. Bitince **Bitir ve internetimi geri getir**'e bas.

Bir adımdan emin değil misin? Programda **ℹ Nasıl yapılır** düğmesi var — seçtiğin
işlem için adım adım kılavuz, üç dilde. Pencere arka planda kalır, yani kılavuzu
okurken aynı anda programı da kullanabilirsin.

### İndirdiğini doğrula (SmartScreen)

EXE imzalı bir sertifikayla imzalı değil (ücretli bir şey), bu yüzden Windows
SmartScreen ilk çalıştırmada uyarabilir — *Daha fazla bilgi → Yine de çalıştır*.
İndirdiğin dosyanın bizim derlediğimizle birebir aynı olduğundan emin olmak için
ZIP'in yanındaki `.sha256` değerini karşılaştır; ZIP içinde her dosyanın özetini
tutan bir `SHA256SUMS.txt` de var. PowerShell'de:

```powershell
Get-FileHash .\XiaomiFlashStudio-1.2.0-win64.zip -Algorithm SHA256
```

Çıkan değer `.sha256` dosyasındakiyle aynıysa dosya sağlamdır. Her sürüm zaten
bu reponun kendi **GitHub Actions** sunucusunda, kaynaktan derlenir.

## Kaynaktan çalıştırma

```bash
python app.py        # tkinter + requests olan Python 3.x, Yönetici olarak
```

Firmware imajlarını bir kez indir (repoda tutulmuyorlar):

```powershell
powershell -ExecutionPolicy Bypass -File tools\fetch-firmware.ps1
```

Tek dosyalık EXE'yi derle:

```powershell
powershell -ExecutionPolicy Bypass -File build-exe.ps1
```

## Firmware

Sürüm ZIP'i EXE'nin yanında üç hazır imaj getirir ve program `firmware/`
klasöründen otomatik alır — hiçbir şey seçmen gerekmez:

- **KeeneticOS 5.2.2** (topluluk KN-2212 yapısı) — asıl hedef.
- **Padavan 3.4.3.9** (MI-4C) — alternatif özel yazılım.
- **Stok MiWiFi 2.14.506** (Çince) — dönüştürülen routerı geri almak için.

İmajlar bu repoda tutulmuyor (üçüncü-taraf yapılar) ama **bu projenin kendi
[`firmware-assets`](../../releases/tag/firmware-assets) release'inde yedeklenir**,
böylece upstream bir repo dosyalarını taşısa ya da silse bile indirme çalışmaya
devam eder. Araç önce bizim aynadan, sonra orijinal
[xiv3r Mi-4C imaj reposundan](https://github.com/xiv3r/Xiaomi-Router-4C-OpenWRT-Image-Builder)
ve [irisvn Padavan reposundan](https://github.com/irisvn/Xiaomi-Padavan) indirir,
hangi kaynak yanıt verirse versin SHA-256 doğrular. Kaynaktan mı çalıştırıyorsun?
`tools\fetch-firmware.ps1` aynı üçünü indirir. İstersen herhangi bir alana kendi
OpenWrt / ImmortalWrt ya da yedek imajını da verebilirsin.

## Nasıl çalışır (kısaca)

1. Stok cihazı OpenWRTInvasion exploit'iyle ağ üzerinden **rootlar**, bir root
   kabuğu açar ve **Breed**'i bootloader bölümüne yazar (doğrulamalı).
2. **Breed**'e yeniden başlar, **tam 16 MB yedek** alır.
3. Hedef imajı kurar/yazar. 16 MB'lık KeeneticOS imajında cihazın kendi EEPROM'u
   ve provisioning verisi yerleştirilir; OS-bölgesi imajında ise yalnızca
   firmware yazılır, bootloader ve EEPROM yerinde kalır.
4. Yeni yazılımı başlatır ve **CLI üzerinden yapılandırır**; böylece web ilk
   kurulum sihirbazı hiç çalışmaz (o sihirbaz Wi-Fi ayarlarını siler).

Ana router da `192.168.1.1`'deyken kablo üzerinden router'a ulaşmak; kaynağa
bağlı soket ve sabitlenmiş bir host route ile çözülür; **Bitir**'e basınca ağ
normale döner.

## Güvenlik

- Her flash'tan önce **tam yedek** alınır ve her yazma, yeniden başlatmadan önce
  doğrulanır. Yedeği sakla — geri dönüş yolun o.
- **Bu** donanıma ait doğru imajı kullan. Yanlış imaj cihazı tuğlalaştırabilir.
- Dönüştürülmüş cihaza resmi Keenetic OTA güncellemesi kurma.
- Yazma sırasında cihazın gücünü kesme.

## Teşekkürler ve lisans

Zor kısımları çözen insanların emeği üzerine kuruldu: **Breed** (hackpascal),
**OpenWRTInvasion** exploit'i, **OpenWrt / ImmortalWrt** ve Mi-4C imaj yapıcısı
**xiv3r**. Bkz. [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).

**GPL-3.0** ile lisanslıdır — bkz. [LICENSE](LICENSE).

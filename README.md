# PyQR - Masaüstü QR Kod Oluşturucu

Modern, kullanıcı dostu, karanlık/aydınlık tema destekli ve gelişmiş görsel özelleştirme seçeneklerine sahip masaüstü QR kod oluşturucu uygulaması.

---

## 🚀 Özellikler

### 1. Çoklu Veri Türü Desteği
- 🌐 **URL / Düz Metin:** Web bağlantıları veya serbest metin girişi.
- 📶 **Wi-Fi Ağı:** Ağ Adı (SSID), Şifre (göster/gizle seçeneğiyle), Şifreleme Türü (WPA/WPA2, WEP, Şifresiz) ve Gizli Ağ (Hidden SSID) desteği.
- 📇 **vCard (Dijital Kartvizit):** Ad, Soyad, Telefon, E-Posta, Şirket ve Ünvan bilgileriyle telefon rehberine doğrudan taranıp eklenebilir kartvizit standardı (vCard 3.0).
- ✉️ **E-Posta & SMS:** Alıcı adresi/numarası, konu ve hazır mesaj içeriği ile tek tıkla e-posta veya SMS gönderme şablonu.

### 2. Gelişmiş Görsel Özelleştirme
- 🎨 **Ön Plan ve Arka Plan Renkleri:** Hem HEX kodu ile doğrudan giriş hem de sistem renk seçici penceresi (`colorchooser`).
- 🌈 **Hazır Renk Paletleri:** Klasik, Gece Mavisi, Zümrüt Yeşili, Siber Kırmızı, Neon Mor ve Koyu Antrasit tek tıkla uygulanabilir temalar.
- 🖼️ **Merkeze Logo Ekleme:** Bilgisayarınızdan `.png` veya `.jpg` formatında logo seçimi. Logo eklendiğinde QR kodun okunabilirliğini korumak için hata düzeltme seviyesi otomatik olarak **%30 (H)** seviyesine yükseltilir ve logonun arkasına temiz bir koruma dolgusu eklenir.
- 🛡️ **Hata Düzeltme Seviyeleri:** L (%7), M (%15), Q (%25), H (%30).
- 📐 **Kenar Boşluğu (Quiet Zone):** 1 ile 10 modül arasında hassas kaydırıcı (slider) ayarı.
- 🔍 **Modül Boyutu / Çözünürlük:** Çıktı çözünürlüğünü optimize eden kaydırıcı ayarı.

### 3. Canlı Önizleme ve Dışa Aktarma
- ⚡ **Akıllı Canlı Önizleme:** Veri girildikçe veya renk/logo değiştikçe anlık ve akıcı (debounced) görsel güncelleme.
- ⚠️ **Kontrast Analizi ve Uyarı Sistemi:** Ön plan ve arka plan renkleri birbirine çok yakınsa (örneğin beyaz zemin üzerine sarı modüller) arayüzde kullanıcıyı uyaran dinamik uyarı kartı.
- 💾 **Yüksek Çözünürlüklü PNG Dışa Aktarma:** 1024x1024 px ve 300 DPI kalitesinde baskıya hazır PNG çıktısı.
- 📐 **Vektörel SVG Dışa Aktarma:** Web ve tasarım araçları (Figma, Illustrator) için sınırsız ölçeklenebilir saf vektör formatı (logo desteğiyle).
- 📋 **Panoya Kopyalama (Clipboard):** Üretilen QR kod görselini doğrudan panoya kopyalama.
- 🌙 / ☀️ **Karanlık & Aydınlık Tema:** Sistem ile uyumlu modern arayüz.

---

## 📁 Proje Mimarisi

```
PyQR/
│
├── main.py              # Uygulama giriş noktası ve ana pencere denetleyicisi
├── qr_engine.py         # QR kod üretimi, vCard/Wi-Fi formatlama, logo işleme backend sınıfı
├── ui_components.py     # Üst bar, sekmeli veri paneli, renk seçiciler ve önizleme bileşenleri
├── requirements.txt     # Bağımlılık listesi
└── README.md            # Dokümantasyon
```

---

## 🛠️ Kurulum ve Çalıştırma

### Gereksinimler
- Python 3.10 veya üzeri
- Windows / macOS / Linux

### 1. Bağımlılıkları Yükleme
Proje dizininde bir terminal (PowerShell veya Komut İstemi) açın ve şu komutu çalıştırın:

```bash
pip install -r requirements.txt
```

### 2. Uygulamayı Başlatma
```bash
python main.py
```

---

## 📦 PyInstaller ile Tek Dosya (.exe) Haline Getirme

Uygulamayı Python yüklü olmayan herhangi bir Windows bilgisayarda çalıştırmak üzere tek bir `PyQR.exe` dosyasına dönüştürmek için:

### 1. PyInstaller'ı Yükleyin (eğer yüklü değilse)
```bash
pip install pyinstaller
```

### 2. Exe Oluşturma Komutunu Çalıştırın
`customtkinter` bileşen ve tema dosyalarının eksiksiz dahil edilmesi için `--collect-all customtkinter` bayrağı kullanılmalıdır:

```bash
pyinstaller --noconsole --onefile --collect-all customtkinter --name "PyQR" main.py
```

İşlem tamamlandığında tek dosyalık çalıştırılabilir `PyQR.exe` uygulaması `dist/` klasörü içerisinde hazır olacaktır.

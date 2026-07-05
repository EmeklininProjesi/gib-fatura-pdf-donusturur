# GİB e-Arşiv Fatura → PDF Dönüştürücü

GİB e-Arşiv portalından toplu indirilen fatura arşivlerini (`.zip` / `.rar` içindeki `.html` fatura dosyalarını) otomatik olarak **PDF'e çevirir** ve dosyaları **alıcı adı + fatura numarası** ile adlandırarak kaydeder.

Windows'ta programlama bilgisi gerektirmeden, hazır `.bat` dosyalarına çift tıklayarak kullanılabilir.

## Özellikler

- GİB'den indirilen `.zip` ve `.rar` arşivlerini otomatik açar (klasördeki tek tek `.html` dosyalarını da destekler)
- Fatura HTML'inden **alıcı adını** ve **fatura numarasını** otomatik çıkarır
- HTML'i gerçek bir tarayıcı motoruyla (Chromium/Playwright) PDF'e render eder — QR kod dahil, orijinal görünüm korunur
- Çıktı dosyalarını `AliciAdi_FaturaNo.pdf` olarak isimlendirir
- Aynı isimde dosya varsa üzerine yazmaz, `(1)`, `(2)` ekler

## Kurulum

**Gereksinimler:** Windows, [Python 3.9+](https://www.python.org/downloads/) (kurulumda **"Add Python to PATH"** kutusunu işaretleyin)

1. Bu repoyu indirin (Code → Download ZIP) ve çıkartın.
2. Klasöre girip **`1_Kurulum.bat`** dosyasına çift tıklayın.
   - Bu, gerekli Python paketlerini (`rarfile`, `beautifulsoup4`, `playwright`) ve Chromium tarayıcı motorunu otomatik kurar. Sadece ilk seferde yapılır.
3. `.rar` içerikleri için RAR açma aracı gerekir (WinRAR veya `unrar`/`unar`). `.zip` dosyaları için ekstra bir şeye gerek yoktur.

## Kullanım

1. GİB'den indirdiğiniz `.zip`/`.rar` fatura arşivlerini **`Gelen_Faturalar`** klasörüne kopyalayın.
2. **`2_Faturalari_Donustur.bat`** dosyasına çift tıklayın.
3. Sonuçları **`PDF_Ciktilari`** klasöründe bulun.

## Klasör yapısı

```
gib_pdf_tool/
├── 1_Kurulum.bat              # ilk kurulum (tek seferlik)
├── 2_Faturalari_Donustur.bat  # dönüştürme işlemini başlatır
├── gib_fatura_pdf.py          # ana script
├── Gelen_Faturalar/           # buraya .zip/.rar dosyalarınızı atın
└── PDF_Ciktilari/             # PDF çıktılar burada oluşur
```

## Nasıl çalışır?

Script, GİB'in standart e-Arşiv fatura HTML şablonundaki `SAYIN` etiketinin altındaki alıcı adını ve `Fatura No:` alanındaki değeri okuyarak dosya adını oluşturur. HTML, Playwright ile başlatılan headless Chromium tarayıcısında açılıp `A4` PDF olarak kaydedilir.

## Önemli Notlar

- ⚠️ **`Gelen_Faturalar` ve `PDF_Ciktilari` klasörlerine gerçek faturalarınızı koyduğunuzda, bu klasörler `.gitignore` ile Git takibi dışında tutulur.** Kendi faturalarınızı (kişisel veri / TCKN içerdiği için) yanlışlıkla public bir repoya push etmeyin.
- Bu araç GİB'in resmi bir ürünü değildir, bağımsız bir yardımcı script'tir. Kendi sorumluluğunuzda kullanınız.
- Farklı bir e-Fatura/e-Arşiv şablonu kullanıyorsanız (özel entegratör vb.), HTML yapısı farklı olabileceğinden alıcı adı/fatura no çıkarım mantığının (`extract_invoice_info` fonksiyonu) güncellenmesi gerekebilir.

## Lisans

MIT — özgürce kullanabilir, değiştirebilir, dağıtabilirsiniz.

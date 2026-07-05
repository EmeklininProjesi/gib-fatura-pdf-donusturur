"""
GİB e-Arşiv Fatura RAR -> PDF Dönüştürücü
==========================================

Ne yapar?
- Belirttiğin klasördeki tüm .rar dosyalarını (GİB'den indirdiğin e-arşiv
  fatura arşivleri) otomatik açar.
- Her RAR içindeki .html fatura dosyasını bulur.
- HTML içinden "SAYIN" alanındaki ALICI ADINI ve "Fatura No" alanını okur.
- HTML'i PDF'e dönüştürür (QR kod dahil, tarayıcı motoruyla render eder).
- PDF'i "AliciAdi_FaturaNo.pdf" adıyla çıktı klasörüne kaydeder.

Ayrıca çıkarılmış (rar'dan çıkmış) tek tek .html dosyalarını da
INPUT_DIR içine koyarsan onları da işler (rar şart değil).

KURULUM (bir kere yapılır)
---------------------------
1) Python 3.9+ kurulu olmalı (https://www.python.org/downloads/)

2) Terminal / Komut İstemi açıp şu paketleri kur:

    pip install rarfile beautifulsoup4 playwright
    playwright install chromium

3) RAR açabilmek için sisteminde bir "unrar" aracı olmalı.
   - Windows: WinRAR kuruluysa genelde otomatik bulunur. Bulunamazsa
     UNRAR_TOOL_PATH değişkenine unrar.exe'nin tam yolunu yaz
     (örn: r"C:\\Program Files\\WinRAR\\UnRAR.exe").
   - Mac: `brew install unrar` veya `brew install unar`
   - Linux: `sudo apt install unrar` veya `sudo apt install unar`

KULLANIM
--------
Bu dosyayı .bat dosyalarıyla birlikte kullanıyorsan hiçbir şey değiştirmene
gerek yok: script kendi bulunduğu klasörün içinde otomatik olarak
"Gelen_Faturalar" ve "PDF_Ciktilari" adlı iki klasör kullanır (yoksa
kendisi oluşturur). GİB'den indirdiğin .rar dosyalarını "Gelen_Faturalar"
klasörüne atman yeterli.

Farklı klasörler kullanmak istersen aşağıdaki INPUT_DIR / OUTPUT_DIR
satırlarını tam yol vererek değiştirebilirsin.
"""

import os
import re
import glob
import shutil
import tempfile
import unicodedata
import zipfile

import rarfile
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

# ============================ AYARLAR ============================
# Script'in bulunduğu klasör (bat dosyaları da burada olacak)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# RAR / HTML dosyalarının bulunduğu klasör
INPUT_DIR = os.path.join(BASE_DIR, "Gelen_Faturalar")

# Dönüştürülen PDF'lerin kaydedileceği klasör
OUTPUT_DIR = os.path.join(BASE_DIR, "PDF_Ciktilari")

# Eğer sistemde unrar bulunamıyorsa, tam yolunu buraya yaz. Bulunuyorsa
# None bırak.
UNRAR_TOOL_PATH = None   # örn: r"C:\Program Files\WinRAR\UnRAR.exe"
# ===================================================================

if UNRAR_TOOL_PATH:
    rarfile.UNRAR_TOOL = UNRAR_TOOL_PATH


def sanitize_filename(name: str) -> str:
    """Dosya adında sorun çıkaracak karakterleri temizler."""
    if not name:
        return "Bilinmeyen"
    name = unicodedata.normalize("NFC", name)
    name = re.sub(r'[\\/*?:"<>|]', "", name)
    name = re.sub(r"\s+", " ", name).strip()
    name = name.strip(" ,.")
    return name or "Bilinmeyen"


def extract_invoice_info(html_path: str):
    """HTML fatura dosyasından alıcı adı ve fatura numarasını çıkarır."""
    with open(html_path, "r", encoding="utf-8", errors="replace") as f:
        soup = BeautifulSoup(f.read(), "html.parser")

    # --- Alıcı adı: "SAYIN" yazan <span>'in bulunduğu <tr>'den
    #     bir sonraki <tr> içindeki metin ---
    alici_adi = None
    sayin_span = soup.find("span", string=re.compile(r"^\s*SAYIN\s*$"))
    if sayin_span:
        sayin_tr = sayin_span.find_parent("tr")
        if sayin_tr:
            next_tr = sayin_tr.find_next_sibling("tr")
            if next_tr:
                text = next_tr.get_text(separator=" ", strip=True)
                # "Hakan Kolay , " gibi sondaki virgülü temizle
                alici_adi = text.rstrip(", ").strip()

    # --- Fatura No: "Fatura No:" yazan <span>'in bulunduğu <td>'nin
    #     yanındaki <td> ---
    fatura_no = None
    fatura_no_span = soup.find("span", string=re.compile(r"Fatura No"))
    if fatura_no_span:
        label_td = fatura_no_span.find_parent("td")
        if label_td:
            value_td = label_td.find_next_sibling("td")
            if value_td:
                fatura_no = value_td.get_text(strip=True)

    return sanitize_filename(alici_adi), sanitize_filename(fatura_no)


def html_to_pdf(html_path: str, pdf_path: str, browser):
    """Playwright ile HTML dosyasını PDF'e dönüştürür."""
    page = browser.new_page()
    page.goto("file://" + os.path.abspath(html_path))
    page.wait_for_timeout(300)  # QR kodun (canvas) çizilmesi için kısa bekleme
    page.pdf(path=pdf_path, format="A4", print_background=True)
    page.close()


def find_html_in_folder(folder: str):
    htmls = glob.glob(os.path.join(folder, "**", "*.html"), recursive=True)
    return htmls


def process_all():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    rar_files = glob.glob(os.path.join(INPUT_DIR, "*.rar"))
    zip_files = glob.glob(os.path.join(INPUT_DIR, "*.zip"))
    loose_html_files = glob.glob(os.path.join(INPUT_DIR, "*.html"))

    if not rar_files and not zip_files and not loose_html_files:
        print(f"UYARI: '{INPUT_DIR}' klasöründe .rar, .zip veya .html dosyası bulunamadı.")
        print("Lütfen GİB'den indirdiğin dosyaları bu klasöre kopyala:")
        print(f"  {INPUT_DIR}")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # 1) RAR dosyalarını işle
        for rar_path in rar_files:
            print(f"\nİşleniyor: {os.path.basename(rar_path)}")
            with tempfile.TemporaryDirectory() as tmp_dir:
                try:
                    with rarfile.RarFile(rar_path) as rf:
                        rf.extractall(tmp_dir)
                except rarfile.Error as e:
                    print(f"  HATA: RAR açılamadı ({e}). unrar aracı kurulu mu kontrol et.")
                    continue

                html_files = find_html_in_folder(tmp_dir)
                if not html_files:
                    print("  UYARI: Bu RAR içinde .html dosyası bulunamadı, atlanıyor.")
                    continue

                for html_path in html_files:
                    convert_one(html_path, browser)

        # 2) ZIP dosyalarını işle (GİB e-arşiv genelde bu formatta iniyor)
        for zip_path in zip_files:
            print(f"\nİşleniyor: {os.path.basename(zip_path)}")
            with tempfile.TemporaryDirectory() as tmp_dir:
                try:
                    with zipfile.ZipFile(zip_path) as zf:
                        zf.extractall(tmp_dir)
                except zipfile.BadZipFile as e:
                    print(f"  HATA: ZIP açılamadı ({e}).")
                    continue

                html_files = find_html_in_folder(tmp_dir)
                if not html_files:
                    print("  UYARI: Bu ZIP içinde .html dosyası bulunamadı, atlanıyor.")
                    continue

                for html_path in html_files:
                    convert_one(html_path, browser)

        # 3) Klasördeki tek tek (arşiv dışı) .html dosyalarını işle
        for html_path in loose_html_files:
            print(f"\nİşleniyor: {os.path.basename(html_path)}")
            convert_one(html_path, browser)

        browser.close()

    print("\nTamamlandı.")


def convert_one(html_path: str, browser):
    alici_adi, fatura_no = extract_invoice_info(html_path)
    output_name = f"{alici_adi}_{fatura_no}.pdf"
    output_path = os.path.join(OUTPUT_DIR, output_name)

    # Aynı isimde dosya varsa üzerine yazmak yerine numaralandır
    counter = 1
    base_output_path = output_path
    while os.path.exists(output_path):
        name_wo_ext = base_output_path[:-4]
        output_path = f"{name_wo_ext} ({counter}).pdf"
        counter += 1

    html_to_pdf(html_path, output_path, browser)
    print(f"  -> Kaydedildi: {os.path.basename(output_path)}")


if __name__ == "__main__":
    process_all()

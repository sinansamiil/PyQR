"""
qr_engine.py - PyQR Backend Modülü
QR kod üretimi, veri biçimlendirme, logo yerleştirme, renk yönetimi ve dışa aktarma işlemleri.
"""

from __future__ import annotations

import base64
import io
import math
import os
import subprocess
import tempfile
import urllib.parse
from typing import Optional, Tuple

from PIL import Image, ImageDraw, ImageOps
import qrcode
from qrcode.constants import (
    ERROR_CORRECT_L,
    ERROR_CORRECT_M,
    ERROR_CORRECT_Q,
    ERROR_CORRECT_H,
)

# Hata düzeltme seviyeleri haritası
ERROR_CORRECTION_LEVELS = {
    "L": ERROR_CORRECT_L,  # ~%7
    "M": ERROR_CORRECT_M,  # ~%15
    "Q": ERROR_CORRECT_Q,  # ~%25
    "H": ERROR_CORRECT_H,  # ~%30
}

ERROR_CORRECTION_LABELS = {
    "L": "L (%7 Düzeltme)",
    "M": "M (%15 Düzeltme)",
    "Q": "Q (%25 Düzeltme)",
    "H": "H (%30 Yüksek Düzeltme)",
}


def hex_to_rgb(hex_code: str) -> Tuple[int, int, int]:
    """HEX renk kodunu (örn. #1E40AF veya 1E40AF) RGB (r, g, b) değerine çevirir."""
    hex_code = hex_code.strip().lstrip("#")
    if len(hex_code) == 3:
        hex_code = "".join(c * 2 for c in hex_code)
    if len(hex_code) != 6:
        return (0, 0, 0)
    try:
        r = int(hex_code[0:2], 16)
        g = int(hex_code[2:4], 16)
        b = int(hex_code[4:6], 16)
        return (r, g, b)
    except ValueError:
        return (0, 0, 0)


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    """RGB demetini #RRGGBB biçiminde döndürür."""
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def get_relative_luminance(rgb: Tuple[int, int, int]) -> float:
    """WCAG 2.0 standardına göre bağıl parlaklığı hesaplar."""
    def channel_luminance(val: int) -> float:
        c = val / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r = channel_luminance(rgb[0])
    g = channel_luminance(rgb[1])
    b = channel_luminance(rgb[2])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def calculate_contrast_ratio(hex_fg: str, hex_bg: str) -> float:
    """İki renk arasındaki kontrast oranını (1.0 ile 21.0 arasında) hesaplar."""
    rgb_fg = hex_to_rgb(hex_fg)
    rgb_bg = hex_to_rgb(hex_bg)
    l1 = get_relative_luminance(rgb_fg)
    l2 = get_relative_luminance(rgb_bg)

    lighter = max(l1, l2)
    darker = min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def escape_wifi_string(val: str) -> str:
    """Wi-Fi SSID veya şifresindeki özel karakterleri kaçar."""
    for char in ("\\", ";", ",", ":", '"'):
        val = val.replace(char, f"\\{char}")
    return val


def format_wifi_data(ssid: str, password: str = "", auth_type: str = "WPA", hidden: bool = False) -> str:
    """
    Wi-Fi bağlantı dizesi üretir.
    Biçim: WIFI:T:<WPA|WEP|nopass>;S:<ssid>;P:<password>;H:<true|false>;;
    """
    auth = auth_type.upper()
    if auth in ("NONE", "ŞİFRESİZ", "NOPASS", "NO PASSWORD"):
        auth_tag = "nopass"
        pass_field = ""
    elif "WEP" in auth:
        auth_tag = "WEP"
        pass_field = f"P:{escape_wifi_string(password)};"
    else:
        auth_tag = "WPA"
        pass_field = f"P:{escape_wifi_string(password)};"

    hidden_field = "H:true;" if hidden else ""
    return f"WIFI:T:{auth_tag};S:{escape_wifi_string(ssid)};{pass_field}{hidden_field};"


def format_vcard_data(
    first_name: str,
    last_name: str = "",
    phone: str = "",
    email: str = "",
    company: str = "",
    title: str = "",
    note: str = "",
    website: str = "",
) -> str:
    """Rehbere eklenebilir vCard 3.0 dizesi üretir."""
    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{last_name};{first_name};;;",
        f"FN:{first_name} {last_name}".strip(),
    ]
    if company:
        lines.append(f"ORG:{company}")
    if title:
        lines.append(f"TITLE:{title}")
    if phone:
        lines.append(f"TEL;TYPE=CELL,VOICE:{phone}")
    if email:
        lines.append(f"EMAIL;TYPE=INTERNET,WORK:{email}")
    if website:
        lines.append(f"URL:{website}")
    if note:
        lines.append(f"NOTE:{note}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def format_email_data(to: str, subject: str = "", body: str = "") -> str:
    """E-posta QR bağlantı dizesi (mailto:) üretir."""
    params = []
    if subject:
        params.append(f"subject={urllib.parse.quote(subject)}")
    if body:
        params.append(f"body={urllib.parse.quote(body)}")
    query = f"?{'&'.join(params)}" if params else ""
    return f"mailto:{to.strip()}{query}"


def format_sms_data(phone: str, message: str = "") -> str:
    """SMS QR bağlantı dizesi (smsto:) üretir."""
    clean_phone = phone.strip()
    if message:
        return f"smsto:{clean_phone}:{message}"
    return f"smsto:{clean_phone}"


class QREngine:
    """QR kod üretimini ve görsel manipülasyonları yöneten ana motor sınıfı."""

    def __init__(self):
        self.last_qr_image: Optional[Image.Image] = None
        self.last_qr_matrix: Optional[list[list[bool]]] = None
        self.last_data: str = ""
        self.last_error_correction: str = "M"

    def generate(
        self,
        data: str,
        error_correction: str = "M",
        box_size: int = 10,
        border: int = 4,
        fill_color: str = "#000000",
        back_color: str = "#FFFFFF",
        logo_path: Optional[str] = None,
        target_size: Optional[Tuple[int, int]] = None,
    ) -> Image.Image:
        """
        Belirtilen parametrelerle yüksek kaliteli PIL QR görseli üretir.
        Eğer logo_path belirtilmişse hata düzeltme otomatik olarak 'H' (%30) yapılır.
        """
        if not data or not data.strip():
            raise ValueError("QR kod için veri boş olamaz.")

        has_logo = bool(logo_path and os.path.isfile(logo_path))

        # Logo varsa hata düzeltmeyi otomatik H seviyesine çek
        actual_ec_key = "H" if has_logo else error_correction.upper()
        ec_constant = ERROR_CORRECTION_LEVELS.get(actual_ec_key, ERROR_CORRECT_M)

        qr = qrcode.QRCode(
            version=None,
            error_correction=ec_constant,
            box_size=box_size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)

        self.last_qr_matrix = qr.get_matrix()
        self.last_data = data
        self.last_error_correction = actual_ec_key

        # QR kod görselini üret
        qr_img = qr.make_image(
            fill_color=fill_color,
            back_color=back_color,
        ).convert("RGBA")

        # Logo yerleştirme
        if has_logo and logo_path:
            qr_img = self._embed_logo(qr_img, logo_path, back_color, fill_color)

        # Hedef boyut (target_size) istenmişse kaliteli ölçekleme
        if target_size:
            qr_img = qr_img.resize(target_size, resample=Image.Resampling.LANCZOS)

        self.last_qr_image = qr_img
        return qr_img

    def _embed_logo(
        self,
        qr_img: Image.Image,
        logo_path: str,
        back_color: str,
        fill_color: str,
    ) -> Image.Image:
        """
        Logoyu QR kodun merkezine orantılı, arkasında temiz dolgu kutusuyla yerleştirir.
        Logo boyutu QR boyutunun maksimum %22'si oranında tutulur.
        """
        try:
            with Image.open(logo_path) as raw_logo:
                logo = raw_logo.convert("RGBA")
        except Exception as e:
            # Logo açılamazsa QR kod olduğu gibi döner
            return qr_img

        qr_w, qr_h = qr_img.size

        # Logo maksimum boyutu: QR genişliğinin %22'si
        max_logo_dim = int(min(qr_w, qr_h) * 0.22)
        if max_logo_dim < 10:
            max_logo_dim = 10

        # En-boy oranını koruyarak yeniden boyutlandır
        logo_w, logo_h = logo.size
        ratio = min(max_logo_dim / logo_w, max_logo_dim / logo_h)
        new_w = max(1, int(logo_w * ratio))
        new_h = max(1, int(logo_h * ratio))
        resized_logo = logo.resize((new_w, new_h), resample=Image.Resampling.LANCZOS)

        # Arka plan dolgu kutusu (padding)
        padding = max(6, int(max_logo_dim * 0.15))
        bg_box_w = new_w + padding * 2
        bg_box_h = new_h + padding * 2

        # Dolgu kutusu için çizim yap
        # Hafif yuvarlatılmış köşeli dolgu
        radius = max(4, int(padding * 0.75))
        bg_pad = Image.new("RGBA", (bg_box_w, bg_box_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(bg_pad)

        bg_rgb = hex_to_rgb(back_color)
        fg_rgb = hex_to_rgb(fill_color)

        # Dolgu gövdesi (arka plan renginde)
        draw.rounded_rectangle(
            [(0, 0), (bg_box_w - 1, bg_box_h - 1)],
            radius=radius,
            fill=(bg_rgb[0], bg_rgb[1], bg_rgb[2], 255),
            outline=(fg_rgb[0], fg_rgb[1], fg_rgb[2], 80),
            width=1,
        )

        # Dolguyu ve logoyu QR üzerine yapıştır
        pos_x = (qr_w - bg_box_w) // 2
        pos_y = (qr_h - bg_box_h) // 2
        qr_img.paste(bg_pad, (pos_x, pos_y), bg_pad)

        logo_pos_x = (qr_w - new_w) // 2
        logo_pos_y = (qr_h - new_h) // 2
        qr_img.paste(resized_logo, (logo_pos_x, logo_pos_y), resized_logo)

        return qr_img

    def generate_svg(
        self,
        data: str,
        error_correction: str = "M",
        border: int = 4,
        fill_color: str = "#000000",
        back_color: str = "#FFFFFF",
        logo_path: Optional[str] = None,
        dimension_px: int = 1024,
    ) -> str:
        """
        QR kodu saf, ölçeklenebilir SVG vektör formatında üretir.
        Eğer logo varsa, logoyu da base64 gömülü görsel ve arka plan dolgusu olarak ekler.
        """
        has_logo = bool(logo_path and os.path.isfile(logo_path))
        actual_ec_key = "H" if has_logo else error_correction.upper()
        ec_constant = ERROR_CORRECTION_LEVELS.get(actual_ec_key, ERROR_CORRECT_M)

        qr = qrcode.QRCode(
            version=None,
            error_correction=ec_constant,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)

        matrix = qr.get_matrix()
        modules_count = len(matrix)

        # SVG path oluştur (tüm siyah modülleri tek bir path'te birleştir)
        path_parts = []
        for r_idx, row in enumerate(matrix):
            for c_idx, cell in enumerate(row):
                if cell:
                    path_parts.append(f"M{c_idx},{r_idx}h1v1h-1z")
        path_data = "".join(path_parts)

        # Logo öğesi (varsa)
        logo_svg_elem = ""
        if has_logo and logo_path:
            try:
                with Image.open(logo_path) as raw_logo:
                    logo = raw_logo.convert("RGBA")
                    buf = io.BytesIO()
                    logo.save(buf, format="PNG")
                    b64_logo = base64.b64encode(buf.getvalue()).decode("ascii")

                # SVG koordinatlarında logo boyutu
                max_logo_dim = modules_count * 0.22
                w, h = logo.size
                scale = min(max_logo_dim / w, max_logo_dim / h)
                lw = w * scale
                lh = h * scale
                lx = (modules_count - lw) / 2
                ly = (modules_count - lh) / 2

                # Arka plan dolgu kutusu
                pad = max(1.0, max_logo_dim * 0.15)
                bw = lw + pad * 2
                bh = lh + pad * 2
                bx = (modules_count - bw) / 2
                by = (modules_count - bh) / 2

                logo_svg_elem = (
                    f'<rect x="{bx:.2f}" y="{by:.2f}" width="{bw:.2f}" height="{bh:.2f}" '
                    f'rx="1" fill="{back_color}" stroke="{fill_color}" stroke-opacity="0.3" stroke-width="0.1"/>\n'
                    f'<image x="{lx:.2f}" y="{ly:.2f}" width="{lw:.2f}" height="{lh:.2f}" '
                    f'href="data:image/png;base64,{b64_logo}"/>\n'
                )
            except Exception:
                logo_svg_elem = ""

        svg_content = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {modules_count} {modules_count}" '
            f'width="{dimension_px}" height="{dimension_px}">\n'
            f'  <rect width="100%" height="100%" fill="{back_color}"/>\n'
            f'  <path fill="{fill_color}" d="{path_data}"/>\n'
            f"  {logo_svg_elem}"
            f"</svg>"
        )
        return svg_content

    def export_high_res_png(
        self,
        filepath: str,
        data: str,
        error_correction: str = "M",
        border: int = 4,
        fill_color: str = "#000000",
        back_color: str = "#FFFFFF",
        logo_path: Optional[str] = None,
        size_px: int = 1024,
    ) -> None:
        """Yüksek çözünürlüklü (varsayılan 1024x1024) PNG dosyasını kaydeder."""
        img = self.generate(
            data=data,
            error_correction=error_correction,
            box_size=12,
            border=border,
            fill_color=fill_color,
            back_color=back_color,
            logo_path=logo_path,
            target_size=(size_px, size_px),
        )
        img.save(filepath, format="PNG", dpi=(300, 300))

    def copy_image_to_clipboard(self, image: Image.Image) -> Tuple[bool, str]:
        """
        PIL görselini Windows panosuna kopyalar.
        win32clipboard dener; gerekirse PowerShell Set-Clipboard yedeğini kullanır.
        """
        # 1. win32clipboard denemesi (DIB biçimi)
        try:
            import win32clipboard

            output = io.BytesIO()
            image.convert("RGB").save(output, "BMP")
            data = output.getvalue()[14:]  # 14 baytlık BMP başlığını atlayıp DIB elde edilir
            output.close()

            win32clipboard.OpenClipboard()
            try:
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
                return True, "QR kod başarıyla panoya kopyalandı!"
            finally:
                win32clipboard.CloseClipboard()
        except Exception as win32_err:
            pass

        # 2. PowerShell Set-Clipboard yedeği
        try:
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                tmp_path = tmp.name
                image.save(tmp_path, "PNG")

            ps_command = (
                f"Add-Type -AssemblyName System.Windows.Forms; "
                f"[System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('{tmp_path}'))"
            )
            proc = subprocess.run(
                ["powershell", "-NoProfile", "-Command", ps_command],
                capture_output=True,
                text=True,
                timeout=5,
            )

            try:
                os.unlink(tmp_path)
            except Exception:
                pass

            if proc.returncode == 0:
                return True, "QR kod panoya kopyalandı (PowerShell)."
        except Exception:
            pass

        return False, "Panoya kopyalama izni alınamadı. Lütfen QR kodu dosya olarak kaydedin."

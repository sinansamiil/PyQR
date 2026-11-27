"""
main.py - PyQR Masaüstü QR Kod Oluşturucu Uygulaması
Giriş noktası ve ana pencere denetleyicisi.
"""

from __future__ import annotations

import os
import sys
from tkinter import filedialog, messagebox
from typing import Optional

import customtkinter as ctk
from PIL import Image

import qr_engine
from ui_components import CustomizationCard, DataTabs, HeaderBar, PreviewPanel

# CustomTkinter Başlangıç Ayarları
ctk.set_appearance_mode("Dark")  # Varsayılan Koyu Tema
ctk.set_default_color_theme("blue")


class PyQRApp(ctk.CTk):
    """PyQR Masaüstü Uygulamasının Ana Penceresi."""

    def __init__(self):
        super().__init__()

        # Pencere Yapılandırması
        self.title("PyQR - QR Kod Oluşturucu")
        self.geometry("1100x780")
        self.minsize(980, 680)

        # Arka plan ve uygulama ikonunu ayarla
        self._setup_app_icon()

        # Backend QR Motoru
        self.engine = qr_engine.QREngine()

        # Canlı önizleme için gecikme (debounce) takipçisi
        self._debounce_job: Optional[str] = None
        self._current_qr_image: Optional[Image.Image] = None

        # Arayüz Düzeni (Grid)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # 1. Üst Başlık Çubuğu
        self.header_bar = HeaderBar(
            self,
            on_theme_change=self._handle_theme_change,
        )
        self.header_bar.grid(row=0, column=0, columnspan=2, padx=16, pady=(14, 10), sticky="ew")

        # 2. Sol Bölüm: Veri Girişi ve Özelleştirme (Kaydırılabilir Panel)
        self.left_scroll = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.left_scroll.grid(row=1, column=0, padx=(16, 8), pady=(0, 16), sticky="nsew")

        # Veri Giriş Sekmeleri
        self.data_tabs = DataTabs(
            self.left_scroll,
            on_change=self._schedule_live_preview,
        )
        self.data_tabs.pack(fill="x", pady=(0, 12))

        # Görsel Özelleştirme Kartı
        self.custom_card = CustomizationCard(
            self.left_scroll,
            on_change=self._schedule_live_preview,
        )
        self.custom_card.pack(fill="x")

        # 3. Sağ Bölüm: Sabit Canlı Önizleme Kartı & Aksiyon Butonları
        self.preview_panel = PreviewPanel(
            self,
            on_refresh=self._update_preview_immediate,
            on_save_png=self._handle_save_png,
            on_save_svg=self._handle_save_svg,
            on_copy_clipboard=self._handle_copy_clipboard,
            on_clear=self._handle_clear_all,
            width=360,
        )
        self.preview_panel.grid(row=1, column=1, padx=(8, 16), pady=(0, 16), sticky="nsew")

        # İlk Açılışta QR Kodu Oluştur
        self.after(200, self._update_preview_immediate)

    def _setup_app_icon(self):
        """Uygulama için pencere ve görev çubuğu ikonunu ayarlar."""
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            ico_path = os.path.join(base_dir, "PyQR.ico")
            if os.path.isfile(ico_path):
                self.iconbitmap(ico_path)
            else:
                icon_img = Image.new("RGBA", (32, 32), color="#2563EB")
                from PIL import ImageTk
                photo = ImageTk.PhotoImage(icon_img)
                self.iconphoto(False, photo)
        except Exception:
            pass

    def _handle_theme_change(self, mode: str):
        """Koyu / Aydınlık tema geçişini yönetir."""
        ctk.set_appearance_mode(mode)

    def _schedule_live_preview(self):
        """
        Kullanıcı veri girerken arayüzün takılmaması için 250ms gecikmeli (debounce)
        canlı önizleme güncellemesi tetikler.
        """
        if self._debounce_job is not None:
            self.after_cancel(self._debounce_job)
        self._debounce_job = self.after(250, self._update_preview_immediate)

    def _update_preview_immediate(self):
        """Önizlemeyi gecikmesiz derhal günceller."""
        self._debounce_job = None

        formatted_data, data_type = self.data_tabs.get_formatted_data()
        settings = self.custom_card.get_settings()

        # Kontrast hesapla
        contrast_ratio = qr_engine.calculate_contrast_ratio(
            settings["fill_color"],
            settings["back_color"],
        )

        if not formatted_data:
            self.preview_panel.update_qr_display(
                image=None,
                contrast_ratio=contrast_ratio,
                ec_level=settings["error_correction"],
                is_empty_data=True,
            )
            self._current_qr_image = None
            return

        try:
            # Önizleme için dengeli box_size ile QR kod üret
            img = self.engine.generate(
                data=formatted_data,
                error_correction=settings["error_correction"],
                box_size=settings["box_size"],
                border=settings["border"],
                fill_color=settings["fill_color"],
                back_color=settings["back_color"],
                logo_path=settings["logo_path"],
            )
            self._current_qr_image = img

            self.preview_panel.update_qr_display(
                image=img,
                contrast_ratio=contrast_ratio,
                ec_level=self.engine.last_error_correction,
                is_empty_data=False,
            )
        except Exception as err:
            self.preview_panel.show_toast(f"Hata: {str(err)[:50]}", is_error=True)

    def _handle_save_png(self):
        """QR kodu yüksek çözünürlüklü (1024x1024 px) PNG olarak kaydeder."""
        formatted_data, _ = self.data_tabs.get_formatted_data()
        if not formatted_data:
            self.preview_panel.show_toast("Kaydedilecek geçerli bir veri yok!", is_error=True)
            return

        filepath = filedialog.asksaveasfilename(
            title="QR Kodu PNG Olarak Kaydet",
            defaultextension=".png",
            initialfile="PyQR_kod.png",
            filetypes=[("PNG Görseli", "*.png"), ("Tüm Dosyalar", "*.*")],
        )
        if not filepath:
            return

        settings = self.custom_card.get_settings()
        try:
            self.engine.export_high_res_png(
                filepath=filepath,
                data=formatted_data,
                error_correction=settings["error_correction"],
                border=settings["border"],
                fill_color=settings["fill_color"],
                back_color=settings["back_color"],
                logo_path=settings["logo_path"],
                size_px=1024,
            )
            filename = os.path.basename(filepath)
            self.preview_panel.show_toast(f"✓ Başarıyla kaydedildi: {filename}")
        except Exception as e:
            self.preview_panel.show_toast(f"Kaydetme başarısız: {str(e)}", is_error=True)

    def _handle_save_svg(self):
        """QR kodu vektörel SVG formatında kaydeder."""
        formatted_data, _ = self.data_tabs.get_formatted_data()
        if not formatted_data:
            self.preview_panel.show_toast("Kaydedilecek geçerli bir veri yok!", is_error=True)
            return

        filepath = filedialog.asksaveasfilename(
            title="QR Kodu SVG Olarak Kaydet",
            defaultextension=".svg",
            initialfile="PyQR_kod.svg",
            filetypes=[("SVG Vektör Dosyası", "*.svg"), ("Tüm Dosyalar", "*.*")],
        )
        if not filepath:
            return

        settings = self.custom_card.get_settings()
        try:
            svg_content = self.engine.generate_svg(
                data=formatted_data,
                error_correction=settings["error_correction"],
                border=settings["border"],
                fill_color=settings["fill_color"],
                back_color=settings["back_color"],
                logo_path=settings["logo_path"],
                dimension_px=1024,
            )
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(svg_content)

            filename = os.path.basename(filepath)
            self.preview_panel.show_toast(f"✓ SVG kaydedildi: {filename}")
        except Exception as e:
            self.preview_panel.show_toast(f"SVG kaydetme başarısız: {str(e)}", is_error=True)

    def _handle_copy_clipboard(self):
        """Üretilen QR kodu doğrudan panoya kopyalar."""
        if self._current_qr_image is None:
            formatted_data, _ = self.data_tabs.get_formatted_data()
            if not formatted_data:
                self.preview_panel.show_toast("Kopyalanacak QR kod henüz üretilmedi!", is_error=True)
                return
            self._update_preview_immediate()

        if self._current_qr_image:
            # Yüksek kaliteli kopyalama için 800x800 ölçekle kopyala
            copy_img = self._current_qr_image.copy()
            success, msg = self.engine.copy_image_to_clipboard(copy_img)
            self.preview_panel.show_toast(msg, is_error=not success)

    def _handle_clear_all(self):
        """Tüm giriş alanlarını temizler ve kullanıcıyı bilgilendirir."""
        self.data_tabs.clear_all()
        self.preview_panel.show_toast("Form alanları temizlendi.")


def main():
    """Uygulama giriş noktası."""
    app = PyQRApp()
    app.mainloop()


if __name__ == "__main__":
    main()

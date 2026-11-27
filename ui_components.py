"""
ui_components.py - PyQR Arayüz Bileşenleri Modülü
Modern CustomTkinter tabanlı başlık, veri giriş sekmeleri, renk seçiciler,
özelleştirme kartı ve canlı önizleme paneli bileşenleri.
"""

from __future__ import annotations

import os
from tkinter import colorchooser, filedialog
from typing import Callable, Optional, Tuple

import customtkinter as ctk
from PIL import Image

import qr_engine


class HeaderBar(ctk.CTkFrame):
    """Modern üst başlık çubuğu, PyQR logosu ve tema değiştirme anahtarı."""

    def __init__(self, master, on_theme_change: Callable[[str], None], **kwargs):
        super().__init__(master, corner_radius=12, **kwargs)
        self.on_theme_change = on_theme_change

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # Sol taraf: Logo rozeti ve başlıklar
        left_container = ctk.CTkFrame(self, fg_color="transparent")
        left_container.grid(row=0, column=0, padx=16, pady=12, sticky="w")

        # Rozet (Badge)
        badge = ctk.CTkLabel(
            left_container,
            text=" QR ",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#2563EB", "#3B82F6"),
            text_color="#FFFFFF",
            corner_radius=6,
            height=28,
            width=36,
        )
        badge.pack(side="left", padx=(0, 10))

        # Başlık & Alt Başlık
        title_box = ctk.CTkFrame(left_container, fg_color="transparent")
        title_box.pack(side="left")

        title_label = ctk.CTkLabel(
            title_box,
            text="PyQR",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
        )
        title_label.pack(anchor="w")

        subtitle_label = ctk.CTkLabel(
            title_box,
            text="Modern QR Kod Oluşturucu & Özelleştirici",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray70"),
            anchor="w",
        )
        subtitle_label.pack(anchor="w")

        # Sağ taraf: Tema Seçici Anahtar
        right_container = ctk.CTkFrame(self, fg_color="transparent")
        right_container.grid(row=0, column=1, padx=16, pady=12, sticky="e")

        self.theme_switch = ctk.CTkSwitch(
            right_container,
            text="Karanlık Mod",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._handle_theme_toggle,
            onvalue=1,
            offvalue=0,
        )
        # Varsayılan Koyu Tema
        self.theme_switch.select()
        self.theme_switch.pack(side="right")

    def _handle_theme_toggle(self):
        is_dark = self.theme_switch.get() == 1
        mode_str = "Dark" if is_dark else "Light"
        self.theme_switch.configure(text="Karanlık Mod" if is_dark else "Aydınlık Mod")
        if self.on_theme_change:
            self.on_theme_change(mode_str)


class ColorPickerRow(ctk.CTkFrame):
    """HEX giriş alanı, görsel renk önizleme kutusu ve renk paleti butonu içeren satır."""

    def __init__(
        self,
        master,
        label_text: str,
        initial_color: str,
        on_color_change: Callable[[str], None],
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.current_color = initial_color
        self.on_color_change = on_color_change

        self.grid_columnconfigure(1, weight=1)

        # Başlık Etiketi
        lbl = ctk.CTkLabel(
            self,
            text=label_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            width=110,
            anchor="w",
        )
        lbl.grid(row=0, column=0, padx=(0, 8), pady=4, sticky="w")

        # Renk Önizleme Butonu (Tıklanınca da renk seçiciyi açar)
        self.color_swatch = ctk.CTkButton(
            self,
            text="",
            width=32,
            height=30,
            corner_radius=6,
            fg_color=initial_color,
            hover_color=initial_color,
            border_width=1,
            border_color=("gray60", "gray40"),
            command=self._open_color_dialog,
        )
        self.color_swatch.grid(row=0, column=1, padx=(0, 6), sticky="w")

        # HEX Metin Girişi
        self.hex_entry = ctk.CTkEntry(
            self,
            width=90,
            height=30,
            font=ctk.CTkFont(size=12, family="Consolas"),
        )
        self.hex_entry.insert(0, initial_color.upper())
        self.hex_entry.grid(row=0, column=2, padx=(0, 6), sticky="w")
        self.hex_entry.bind("<KeyRelease>", self._on_hex_typed)

        # "Seç" Butonu
        btn_pick = ctk.CTkButton(
            self,
            text="Seç...",
            width=60,
            height=30,
            font=ctk.CTkFont(size=11),
            fg_color=("gray85", "gray25"),
            text_color=("black", "white"),
            hover_color=("gray75", "gray35"),
            command=self._open_color_dialog,
        )
        btn_pick.grid(row=0, column=3, sticky="w")

    def _open_color_dialog(self):
        chosen = colorchooser.askcolor(color=self.current_color, title="Renk Seçin")
        if chosen and chosen[1]:
            hex_val = chosen[1].upper()
            self.set_color(hex_val, notify=True)

    def _on_hex_typed(self, event=None):
        val = self.hex_entry.get().strip()
        if not val.startswith("#"):
            val = "#" + val
        if len(val) == 7:
            try:
                int(val[1:], 16)
                self.set_color(val.upper(), notify=True, update_entry=False)
            except ValueError:
                pass

    def set_color(self, hex_val: str, notify: bool = True, update_entry: bool = True):
        self.current_color = hex_val.upper()
        self.color_swatch.configure(fg_color=self.current_color, hover_color=self.current_color)
        if update_entry:
            self.hex_entry.delete(0, "end")
            self.hex_entry.insert(0, self.current_color)
        if notify and self.on_color_change:
            self.on_color_change(self.current_color)

    def get_color(self) -> str:
        val = self.hex_entry.get().strip()
        if not val.startswith("#"):
            val = "#" + val
        return val.upper()


class DataTabs(ctk.CTkTabview):
    """Farklı veri türleri için sekmeli giriş paneli."""

    def __init__(self, master, on_change: Callable[[], None], **kwargs):
        super().__init__(master, **kwargs)
        self.on_change = on_change

        # 4 Ana Sekme Oluştur
        self.tab_url = self.add("URL / Metin")
        self.tab_wifi = self.add("Wi-Fi Ağı")
        self.tab_vcard = self.add("vCard (Kartvizit)")
        self.tab_email_sms = self.add("E-Posta / SMS")

        self._build_url_tab()
        self._build_wifi_tab()
        self._build_vcard_tab()
        self._build_email_sms_tab()

    def _build_url_tab(self):
        lbl = ctk.CTkLabel(
            self.tab_url,
            text="Web bağlantısı (URL) veya herhangi bir metin girin:",
            font=ctk.CTkFont(size=12),
            anchor="w",
        )
        lbl.pack(fill="x", padx=6, pady=(4, 4))

        self.txt_content = ctk.CTkTextbox(
            self.tab_url,
            height=120,
            font=ctk.CTkFont(size=13),
            corner_radius=8,
        )
        self.txt_content.pack(fill="x", padx=6, pady=(0, 6))
        self.txt_content.insert("1.0", "https://antigravity.google")
        self.txt_content.bind("<KeyRelease>", lambda e: self.on_change())

        # Hızlı Şablon Butonları
        quick_frame = ctk.CTkFrame(self.tab_url, fg_color="transparent")
        quick_frame.pack(fill="x", padx=6, pady=2)

        ctk.CTkButton(
            quick_frame,
            text="Örnek URL",
            font=ctk.CTkFont(size=11),
            height=26,
            width=80,
            fg_color=("gray85", "gray25"),
            text_color=("black", "white"),
            command=lambda: self._set_text_content("https://antigravity.google"),
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            quick_frame,
            text="Örnek Metin",
            font=ctk.CTkFont(size=11),
            height=26,
            width=80,
            fg_color=("gray85", "gray25"),
            text_color=("black", "white"),
            command=lambda: self._set_text_content("PyQR ile oluşturulmuş modern QR kod mesajı!"),
        ).pack(side="left")

    def _set_text_content(self, text: str):
        self.txt_content.delete("1.0", "end")
        self.txt_content.insert("1.0", text)
        self.on_change()

    def _build_wifi_tab(self):
        container = ctk.CTkFrame(self.tab_wifi, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=4, pady=4)

        # Ağ Adı (SSID)
        ctk.CTkLabel(container, text="Ağ Adı (SSID):", font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(fill="x", pady=(2, 2))
        self.entry_wifi_ssid = ctk.CTkEntry(container, placeholder_text="Örn: Ev_Wifi_5G", height=32)
        self.entry_wifi_ssid.pack(fill="x", pady=(0, 6))
        self.entry_wifi_ssid.insert(0, "Ofis_Guest_Wifi")
        self.entry_wifi_ssid.bind("<KeyRelease>", lambda e: self.on_change())

        # Şifre
        pass_header = ctk.CTkFrame(container, fg_color="transparent")
        pass_header.pack(fill="x", pady=(2, 2))
        ctk.CTkLabel(pass_header, text="Şifre:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(side="left")

        self.entry_wifi_pass = ctk.CTkEntry(container, placeholder_text="Wi-Fi Şifresi", show="*", height=32)
        self.entry_wifi_pass.pack(fill="x", pady=(0, 6))
        self.entry_wifi_pass.insert(0, "GucluSifre2026!")
        self.entry_wifi_pass.bind("<KeyRelease>", lambda e: self.on_change())

        # Şifreyi Göster/Gizle & Şifreleme Seçimi satırı
        row_opts = ctk.CTkFrame(container, fg_color="transparent")
        row_opts.pack(fill="x", pady=(0, 6))

        self.chk_show_pass = ctk.CTkCheckBox(
            row_opts,
            text="Şifreyi Göster",
            font=ctk.CTkFont(size=11),
            command=self._toggle_wifi_password_visibility,
        )
        self.chk_show_pass.pack(side="left", padx=(0, 12))

        self.chk_wifi_hidden = ctk.CTkCheckBox(
            row_opts,
            text="Gizli Ağ (Hidden)",
            font=ctk.CTkFont(size=11),
            command=lambda: self.on_change(),
        )
        self.chk_wifi_hidden.pack(side="left")

        # Şifreleme Türü
        ctk.CTkLabel(container, text="Şifreleme Türü:", font=ctk.CTkFont(size=12, weight="bold"), anchor="w").pack(fill="x", pady=(4, 2))
        self.opt_wifi_auth = ctk.CTkOptionMenu(
            container,
            values=["WPA/WPA2", "WEP", "Şifresiz (Açık Ağ)"],
            height=30,
            command=lambda val: self.on_change(),
        )
        self.opt_wifi_auth.set("WPA/WPA2")
        self.opt_wifi_auth.pack(fill="x")

    def _toggle_wifi_password_visibility(self):
        show = "" if self.chk_show_pass.get() == 1 else "*"
        self.entry_wifi_pass.configure(show=show)

    def _build_vcard_tab(self):
        container = ctk.CTkFrame(self.tab_vcard, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=4, pady=4)

        # Ad & Soyad
        name_row = ctk.CTkFrame(container, fg_color="transparent")
        name_row.pack(fill="x", pady=(0, 4))
        name_row.grid_columnconfigure((0, 1), weight=1)

        f_box = ctk.CTkFrame(name_row, fg_color="transparent")
        f_box.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        ctk.CTkLabel(f_box, text="Ad:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_vcard_first = ctk.CTkEntry(f_box, placeholder_text="Ahmet", height=30)
        self.entry_vcard_first.pack(fill="x")
        self.entry_vcard_first.insert(0, "Ahmet")
        self.entry_vcard_first.bind("<KeyRelease>", lambda e: self.on_change())

        l_box = ctk.CTkFrame(name_row, fg_color="transparent")
        l_box.grid(row=0, column=1, padx=(4, 0), sticky="ew")
        ctk.CTkLabel(l_box, text="Soyad:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_vcard_last = ctk.CTkEntry(l_box, placeholder_text="Yılmaz", height=30)
        self.entry_vcard_last.pack(fill="x")
        self.entry_vcard_last.insert(0, "Yılmaz")
        self.entry_vcard_last.bind("<KeyRelease>", lambda e: self.on_change())

        # Telefon & E-posta
        contact_row = ctk.CTkFrame(container, fg_color="transparent")
        contact_row.pack(fill="x", pady=(0, 4))
        contact_row.grid_columnconfigure((0, 1), weight=1)

        p_box = ctk.CTkFrame(contact_row, fg_color="transparent")
        p_box.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        ctk.CTkLabel(p_box, text="Telefon Numarası:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_vcard_phone = ctk.CTkEntry(p_box, placeholder_text="+90 555 123 4567", height=30)
        self.entry_vcard_phone.pack(fill="x")
        self.entry_vcard_phone.insert(0, "+90 555 123 4567")
        self.entry_vcard_phone.bind("<KeyRelease>", lambda e: self.on_change())

        e_box = ctk.CTkFrame(contact_row, fg_color="transparent")
        e_box.grid(row=0, column=1, padx=(4, 0), sticky="ew")
        ctk.CTkLabel(e_box, text="E-Posta Adresi:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_vcard_email = ctk.CTkEntry(e_box, placeholder_text="ahmet@example.com", height=30)
        self.entry_vcard_email.pack(fill="x")
        self.entry_vcard_email.insert(0, "ahmet@example.com")
        self.entry_vcard_email.bind("<KeyRelease>", lambda e: self.on_change())

        # Şirket & Ünvan
        org_row = ctk.CTkFrame(container, fg_color="transparent")
        org_row.pack(fill="x", pady=(0, 4))
        org_row.grid_columnconfigure((0, 1), weight=1)

        c_box = ctk.CTkFrame(org_row, fg_color="transparent")
        c_box.grid(row=0, column=0, padx=(0, 4), sticky="ew")
        ctk.CTkLabel(c_box, text="Şirket / Organizasyon:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_vcard_company = ctk.CTkEntry(c_box, placeholder_text="Google Antigravity", height=30)
        self.entry_vcard_company.pack(fill="x")
        self.entry_vcard_company.insert(0, "PyQR Teknoloji")
        self.entry_vcard_company.bind("<KeyRelease>", lambda e: self.on_change())

        t_box = ctk.CTkFrame(org_row, fg_color="transparent")
        t_box.grid(row=0, column=1, padx=(4, 0), sticky="ew")
        ctk.CTkLabel(t_box, text="Ünvan / Pozisyon:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_vcard_title = ctk.CTkEntry(t_box, placeholder_text="Yazılım Mühendisi", height=30)
        self.entry_vcard_title.pack(fill="x")
        self.entry_vcard_title.insert(0, "Kıdemli Yazılım Geliştirici")
        self.entry_vcard_title.bind("<KeyRelease>", lambda e: self.on_change())

    def _build_email_sms_tab(self):
        container = ctk.CTkFrame(self.tab_email_sms, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=4, pady=4)

        # Segmented Button (E-posta veya SMS seçimi)
        self.sub_mode_btn = ctk.CTkSegmentedButton(
            container,
            values=["E-Posta Gönderimi", "SMS Gönderimi"],
            command=self._on_submode_changed,
            height=30,
        )
        self.sub_mode_btn.set("E-Posta Gönderimi")
        self.sub_mode_btn.pack(fill="x", pady=(0, 8))

        # E-posta Grubu
        self.frame_email = ctk.CTkFrame(container, fg_color="transparent")
        self.frame_email.pack(fill="both", expand=True)

        ctk.CTkLabel(self.frame_email, text="Alıcı E-Posta:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_mail_to = ctk.CTkEntry(self.frame_email, placeholder_text="destek@sirket.com", height=30)
        self.entry_mail_to.pack(fill="x", pady=(0, 4))
        self.entry_mail_to.insert(0, "destek@example.com")
        self.entry_mail_to.bind("<KeyRelease>", lambda e: self.on_change())

        ctk.CTkLabel(self.frame_email, text="Konu:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_mail_sub = ctk.CTkEntry(self.frame_email, placeholder_text="Bilgi Talebi", height=30)
        self.entry_mail_sub.pack(fill="x", pady=(0, 4))
        self.entry_mail_sub.insert(0, "PyQR İletişim")
        self.entry_mail_sub.bind("<KeyRelease>", lambda e: self.on_change())

        ctk.CTkLabel(self.frame_email, text="Mesaj İçeriği:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.txt_mail_body = ctk.CTkTextbox(self.frame_email, height=60, font=ctk.CTkFont(size=12))
        self.txt_mail_body.pack(fill="x")
        self.txt_mail_body.insert("1.0", "Merhaba, QR kod üzerinden iletişime geçiyorum.")
        self.txt_mail_body.bind("<KeyRelease>", lambda e: self.on_change())

        # SMS Grubu (Başlangıçta gizli)
        self.frame_sms = ctk.CTkFrame(container, fg_color="transparent")

        ctk.CTkLabel(self.frame_sms, text="Telefon Numarası:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.entry_sms_to = ctk.CTkEntry(self.frame_sms, placeholder_text="+90 555 000 0000", height=30)
        self.entry_sms_to.pack(fill="x", pady=(0, 4))
        self.entry_sms_to.insert(0, "+90 555 999 8877")
        self.entry_sms_to.bind("<KeyRelease>", lambda e: self.on_change())

        ctk.CTkLabel(self.frame_sms, text="SMS Mesajı:", font=ctk.CTkFont(size=11, weight="bold"), anchor="w").pack(fill="x")
        self.txt_sms_msg = ctk.CTkTextbox(self.frame_sms, height=75, font=ctk.CTkFont(size=12))
        self.txt_sms_msg.pack(fill="x")
        self.txt_sms_msg.insert("1.0", "PyQR ile hazırlandı: Lütfen onay kodunu gönderin.")
        self.txt_sms_msg.bind("<KeyRelease>", lambda e: self.on_change())

    def _on_submode_changed(self, mode: str):
        if "E-Posta" in mode:
            self.frame_sms.pack_forget()
            self.frame_email.pack(fill="both", expand=True)
        else:
            self.frame_email.pack_forget()
            self.frame_sms.pack(fill="both", expand=True)
        self.on_change()

    def get_formatted_data(self) -> Tuple[str, str]:
        """
        Aktif sekmedeki verilere göre biçimlendirilmiş QR verisini ve tür adını döndürür.
        """
        active_tab = self.get()

        if active_tab == "URL / Metin":
            raw_text = self.txt_content.get("1.0", "end-1c").strip()
            return raw_text, "Metin / URL"

        elif active_tab == "Wi-Fi Ağı":
            ssid = self.entry_wifi_ssid.get().strip()
            password = self.entry_wifi_pass.get().strip()
            auth = self.opt_wifi_auth.get()
            hidden = self.chk_wifi_hidden.get() == 1
            if not ssid:
                return "", "Wi-Fi Ağı"
            return qr_engine.format_wifi_data(ssid, password, auth, hidden), "Wi-Fi Ağı"

        elif active_tab == "vCard (Kartvizit)":
            first = self.entry_vcard_first.get().strip()
            last = self.entry_vcard_last.get().strip()
            phone = self.entry_vcard_phone.get().strip()
            email = self.entry_vcard_email.get().strip()
            company = self.entry_vcard_company.get().strip()
            title = self.entry_vcard_title.get().strip()
            if not (first or last or phone or email):
                return "", "vCard (Kartvizit)"
            return qr_engine.format_vcard_data(first, last, phone, email, company, title), "vCard (Kartvizit)"

        elif active_tab == "E-Posta / SMS":
            submode = self.sub_mode_btn.get()
            if "E-Posta" in submode:
                to_addr = self.entry_mail_to.get().strip()
                subject = self.entry_mail_sub.get().strip()
                body = self.txt_mail_body.get("1.0", "end-1c").strip()
                if not to_addr:
                    return "", "E-Posta"
                return qr_engine.format_email_data(to_addr, subject, body), "E-Posta"
            else:
                phone = self.entry_sms_to.get().strip()
                msg = self.txt_sms_msg.get("1.0", "end-1c").strip()
                if not phone:
                    return "", "SMS"
                return qr_engine.format_sms_data(phone, msg), "SMS"

        return "", "Bilinmeyen"

    def clear_all(self):
        """Tüm giriş alanlarını temizler."""
        self.txt_content.delete("1.0", "end")
        self.entry_wifi_ssid.delete(0, "end")
        self.entry_wifi_pass.delete(0, "end")
        self.entry_vcard_first.delete(0, "end")
        self.entry_vcard_last.delete(0, "end")
        self.entry_vcard_phone.delete(0, "end")
        self.entry_vcard_email.delete(0, "end")
        self.entry_vcard_company.delete(0, "end")
        self.entry_vcard_title.delete(0, "end")
        self.entry_mail_to.delete(0, "end")
        self.entry_mail_sub.delete(0, "end")
        self.txt_mail_body.delete("1.0", "end")
        self.entry_sms_to.delete(0, "end")
        self.txt_sms_msg.delete("1.0", "end")
        self.on_change()


class CustomizationCard(ctk.CTkFrame):
    """Renk, logo, kenarlık, çözünürlük ve hata düzeltme seviyesi ayarları."""

    # Hazır modern renk paletleri
    PRESET_PALETTES = [
        ("Klasik", "#000000", "#FFFFFF"),
        ("Gece Mavisi", "#1E40AF", "#F8FAFC"),
        ("Zümrüt Yeşili", "#065F46", "#F0FDF4"),
        ("Siber Kırmızı", "#991B1B", "#FEF2F2"),
        ("Neon Mor", "#6B21A8", "#FAF5FF"),
        ("Koyu Antrasit", "#0F172A", "#E2E8F0"),
    ]

    def __init__(self, master, on_change: Callable[[], None], **kwargs):
        super().__init__(master, corner_radius=12, **kwargs)
        self.on_change = on_change
        self.selected_logo_path: Optional[str] = None

        # Kart Başlığı
        header = ctk.CTkLabel(
            self,
            text="Görsel Özelleştirme & Ayarlar",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        )
        header.pack(fill="x", padx=16, pady=(14, 10))

        # 1. Renk Seçimi
        color_frame = ctk.CTkFrame(self, fg_color="transparent")
        color_frame.pack(fill="x", padx=16, pady=(0, 8))

        self.fg_picker = ColorPickerRow(
            color_frame,
            label_text="Ön Plan (Modül):",
            initial_color="#000000",
            on_color_change=lambda c: self.on_change(),
        )
        self.fg_picker.pack(fill="x", pady=2)

        self.bg_picker = ColorPickerRow(
            color_frame,
            label_text="Arka Plan:",
            initial_color="#FFFFFF",
            on_color_change=lambda c: self.on_change(),
        )
        self.bg_picker.pack(fill="x", pady=2)

        # Hazır Renk Paletleri
        preset_label = ctk.CTkLabel(
            self,
            text="Hızlı Renk Paletleri:",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("gray40", "gray70"),
            anchor="w",
        )
        preset_label.pack(fill="x", padx=16, pady=(4, 4))

        palette_bar = ctk.CTkFrame(self, fg_color="transparent")
        palette_bar.pack(fill="x", padx=16, pady=(0, 10))

        for name, fg, bg in self.PRESET_PALETTES:
            btn = ctk.CTkButton(
                palette_bar,
                text=name,
                font=ctk.CTkFont(size=10),
                height=24,
                width=65,
                fg_color=("gray85", "gray25"),
                text_color=("black", "white"),
                hover_color=("gray75", "gray35"),
                command=lambda f=fg, b=bg: self._apply_preset_palette(f, b),
            )
            btn.pack(side="left", padx=(0, 4), pady=2)

        # Ayırıcı çizgi
        ctk.CTkFrame(self, height=1, fg_color=("gray80", "gray30")).pack(fill="x", padx=16, pady=6)

        # 2. Logo Ekleme Bölümü
        logo_section = ctk.CTkFrame(self, fg_color="transparent")
        logo_section.pack(fill="x", padx=16, pady=4)

        logo_header_box = ctk.CTkFrame(logo_section, fg_color="transparent")
        logo_header_box.pack(fill="x", pady=(0, 4))

        ctk.CTkLabel(
            logo_header_box,
            text="Merkez Logosu:",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).pack(side="left")

        self.lbl_logo_info = ctk.CTkLabel(
            logo_header_box,
            text="(İsteğe bağlı)",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60"),
        )
        self.lbl_logo_info.pack(side="left", padx=(6, 0))

        logo_controls = ctk.CTkFrame(logo_section, fg_color="transparent")
        logo_controls.pack(fill="x")

        self.btn_select_logo = ctk.CTkButton(
            logo_controls,
            text="📁 Logo Seç (.png, .jpg)",
            font=ctk.CTkFont(size=12),
            height=30,
            command=self._choose_logo_file,
        )
        self.btn_select_logo.pack(side="left", padx=(0, 8))

        self.btn_remove_logo = ctk.CTkButton(
            logo_controls,
            text="❌ Kaldır",
            font=ctk.CTkFont(size=12),
            height=30,
            width=70,
            fg_color=("#DC2626", "#EF4444"),
            hover_color=("#B91C1C", "#DC2626"),
            command=self._remove_logo,
        )

        self.lbl_logo_name = ctk.CTkLabel(
            logo_section,
            text="Henüz logo seçilmedi.",
            font=ctk.CTkFont(size=11),
            text_color=("gray50", "gray60"),
            anchor="w",
        )
        self.lbl_logo_name.pack(fill="x", pady=(4, 2))

        # Logo otomatik hata düzeltme uyarısı
        self.lbl_logo_ec_badge = ctk.CTkLabel(
            logo_section,
            text="💡 Logo eklendiğinde hata düzeltme otomatik olarak %30 (H) seviyesine ayarlanır.",
            font=ctk.CTkFont(size=10),
            text_color=("#1D4ED8", "#60A5FA"),
            anchor="w",
            wraplength=380,
            justify="left",
        )
        self.lbl_logo_ec_badge.pack(fill="x", pady=(2, 4))

        # Ayırıcı çizgi
        ctk.CTkFrame(self, height=1, fg_color=("gray80", "gray30")).pack(fill="x", padx=16, pady=6)

        # 3. Hata Düzeltme Seviyesi
        ec_box = ctk.CTkFrame(self, fg_color="transparent")
        ec_box.pack(fill="x", padx=16, pady=4)

        ctk.CTkLabel(
            ec_box,
            text="Hata Düzeltme Seviyesi:",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 2))

        self.opt_ec = ctk.CTkOptionMenu(
            ec_box,
            values=["M (%15 - Standart)", "L (%7 - Düşük)", "Q (%25 - Yüksek)", "H (%30 - Maksimum)"],
            height=30,
            command=lambda val: self.on_change(),
        )
        self.opt_ec.set("M (%15 - Standart)")
        self.opt_ec.pack(fill="x")

        # 4. Kenar Boşluğu Slider
        border_box = ctk.CTkFrame(self, fg_color="transparent")
        border_box.pack(fill="x", padx=16, pady=6)

        border_label_row = ctk.CTkFrame(border_box, fg_color="transparent")
        border_label_row.pack(fill="x")
        ctk.CTkLabel(
            border_label_row,
            text="Kenar Boşluğu (Quiet Zone):",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).pack(side="left")
        self.lbl_border_val = ctk.CTkLabel(
            border_label_row,
            text="4 modül",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray70"),
        )
        self.lbl_border_val.pack(side="right")

        self.slider_border = ctk.CTkSlider(
            border_box,
            from_=1,
            to=10,
            number_of_steps=9,
            command=self._on_border_slider,
        )
        self.slider_border.set(4)
        self.slider_border.pack(fill="x", pady=(4, 0))

        # 5. Modül Boyutu (Çözünürlük Çarpanı)
        size_box = ctk.CTkFrame(self, fg_color="transparent")
        size_box.pack(fill="x", padx=16, pady=(6, 16))

        size_label_row = ctk.CTkFrame(size_box, fg_color="transparent")
        size_label_row.pack(fill="x")
        ctk.CTkLabel(
            size_label_row,
            text="Modül Boyutu / Çözünürlük:",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).pack(side="left")
        self.lbl_box_size_val = ctk.CTkLabel(
            size_label_row,
            text="10 px",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray70"),
        )
        self.lbl_box_size_val.pack(side="right")

        self.slider_box_size = ctk.CTkSlider(
            size_box,
            from_=6,
            to=24,
            number_of_steps=18,
            command=self._on_box_size_slider,
        )
        self.slider_box_size.set(10)
        self.slider_box_size.pack(fill="x", pady=(4, 0))

    def _apply_preset_palette(self, fg: str, bg: str):
        self.fg_picker.set_color(fg, notify=False)
        self.bg_picker.set_color(bg, notify=False)
        self.on_change()

    def _choose_logo_file(self):
        f = filedialog.askopenfilename(
            title="Logo Görseli Seçin",
            filetypes=[
                ("Görsel Dosyaları", "*.png *.jpg *.jpeg *.bmp *.webp"),
                ("PNG Dosyası", "*.png"),
                ("JPEG Dosyası", "*.jpg *.jpeg"),
                ("Tüm Dosyalar", "*.*"),
            ],
        )
        if f and os.path.isfile(f):
            self.selected_logo_path = f
            basename = os.path.basename(f)
            self.lbl_logo_name.configure(text=f"Seçilen Logo: {basename}", text_color=("#16A34A", "#4ADE80"))
            self.btn_remove_logo.pack(side="left")
            # Logo seçildiğinde Hata Düzeltme seçicisini H seviyesine çek ve kilitle
            self.opt_ec.set("H (%30 - Maksimum)")
            self.opt_ec.configure(state="disabled")
            self.on_change()

    def _remove_logo(self):
        self.selected_logo_path = None
        self.lbl_logo_name.configure(text="Henüz logo seçilmedi.", text_color=("gray50", "gray60"))
        self.btn_remove_logo.pack_forget()
        self.opt_ec.configure(state="normal")
        self.on_change()

    def _on_border_slider(self, val):
        self.lbl_border_val.configure(text=f"{int(val)} modül")
        self.on_change()

    def _on_box_size_slider(self, val):
        self.lbl_box_size_val.configure(text=f"{int(val)} px")
        self.on_change()

    def get_settings(self) -> dict:
        ec_val = self.opt_ec.get()[0]  # 'L', 'M', 'Q', 'H'
        return {
            "fill_color": self.fg_picker.get_color(),
            "back_color": self.bg_picker.get_color(),
            "logo_path": self.selected_logo_path,
            "error_correction": ec_val,
            "border": int(self.slider_border.get()),
            "box_size": int(self.slider_box_size.get()),
        }


class PreviewPanel(ctk.CTkFrame):
    """Sağ tarafta yer alan canlı önizleme, uyarı alanı ve dışa aktarma aksiyon butonları."""

    def __init__(
        self,
        master,
        on_refresh: Callable[[], None],
        on_save_png: Callable[[], None],
        on_save_svg: Callable[[], None],
        on_copy_clipboard: Callable[[], None],
        on_clear: Callable[[], None],
        **kwargs,
    ):
        super().__init__(master, corner_radius=12, **kwargs)
        self.on_refresh = on_refresh
        self.on_save_png = on_save_png
        self.on_save_svg = on_save_svg
        self.on_copy_clipboard = on_copy_clipboard
        self.on_clear = on_clear

        self.current_preview_image: Optional[Image.Image] = None

        # Başlık
        title_box = ctk.CTkFrame(self, fg_color="transparent")
        title_box.pack(fill="x", padx=16, pady=(16, 8))

        ctk.CTkLabel(
            title_box,
            text="Canlı QR Önizleme",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w",
        ).pack(side="left")

        # Kontrast / Hata Uyarı Rozeti
        self.warning_card = ctk.CTkFrame(self, corner_radius=8, fg_color=("#FEF3C7", "#78350F"))
        self.lbl_warning = ctk.CTkLabel(
            self.warning_card,
            text="",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#92400E", "#FDE68A"),
            wraplength=320,
            justify="left",
        )
        self.lbl_warning.pack(fill="x", padx=10, pady=8)

        # QR Kod Önizleme Çerçevesi
        self.qr_box = ctk.CTkFrame(
            self,
            width=320,
            height=320,
            corner_radius=12,
            fg_color=("gray92", "#18181B"),
            border_width=1,
            border_color=("gray80", "#27272A"),
        )
        self.qr_box.pack(padx=16, pady=10)
        self.qr_box.pack_propagate(False)

        self.lbl_qr_image = ctk.CTkLabel(self.qr_box, text="")
        self.lbl_qr_image.pack(expand=True, fill="both", padx=10, pady=10)

        # Bilgi Satırı (Çözünürlük, Kontrast, Hata Düzeltme)
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.pack(fill="x", padx=16, pady=(0, 10))

        self.lbl_info_dim = ctk.CTkLabel(
            self.info_frame,
            text="Çözünürlük: ---",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray70"),
        )
        self.lbl_info_dim.pack(side="left")

        self.lbl_info_contrast = ctk.CTkLabel(
            self.info_frame,
            text="Kontrast: ---",
            font=ctk.CTkFont(size=11),
            text_color=("gray40", "gray70"),
        )
        self.lbl_info_contrast.pack(side="right")

        # Bildirim / Durum Mesajı
        self.lbl_toast = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#16A34A", "#4ADE80"),
            height=20,
        )
        self.lbl_toast.pack(fill="x", padx=16, pady=(0, 6))

        # Aksiyon Butonları
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(fill="x", padx=16, pady=(0, 16))

        # 1. Önizlemeyi Güncelle
        self.btn_refresh = ctk.CTkButton(
            actions_frame,
            text="🔄 Önizlemeyi Güncelle",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=36,
            fg_color=("#2563EB", "#3B82F6"),
            hover_color=("#1D4ED8", "#2563EB"),
            command=self.on_refresh,
        )
        self.btn_refresh.pack(fill="x", pady=(0, 8))

        # 2. PNG ve SVG Kaydet Butonları (Yan Yana)
        save_row = ctk.CTkFrame(actions_frame, fg_color="transparent")
        save_row.pack(fill="x", pady=(0, 8))
        save_row.grid_columnconfigure((0, 1), weight=1)

        self.btn_save_png = ctk.CTkButton(
            save_row,
            text="💾 PNG Kaydet (HD)",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=34,
            fg_color=("#059669", "#10B981"),
            hover_color=("#047857", "#059669"),
            command=self.on_save_png,
        )
        self.btn_save_png.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        self.btn_save_svg = ctk.CTkButton(
            save_row,
            text="📐 SVG Kaydet",
            font=ctk.CTkFont(size=12, weight="bold"),
            height=34,
            fg_color=("gray75", "gray30"),
            hover_color=("gray65", "gray40"),
            text_color=("black", "white"),
            command=self.on_save_svg,
        )
        self.btn_save_svg.grid(row=0, column=1, padx=(4, 0), sticky="ew")

        # 3. Panoya Kopyala
        self.btn_clipboard = ctk.CTkButton(
            actions_frame,
            text="📋 Panoya Kopyala (Clipboard)",
            font=ctk.CTkFont(size=12),
            height=32,
            fg_color=("gray85", "gray25"),
            hover_color=("gray75", "gray35"),
            text_color=("black", "white"),
            command=self.on_copy_clipboard,
        )
        self.btn_clipboard.pack(fill="x", pady=(0, 8))

        # 4. Temizle Butonu
        self.btn_clear = ctk.CTkButton(
            actions_frame,
            text="🗑️ Formu Temizle",
            font=ctk.CTkFont(size=11),
            height=28,
            fg_color="transparent",
            hover_color=("#FEE2E2", "#450A0A"),
            text_color=("#DC2626", "#F87171"),
            command=self.on_clear,
        )
        self.btn_clear.pack(fill="x")

    def update_qr_display(
        self,
        image: Optional[Image.Image],
        contrast_ratio: float,
        ec_level: str,
        is_empty_data: bool = False,
    ):
        """Önizleme görselini ve teknik bilgi etiketlerini günceller."""
        self.current_preview_image = image

        if is_empty_data or image is None:
            self.lbl_qr_image.configure(image=None, text="QR üretmek için bir veri girin")
            self.lbl_info_dim.configure(text="Çözünürlük: ---")
            self.lbl_info_contrast.configure(text="Kontrast: ---")
            self._show_warning("ℹ️ Lütfen geçerli bir veri veya bağlantı girin.")
            return

        # Kontrast kontrolü
        if contrast_ratio < 2.5:
            self._show_warning(
                f"⚠️ Çok Düşük Kontrast ({contrast_ratio:.1f}:1)!\n"
                "Ön plan ve arka plan renkleri çok yakın. Tarayıcılar okumakta zorlanabilir."
            )
        elif contrast_ratio < 4.0:
            self._show_warning(
                f"⚠️ Dikkat: Kontrast oranı ({contrast_ratio:.1f}:1) sınırda. "
                "Daha koyu modül veya açık zemin önerilir."
            )
        else:
            self._hide_warning()

        # Görseli CTkImage olarak boyutlandır (290x290 çerçeveye orantılı)
        w, h = image.size
        display_size = 280
        ctk_img = ctk.CTkImage(
            light_image=image,
            dark_image=image,
            size=(display_size, display_size),
        )
        self.lbl_qr_image.configure(image=ctk_img, text="")

        # Bilgi etiketleri
        self.lbl_info_dim.configure(text=f"Çözünürlük: {w}x{h} px")
        contrast_status = "Mükemmel" if contrast_ratio >= 7.0 else ("İyi" if contrast_ratio >= 4.0 else "Düşük")
        self.lbl_info_contrast.configure(text=f"Kontrast: {contrast_ratio:.1f}:1 ({contrast_status})")

    def show_toast(self, message: str, is_error: bool = False, duration_ms: int = 4000):
        """Kısa süreli durum mesajı görüntüler."""
        color = ("#DC2626", "#F87171") if is_error else ("#16A34A", "#4ADE80")
        self.lbl_toast.configure(text=message, text_color=color)
        self.after(duration_ms, lambda: self.lbl_toast.configure(text=""))

    def _show_warning(self, msg: str):
        self.lbl_warning.configure(text=msg)
        self.warning_card.pack(fill="x", padx=16, pady=(0, 8), before=self.qr_box)

    def _hide_warning(self):
        self.warning_card.pack_forget()

from pathlib import Path
from tkinter import filedialog, messagebox
from typing import List, Optional

import customtkinter as ctk
from PIL import Image

from core.data_manager import DataManager
from core.price_engine import (
    MODE_FIXED,
    MODE_MULTIPLIER,
    MODE_PERCENTAGE,
    ROUNDING_POLICY_NAME,
    PriceAdjustmentPreview,
    apply_preview_to_products,
    build_bulk_preview,
    build_individual_preview,
    undo_last_adjustment,
)
from core.rtl_helper import (
    format_signed_diff,
    format_toman,
    get_ui_font,
    normalize_digits,
)

# Luxury Persian Palette matching Farsh Mamaghani brand
COLOR_BURGUNDY = "#5A1220"
COLOR_BURGUNDY_HOVER = "#7C1928"
COLOR_NAVY = "#131D33"
COLOR_NAVY_SOFT = "#1E2D4D"
COLOR_GOLD = "#C59B43"
COLOR_GOLD_DARK = "#9A7428"
COLOR_CREAM = "#F9F4EA"
COLOR_IVORY = "#FDFBF7"
COLOR_BORDER = "#DFCFAF"
COLOR_TEXT = "#182032"
COLOR_MUTED = "#5E6573"
COLOR_SUCCESS = "#1E6B45"
COLOR_DANGER = "#9B1C2E"


class FarshMamaghaniAdminApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("light")

        self.title("مدیریت فروشگاه فرش ممقانی")
        self.geometry("1320x820")
        self.minsize(1100, 700)
        self.configure(fg_color=COLOR_CREAM)

        self.manager = DataManager(Path(__file__).resolve().parent)
        self.current_section = "products"
        self.editing_product_id: Optional[str] = None
        self.pending_form_images: List[str] = []  # local paths or existing filenames
        self.current_bulk_preview: Optional[PriceAdjustmentPreview] = None
        self.current_individual_preview: Optional[PriceAdjustmentPreview] = None
        self._image_refs: List[ctk.CTkImage] = []  # keep Pillow refs alive

        self._build_layout()
        self.show_section("products")

    # =========================================================================
    # MAIN SHELL LAYOUT (RTL: Sidebar on the RIGHT)
    # =========================================================================

    def _build_layout(self):
        # Right Sidebar
        self.sidebar = ctk.CTkFrame(self, width=255, corner_radius=0, fg_color=COLOR_NAVY)
        self.sidebar.pack(side="right", fill="y")
        self.sidebar.pack_propagate(False)

        brand_box = ctk.CTkFrame(self.sidebar, fg_color=COLOR_BURGUNDY, corner_radius=12)
        brand_box.pack(fill="x", padx=16, pady=(20, 14))

        ctk.CTkLabel(
            brand_box,
            text="فرش ممقانی",
            font=get_ui_font(20, "bold"),
            text_color=COLOR_CREAM,
        ).pack(pady=(12, 2))
        ctk.CTkLabel(
            brand_box,
            text="پنل مدیریت محلی فروشگاه",
            font=get_ui_font(11),
            text_color=COLOR_GOLD,
        ).pack(pady=(0, 12))

        self.nav_buttons = {}
        nav_items = [
            ("products", "۱. مدیریت محصولات"),
            ("add_product", "۲. افزودن فرش جدید"),
            ("prices", "۳. مدیریت قیمت‌ها"),
            ("images", "۴. مدیریت تصاویر"),
            ("backups", "۵. پشتیبان‌گیری و بازیابی"),
        ]

        for key, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="e",
                height=44,
                corner_radius=10,
                font=get_ui_font(13, "bold"),
                fg_color="transparent",
                hover_color=COLOR_NAVY_SOFT,
                text_color=COLOR_CREAM,
                command=lambda k=key: self._on_nav_click(k),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_buttons[key] = btn

        # File path indicator & folder selector at bottom of sidebar
        file_panel = ctk.CTkFrame(self.sidebar, fg_color=COLOR_NAVY_SOFT, corner_radius=12)
        file_panel.pack(side="bottom", fill="x", padx=14, pady=16)

        ctk.CTkLabel(
            file_panel,
            text="فایل پایگاه داده فعال:",
            font=get_ui_font(11, "bold"),
            text_color=COLOR_GOLD,
            anchor="e",
        ).pack(fill="x", padx=10, pady=(10, 2))

        self.path_label = ctk.CTkLabel(
            file_panel,
            text=self._short_json_path(),
            font=get_ui_font(10),
            text_color=COLOR_CREAM,
            wraplength=205,
            justify="right",
            anchor="e",
        )
        self.path_label.pack(fill="x", padx=10, pady=(0, 8))

        ctk.CTkButton(
            file_panel,
            text="انتخاب فایل carpets.json",
            height=34,
            font=get_ui_font(11, "bold"),
            fg_color=COLOR_GOLD,
            hover_color=COLOR_GOLD_DARK,
            text_color=COLOR_NAVY,
            command=self._choose_json_file,
        ).pack(fill="x", padx=10, pady=(0, 6))

        ctk.CTkButton(
            file_panel,
            text="انتخاب پوشه پروژه",
            height=32,
            font=get_ui_font(11),
            fg_color=COLOR_BURGUNDY,
            hover_color=COLOR_BURGUNDY_HOVER,
            text_color=COLOR_CREAM,
            command=self._choose_project_folder,
        ).pack(fill="x", padx=10, pady=(0, 10))

        # Main Content Area (Left side)
        self.main_area = ctk.CTkFrame(self, corner_radius=0, fg_color=COLOR_CREAM)
        self.main_area.pack(side="left", fill="both", expand=True)

        # Top header bar with stats
        self.header_bar = ctk.CTkFrame(
            self.main_area,
            height=68,
            corner_radius=0,
            fg_color=COLOR_IVORY,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        self.header_bar.pack(fill="x")
        self.header_bar.pack_propagate(False)

        self.section_title_label = ctk.CTkLabel(
            self.header_bar,
            text="مدیریت محصولات",
            font=get_ui_font(18, "bold"),
            text_color=COLOR_BURGUNDY,
        )
        self.section_title_label.pack(side="right", padx=24)

        ctk.CTkButton(
            self.header_bar,
            text="بارگذاری مجدد فایل",
            width=145,
            height=34,
            font=get_ui_font(12),
            fg_color=COLOR_NAVY,
            hover_color=COLOR_NAVY_SOFT,
            text_color=COLOR_CREAM,
            command=self._reload_catalog,
        ).pack(side="left", padx=20)

        # Dynamic view container
        self.content_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        self.content_frame.pack(fill="both", expand=True, padx=20, pady=16)

    def _short_json_path(self) -> str:
        if not self.manager.json_path:
            return "انتخاب نشده (لطفاً فایل carpets.json را انتخاب کنید)"
        p = self.manager.json_path
        return f".../{p.parent.name}/{p.name}"

    def _on_nav_click(self, key: str):
        if key == "add_product":
            self.editing_product_id = None
            self.pending_form_images = []
        self.show_section(key)

    def _clear_content(self):
        self._image_refs.clear()
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def _update_nav_highlight(self, active_key: str):
        for key, btn in self.nav_buttons.items():
            if key == active_key:
                btn.configure(fg_color=COLOR_BURGUNDY, text_color=COLOR_CREAM)
            else:
                btn.configure(fg_color="transparent", text_color=COLOR_CREAM)

    def show_section(self, key: str):
        self.current_section = key
        self._update_nav_highlight(key)
        self._clear_content()
        self.path_label.configure(text=self._short_json_path())

        if key == "products":
            self.section_title_label.configure(text="مدیریت محصولات و آمار فروشگاه")
            self._render_products_section()
        elif key == "add_product":
            title = "ویرایش مشخصات فرش" if self.editing_product_id else "افزودن فرش جدید"
            self.section_title_label.configure(text=title)
            self._render_product_form_section()
        elif key == "prices":
            self.section_title_label.configure(text="مدیریت پیشرفته قیمت‌ها و تاریخچه")
            self._render_prices_section()
        elif key == "images":
            self.section_title_label.configure(text="مدیریت و بررسی تصاویر محصولات")
            self._render_images_section()
        elif key == "backups":
            self.section_title_label.configure(text="پشتیبان‌گیری و بازیابی پایگاه داده")
            self._render_backups_section()

    # =========================================================================
    # FILE SELECTION & RELOAD
    # =========================================================================

    def _choose_json_file(self):
        selected = filedialog.askopenfilename(
            title="انتخاب فایل carpets.json",
            filetypes=[("JSON Files", "*.json")],
        )
        if not selected:
            return
        ok, msg = self.manager.set_json_path(Path(selected))
        if ok:
            messagebox.showinfo("موفق", msg)
            self.show_section(self.current_section)
        else:
            messagebox.showerror("خطا", msg)

    def _choose_project_folder(self):
        selected = filedialog.askdirectory(title="انتخاب پوشه پروژه (farsh-mamaghani یا products)")
        if not selected:
            return
        ok, msg = self.manager.set_project_folder(Path(selected))
        if ok:
            messagebox.showinfo("موفق", msg)
            self.show_section(self.current_section)
        else:
            messagebox.showerror("خطا", msg)

    def _reload_catalog(self):
        ok, msg = self.manager.load_products()
        if ok:
            self.show_section(self.current_section)
        else:
            messagebox.showerror("خطا", msg)

    def _load_thumbnail(self, path: Path, size=(64, 64)) -> Optional[ctk.CTkImage]:
        if not path.exists() or path.suffix.lower() == ".svg":
            return None
        try:
            with Image.open(path) as img:
                img = img.convert("RGBA")
                img.thumbnail(size)
                ctk_img = ctk.CTkImage(light_image=img.copy(), size=img.size)
                self._image_refs.append(ctk_img)
                return ctk_img
        except Exception:
            return None

    # =========================================================================
    # SECTION 1: PRODUCT MANAGEMENT + STATISTICS
    # =========================================================================

    def _render_products_section(self):
        stats = self.manager.get_statistics()

        # Stats Row (RTL right-to-left)
        stats_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        stats_frame.pack(fill="x", pady=(0, 14))

        cards = [
            ("کل فرش‌ها", str(stats["total"]), COLOR_NAVY),
            ("فرش‌های فعال", str(stats["active"]), COLOR_SUCCESS),
            ("فرش‌های غیرفعال", str(stats["inactive"]), COLOR_DANGER),
            ("تعداد دسته‌بندی‌ها", str(stats["categories_count"]), COLOR_GOLD_DARK),
        ]
        for label, value, accent in cards:
            card = ctk.CTkFrame(
                stats_frame,
                fg_color=COLOR_IVORY,
                corner_radius=12,
                border_width=1,
                border_color=COLOR_BORDER,
            )
            card.pack(side="right", fill="x", expand=True, padx=6)
            ctk.CTkLabel(card, text=label, font=get_ui_font(12), text_color=COLOR_MUTED).pack(
                pady=(10, 2)
            )
            ctk.CTkLabel(card, text=value, font=get_ui_font(22, "bold"), text_color=accent).pack(
                pady=(0, 10)
            )

        # Toolbar: Search + Add Button
        toolbar = ctk.CTkFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        toolbar.pack(fill="x", pady=(0, 12))

        self.search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            toolbar,
            textvariable=self.search_var,
            placeholder_text="جستجو بر اساس نام، شناسه، ابعاد یا دسته‌بندی...",
            width=360,
            height=36,
            justify="right",
            font=get_ui_font(12),
        )
        search_entry.pack(side="right", padx=12, pady=10)
        search_entry.bind("<KeyRelease>", lambda _e: self._populate_product_rows())

        ctk.CTkButton(
            toolbar,
            text="+ افزودن فرش جدید",
            height=36,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_BURGUNDY,
            hover_color=COLOR_BURGUNDY_HOVER,
            text_color=COLOR_CREAM,
            command=lambda: self._on_nav_click("add_product"),
        ).pack(side="left", padx=12, pady=10)

        # Products Scrollable Table
        self.products_list_frame = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        self.products_list_frame.pack(fill="both", expand=True)

        self._populate_product_rows()

    def _populate_product_rows(self):
        for w in self.products_list_frame.winfo_children():
            w.destroy()

        query = self.search_var.get().strip().lower()
        items = self.manager.products
        if query:
            items = [
                p
                for p in items
                if query in p["name"].lower()
                or query in p["id"].lower()
                or query in p.get("category", "").lower()
                or query in p.get("dimensions", "").lower()
            ]

        if not items:
            ctk.CTkLabel(
                self.products_list_frame,
                text="هیچ محصولی برای نمایش وجود ندارد.",
                font=get_ui_font(14),
                text_color=COLOR_MUTED,
            ).pack(pady=40)
            return

        # Header Row
        hdr = ctk.CTkFrame(self.products_list_frame, fg_color=COLOR_NAVY, corner_radius=8)
        hdr.pack(fill="x", padx=6, pady=(4, 8))
        headers = [
            ("تصویر", 72),
            ("شناسه", 95),
            ("نام فرش", 230),
            ("دسته‌بندی", 110),
            ("ابعاد", 100),
            ("قیمت (تومان)", 145),
            ("وضعیت", 80),
            ("عملیات", 210),
        ]
        for text, width in headers:
            ctk.CTkLabel(
                hdr,
                text=text,
                width=width,
                font=get_ui_font(12, "bold"),
                text_color=COLOR_CREAM,
            ).pack(side="right", padx=4, pady=8)

        for product in items:
            row = ctk.CTkFrame(
                self.products_list_frame,
                fg_color=COLOR_CREAM,
                corner_radius=10,
                border_width=1,
                border_color=COLOR_BORDER,
            )
            row.pack(fill="x", padx=6, pady=4)

            # Thumbnail
            thumb_holder = ctk.CTkLabel(row, text="بدون\nتصویر", width=72, height=58, font=get_ui_font(10))
            if self.manager.images_dir and product.get("image"):
                img_path = self.manager.images_dir / product["image"]
                ctk_img = self._load_thumbnail(img_path, size=(56, 56))
                if ctk_img:
                    thumb_holder.configure(image=ctk_img, text="")
                elif img_path.exists() and img_path.suffix.lower() == ".svg":
                    thumb_holder.configure(text="SVG", text_color=COLOR_GOLD_DARK)
            thumb_holder.pack(side="right", padx=4, pady=6)

            ctk.CTkLabel(row, text=product["id"], width=95, font=get_ui_font(11)).pack(side="right", padx=4)
            ctk.CTkLabel(
                row,
                text=product["name"],
                width=230,
                anchor="e",
                justify="right",
                wraplength=220,
                font=get_ui_font(12, "bold"),
                text_color=COLOR_TEXT,
            ).pack(side="right", padx=4)
            ctk.CTkLabel(row, text=product.get("category", "-"), width=110, font=get_ui_font(11)).pack(
                side="right", padx=4
            )
            ctk.CTkLabel(row, text=product.get("dimensions", "-"), width=100, font=get_ui_font(11)).pack(
                side="right", padx=4
            )
            ctk.CTkLabel(
                row,
                text=format_toman(product["price"], include_unit=False),
                width=145,
                font=get_ui_font(12, "bold"),
                text_color=COLOR_BURGUNDY,
            ).pack(side="right", padx=4)

            is_active = product.get("is_active", True)
            ctk.CTkLabel(
                row,
                text="فعال" if is_active else "غیرفعال",
                width=80,
                font=get_ui_font(11, "bold"),
                text_color=COLOR_SUCCESS if is_active else COLOR_DANGER,
            ).pack(side="right", padx=4)

            actions = ctk.CTkFrame(row, fg_color="transparent", width=210)
            actions.pack(side="right", padx=4, pady=6)

            ctk.CTkButton(
                actions,
                text="ویرایش",
                width=62,
                height=30,
                font=get_ui_font(11, "bold"),
                fg_color=COLOR_NAVY,
                hover_color=COLOR_NAVY_SOFT,
                command=lambda pid=product["id"]: self._start_edit_product(pid),
            ).pack(side="right", padx=2)

            ctk.CTkButton(
                actions,
                text="غیرفعال" if is_active else "فعال",
                width=64,
                height=30,
                font=get_ui_font(11),
                fg_color=COLOR_GOLD_DARK,
                hover_color=COLOR_GOLD,
                command=lambda pid=product["id"]: self._toggle_product_active(pid),
            ).pack(side="right", padx=2)

            ctk.CTkButton(
                actions,
                text="حذف",
                width=56,
                height=30,
                font=get_ui_font(11, "bold"),
                fg_color=COLOR_DANGER,
                hover_color="#7A1422",
                command=lambda pid=product["id"]: self._confirm_delete_product(pid),
            ).pack(side="right", padx=2)

    def _start_edit_product(self, product_id: str):
        product = next((p for p in self.manager.products if p["id"] == product_id), None)
        if not product:
            return
        self.editing_product_id = product_id
        self.pending_form_images = list(product.get("images", []))
        self.show_section("add_product")

    def _toggle_product_active(self, product_id: str):
        product = next((p for p in self.manager.products if p["id"] == product_id), None)
        if not product:
            return
        product["is_active"] = not product.get("is_active", True)
        ok, msg = self.manager.save_products()
        if ok:
            self.show_section("products")
        else:
            messagebox.showerror("خطا", msg)

    def _confirm_delete_product(self, product_id: str):
        product = next((p for p in self.manager.products if p["id"] == product_id), None)
        if not product:
            return
        if not messagebox.askyesno(
            "تایید حذف محصول",
            f"آیا از حذف «{product['name']}» ({product_id}) اطمینان دارید؟\n"
            "پیش از حذف، یک نسخه پشتیبان خودکار ذخیره خواهد شد.",
        ):
            return

        delete_imgs = messagebox.askyesno(
            "حذف فایل‌های تصویر",
            "آیا فایل‌های تصویر اختصاصی این فرش نیز از پوشه images حذف شوند؟\n"
            "(تصاویری که در محصولات دیگر استفاده شده‌اند هرگز حذف نمی‌شوند.)",
        )
        ok, msg = self.manager.delete_product(product_id, delete_unused_images=delete_imgs)
        if ok:
            messagebox.showinfo("حذف شد", msg)
            self.show_section("products")
        else:
            messagebox.showerror("خطا", msg)

    # =========================================================================
    # SECTION 2: ADD / EDIT CARPET FORM WITH MULTI-IMAGE SELECTION
    # =========================================================================

    def _render_product_form_section(self):
        if not self.manager.json_path:
            ctk.CTkLabel(
                self.content_frame,
                text="ابتدا فایل carpets.json را از منوی سمت راست انتخاب کنید.",
                font=get_ui_font(14, "bold"),
                text_color=COLOR_DANGER,
            ).pack(pady=40)
            return

        editing_product = (
            next((p for p in self.manager.products if p["id"] == self.editing_product_id), None)
            if self.editing_product_id
            else None
        )

        form_scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=14,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        form_scroll.pack(fill="both", expand=True)

        pid_display = editing_product["id"] if editing_product else self.manager.generate_unique_id()
        ctk.CTkLabel(
            form_scroll,
            text=f"شناسه یکتای محصول (غیرقابل تغییر): {pid_display}",
            font=get_ui_font(12, "bold"),
            text_color=COLOR_GOLD_DARK,
            anchor="e",
        ).pack(fill="x", padx=24, pady=(16, 10))

        self.form_vars = {
            "name": ctk.StringVar(value=editing_product["name"] if editing_product else ""),
            "category": ctk.StringVar(value=editing_product["category"] if editing_product else ""),
            "dimensions": ctk.StringVar(value=editing_product["dimensions"] if editing_product else ""),
            "price": ctk.StringVar(value=str(editing_product["price"]) if editing_product else ""),
            "is_active": ctk.BooleanVar(value=editing_product.get("is_active", True) if editing_product else True),
        }

        fields = [
            ("نام فرش *:", "name", "مثلاً: فرش دستباف طرح افشان تبریز"),
            ("دسته‌بندی / طرح *:", "category", "مثلاً: افشان، لچک ترنج، خشتی، ماهی"),
            ("ابعاد *:", "dimensions", "مثلاً: 3 × 2 متر"),
            ("قیمت به تومان (عدد صحیح) *:", "price", "مثلاً: 25000000"),
        ]

        for label_text, key, placeholder in fields:
            row = ctk.CTkFrame(form_scroll, fg_color="transparent")
            row.pack(fill="x", padx=24, pady=6)
            ctk.CTkLabel(
                row,
                text=label_text,
                width=210,
                anchor="e",
                font=get_ui_font(12, "bold"),
                text_color=COLOR_TEXT,
            ).pack(side="right", padx=(0, 10))
            ctk.CTkEntry(
                row,
                textvariable=self.form_vars[key],
                placeholder_text=placeholder,
                height=38,
                justify="right",
                font=get_ui_font(12),
            ).pack(side="right", fill="x", expand=True)

        # Description
        desc_row = ctk.CTkFrame(form_scroll, fg_color="transparent")
        desc_row.pack(fill="x", padx=24, pady=8)
        ctk.CTkLabel(
            desc_row,
            text="توضیحات فرش:",
            width=210,
            anchor="ne",
            font=get_ui_font(12, "bold"),
            text_color=COLOR_TEXT,
        ).pack(side="right", padx=(0, 10), pady=6)

        self.desc_textbox = ctk.CTkTextbox(
            desc_row,
            height=96,
            font=get_ui_font(12),
            border_width=1,
            border_color=COLOR_BORDER,
        )
        self.desc_textbox.pack(side="right", fill="x", expand=True)
        if editing_product and editing_product.get("description"):
            self.desc_textbox.insert("1.0", editing_product["description"])

        # Active switch
        active_row = ctk.CTkFrame(form_scroll, fg_color="transparent")
        active_row.pack(fill="x", padx=24, pady=6)
        ctk.CTkCheckBox(
            active_row,
            text="محصول فعال باشد و در وب‌سایت عمومی نمایش داده شود",
            variable=self.form_vars["is_active"],
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_BURGUNDY,
            hover_color=COLOR_BURGUNDY_HOVER,
        ).pack(side="right")

        # Multi-Image Selector & Previews
        img_box = ctk.CTkFrame(
            form_scroll,
            fg_color=COLOR_CREAM,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        img_box.pack(fill="x", padx=24, pady=12)

        img_top = ctk.CTkFrame(img_box, fg_color="transparent")
        img_top.pack(fill="x", padx=14, pady=10)
        ctk.CTkLabel(
            img_top,
            text="تصاویر فرش (اولین تصویر به عنوان تصویر اصلی نمایش داده می‌شود):",
            font=get_ui_font(12, "bold"),
            text_color=COLOR_BURGUNDY,
        ).pack(side="right")

        ctk.CTkButton(
            img_top,
            text="+ انتخاب تصویر از رایانه (چندتایی)",
            height=34,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_NAVY,
            hover_color=COLOR_NAVY_SOFT,
            command=self._pick_form_images,
        ).pack(side="left")

        self.form_images_preview_frame = ctk.CTkFrame(img_box, fg_color="transparent")
        self.form_images_preview_frame.pack(fill="x", padx=14, pady=(0, 12))
        self._render_form_image_previews()

        # Submit / Cancel
        btn_row = ctk.CTkFrame(form_scroll, fg_color="transparent")
        btn_row.pack(fill="x", padx=24, pady=18)

        ctk.CTkButton(
            btn_row,
            text="ذخیره تغییرات" if editing_product else "ثبت فرش جدید",
            width=190,
            height=42,
            font=get_ui_font(13, "bold"),
            fg_color=COLOR_BURGUNDY,
            hover_color=COLOR_BURGUNDY_HOVER,
            command=lambda: self._save_product_form(pid_display, editing_product is not None),
        ).pack(side="right", padx=6)

        ctk.CTkButton(
            btn_row,
            text="انصراف و بازگشت",
            width=140,
            height=42,
            font=get_ui_font(12),
            fg_color=COLOR_MUTED,
            hover_color="#49505C",
            command=lambda: self.show_section("products"),
        ).pack(side="right", padx=6)

    def _pick_form_images(self):
        files = filedialog.askopenfilenames(
            title="انتخاب تصاویر فرش",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.webp *.svg")],
        )
        if not files:
            return
        for f in files:
            if f not in self.pending_form_images:
                self.pending_form_images.append(f)
        self._render_form_image_previews()

    def _render_form_image_previews(self):
        for w in self.form_images_preview_frame.winfo_children():
            w.destroy()

        if not self.pending_form_images:
            ctk.CTkLabel(
                self.form_images_preview_frame,
                text="هنوز تصویری انتخاب نشده است.",
                font=get_ui_font(11),
                text_color=COLOR_MUTED,
            ).pack(pady=10)
            return

        for idx, item in enumerate(self.pending_form_images):
            card = ctk.CTkFrame(
                self.form_images_preview_frame,
                fg_color=COLOR_IVORY,
                corner_radius=10,
                border_width=2 if idx == 0 else 1,
                border_color=COLOR_BURGUNDY if idx == 0 else COLOR_BORDER,
            )
            card.pack(side="right", padx=6, pady=6)

            full_path = Path(item)
            if not full_path.is_absolute() and self.manager.images_dir:
                full_path = self.manager.images_dir / item

            thumb = self._load_thumbnail(full_path, size=(92, 92))
            if thumb:
                ctk.CTkLabel(card, image=thumb, text="").pack(padx=8, pady=(8, 4))
            else:
                ctk.CTkLabel(card, text=full_path.suffix.upper() or "IMG", width=92, height=70).pack(
                    padx=8, pady=(8, 4)
                )

            caption = "تصویر اصلی" if idx == 0 else f"تصویر {idx + 1}"
            ctk.CTkLabel(
                card,
                text=f"{caption}\n{full_path.name[:16]}",
                font=get_ui_font(10),
                text_color=COLOR_BURGUNDY if idx == 0 else COLOR_TEXT,
            ).pack(padx=6)

            ctrl = ctk.CTkFrame(card, fg_color="transparent")
            ctrl.pack(pady=(4, 8))
            if idx != 0:
                ctk.CTkButton(
                    ctrl,
                    text="اصلی",
                    width=44,
                    height=24,
                    font=get_ui_font(10),
                    fg_color=COLOR_GOLD_DARK,
                    command=lambda i=idx: self._set_main_form_image(i),
                ).pack(side="right", padx=2)

            ctk.CTkButton(
                ctrl,
                text="حذف",
                width=44,
                height=24,
                font=get_ui_font(10),
                fg_color=COLOR_DANGER,
                command=lambda i=idx: self._remove_form_image(i),
            ).pack(side="right", padx=2)

    def _set_main_form_image(self, index: int):
        img = self.pending_form_images.pop(index)
        self.pending_form_images.insert(0, img)
        self._render_form_image_previews()

    def _remove_form_image(self, index: int):
        self.pending_form_images.pop(index)
        self._render_form_image_previews()

    def _save_product_form(self, product_id: str, is_edit: bool):
        name = self.form_vars["name"].get().strip()
        category = self.form_vars["category"].get().strip()
        dimensions = self.form_vars["dimensions"].get().strip()
        raw_price = normalize_digits(self.form_vars["price"].get()).replace(",", "").strip()
        description = self.desc_textbox.get("1.0", "end").strip()
        is_active = bool(self.form_vars["is_active"].get())

        if not name or not category or not dimensions or not raw_price:
            messagebox.showwarning("اطلاعات ناقص", "لطفاً تمام فیلدهای ستاره‌دار (*) را تکمیل کنید.")
            return

        if not raw_price.isdigit():
            messagebox.showerror("قیمت نامعتبر", "قیمت باید یک عدد صحیح غیرمنفی (به تومان) باشد.")
            return

        price_int = int(raw_price)

        # Resolve and copy newly added local images into shared products/images/
        final_images: List[str] = []
        try:
            for item in self.pending_form_images:
                p = Path(item)
                if p.is_absolute():
                    copied = self.manager.import_images_for_product(product_id, [str(p)])
                    final_images.extend(copied)
                else:
                    final_images.append(item)
        except Exception as exc:
            messagebox.showerror("خطا در کپی تصاویر", str(exc))
            return

        final_images = list(dict.fromkeys(final_images))
        main_image = final_images[0] if final_images else ""

        record = {
            "id": product_id,
            "name": name,
            "image": main_image,
            "images": final_images,
            "price": price_int,
            "currency": "TOMAN",
            "dimensions": dimensions,
            "description": description,
            "category": category,
            "is_active": is_active,
        }

        if is_edit:
            for idx, existing in enumerate(self.manager.products):
                if existing["id"] == product_id:
                    self.manager.products[idx] = record
                    break
        else:
            self.manager.products.append(record)

        ok, msg = self.manager.save_products(create_backup=True, backup_reason="save_product")
        if ok:
            messagebox.showinfo("ذخیره شد", msg)
            self.editing_product_id = None
            self.pending_form_images = []
            self.show_section("products")
        else:
            messagebox.showerror("خطا", msg)

    # =========================================================================
    # SECTION 3: ADVANCED PRICE MANAGEMENT (BULK + INDIVIDUAL + UNDO/HISTORY)
    # =========================================================================

    def _render_prices_section(self):
        self.current_bulk_preview = None
        self.current_individual_preview = None

        tabs = ctk.CTkTabview(
            self.content_frame,
            fg_color=COLOR_IVORY,
            segmented_button_selected_color=COLOR_BURGUNDY,
            segmented_button_selected_hover_color=COLOR_BURGUNDY_HOVER,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        tabs.pack(fill="both", expand=True)

        tab_bulk = tabs.add("تغییر قیمت گروهی")
        tab_single = tabs.add("تغییر قیمت تکی")
        tab_history = tabs.add("تاریخچه و بازگردانی (Undo)")

        self._build_bulk_price_tab(tab_bulk)
        self._build_individual_price_tab(tab_single)
        self._build_price_history_tab(tab_history)

    def _build_bulk_price_tab(self, parent):
        top = ctk.CTkFrame(parent, fg_color=COLOR_CREAM, corner_radius=12)
        top.pack(fill="x", padx=12, pady=10)

        ctk.CTkLabel(
            top,
            text=f"سیاست محاسبه و گرد کردن: Decimal دقیق — {ROUNDING_POLICY_NAME}",
            font=get_ui_font(11),
            text_color=COLOR_GOLD_DARK,
        ).pack(anchor="e", padx=14, pady=(8, 4))

        ctrl_row = ctk.CTkFrame(top, fg_color="transparent")
        ctrl_row.pack(fill="x", padx=14, pady=(4, 12))

        self.bulk_mode_var = ctk.StringVar(value=MODE_MULTIPLIER)
        modes = [
            (MODE_MULTIPLIER, "حالت A: ضریبی (مثلاً 1.1 یا 0.9)"),
            (MODE_FIXED, "حالت B: مبلغ ثابت به تومان (مثلاً 1000000 یا -500000)"),
            (MODE_PERCENTAGE, "حالت C: درصدی (مثلاً 10 یا -15)"),
        ]
        modes_box = ctk.CTkFrame(ctrl_row, fg_color="transparent")
        modes_box.pack(side="right", fill="x")
        for val, text in modes:
            ctk.CTkRadioButton(
                modes_box,
                text=text,
                variable=self.bulk_mode_var,
                value=val,
                font=get_ui_font(12),
                fg_color=COLOR_BURGUNDY,
                command=self._invalidate_bulk_preview,
            ).pack(anchor="e", pady=2)

        right_inputs = ctk.CTkFrame(ctrl_row, fg_color="transparent")
        right_inputs.pack(side="left", padx=10)

        self.bulk_value_var = ctk.StringVar()
        entry = ctk.CTkEntry(
            right_inputs,
            textvariable=self.bulk_value_var,
            placeholder_text="مقدار تغییر را وارد کنید...",
            width=220,
            height=38,
            justify="right",
            font=get_ui_font(13),
        )
        entry.pack(pady=(0, 8))
        entry.bind("<KeyRelease>", lambda _e: self._invalidate_bulk_preview())

        self.bulk_only_active_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            right_inputs,
            text="فقط روی فرش‌های فعال اعمال شود",
            variable=self.bulk_only_active_var,
            font=get_ui_font(11),
            fg_color=COLOR_BURGUNDY,
            command=self._invalidate_bulk_preview,
        ).pack(anchor="e", pady=(0, 8))

        btn_bar = ctk.CTkFrame(right_inputs, fg_color="transparent")
        btn_bar.pack()
        ctk.CTkButton(
            btn_bar,
            text="محاسبه پیش‌نمایش",
            width=130,
            height=36,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_NAVY,
            hover_color=COLOR_NAVY_SOFT,
            command=self._compute_bulk_preview,
        ).pack(side="right", padx=4)

        self.apply_bulk_btn = ctk.CTkButton(
            btn_bar,
            text="اعمال نهایی قیمت‌ها",
            width=140,
            height=36,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_BURGUNDY,
            hover_color=COLOR_BURGUNDY_HOVER,
            state="disabled",
            command=self._apply_bulk_preview,
        )
        self.apply_bulk_btn.pack(side="right", padx=4)

        # Summary banner
        self.bulk_summary_label = ctk.CTkLabel(
            parent,
            text="ابتدا نوع و مقدار تغییر را مشخص کرده و دکمه «محاسبه پیش‌نمایش» را بزنید.",
            font=get_ui_font(12, "bold"),
            text_color=COLOR_NAVY,
            anchor="e",
            justify="right",
        )
        self.bulk_summary_label.pack(fill="x", padx=16, pady=(2, 8))

        # Preview table
        self.bulk_preview_frame = ctk.CTkScrollableFrame(
            parent,
            fg_color=COLOR_CREAM,
            corner_radius=10,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        self.bulk_preview_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _invalidate_bulk_preview(self):
        self.current_bulk_preview = None
        self.apply_bulk_btn.configure(state="disabled")

    def _compute_bulk_preview(self):
        try:
            preview = build_bulk_preview(
                self.manager.products,
                mode=self.bulk_mode_var.get(),
                raw_value=self.bulk_value_var.get(),
                only_active=self.bulk_only_active_var.get(),
            )
        except ValueError as exc:
            self._invalidate_bulk_preview()
            messagebox.showwarning("خطای محاسبه", str(exc))
            return

        self.current_bulk_preview = preview
        self.apply_bulk_btn.configure(state="normal")

        summary = (
            f"تعداد فرش‌های مشمول: {len(preview.rows)}  |  "
            f"مجموع قبلی: {format_toman(preview.total_old)}  |  "
            f"مجموع جدید: {format_toman(preview.total_new)}  |  "
            f"اختلاف کل: {format_signed_diff(preview.total_difference)} تومان"
        )
        self.bulk_summary_label.configure(text=summary, text_color=COLOR_BURGUNDY)

        for w in self.bulk_preview_frame.winfo_children():
            w.destroy()

        hdr = ctk.CTkFrame(self.bulk_preview_frame, fg_color=COLOR_NAVY, corner_radius=6)
        hdr.pack(fill="x", padx=4, pady=4)
        for text, width in [
            ("نام فرش", 310),
            ("قیمت قبلی (تومان)", 180),
            ("قیمت جدید (تومان)", 180),
            ("اختلاف (تومان)", 170),
        ]:
            ctk.CTkLabel(
                hdr, text=text, width=width, font=get_ui_font(12, "bold"), text_color=COLOR_CREAM
            ).pack(side="right", padx=6, pady=6)

        for r in preview.rows:
            row = ctk.CTkFrame(self.bulk_preview_frame, fg_color=COLOR_IVORY, corner_radius=6)
            row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(row, text=r.product_name, width=310, anchor="e", font=get_ui_font(12)).pack(
                side="right", padx=6, pady=5
            )
            ctk.CTkLabel(row, text=f"{r.old_price:,}", width=180, font=get_ui_font(12)).pack(
                side="right", padx=6
            )
            ctk.CTkLabel(
                row,
                text=f"{r.new_price:,}",
                width=180,
                font=get_ui_font(12, "bold"),
                text_color=COLOR_NAVY,
            ).pack(side="right", padx=6)
            diff_color = COLOR_SUCCESS if r.difference > 0 else (COLOR_DANGER if r.difference < 0 else COLOR_MUTED)
            ctk.CTkLabel(
                row,
                text=format_signed_diff(r.difference),
                width=170,
                font=get_ui_font(12, "bold"),
                text_color=diff_color,
            ).pack(side="right", padx=6)

    def _apply_bulk_preview(self):
        if not self.current_bulk_preview:
            return
        preview = self.current_bulk_preview

        if not messagebox.askyesno(
            "تایید نهایی تغییر قیمت گروهی",
            f"آیا از تغییر قیمت {len(preview.rows)} فرش اطمینان دارید؟\n"
            f"مجموع قبلی: {format_toman(preview.total_old)}\n"
            f"مجموع جدید: {format_toman(preview.total_new)}\n\n"
            "پیش از اعمال، پشتیبان خودکار ایجاد شده و امکان بازگردانی (Undo) وجود دارد.",
        ):
            return

        # Lock against double application immediately
        self.current_bulk_preview = None
        self.apply_bulk_btn.configure(state="disabled")

        self.manager.create_timestamped_backup(reason="bulk_price")
        history_entry = apply_preview_to_products(self.manager.products, preview)
        ok, msg = self.manager.save_products(create_backup=False)
        if ok:
            self.manager.append_price_history(history_entry)
            messagebox.showinfo("انجام شد", "قیمت تمامی فرش‌های انتخاب‌شده با موفقیت به‌روزرسانی شد.")
            self.show_section("prices")
        else:
            messagebox.showerror("خطا", msg)

    def _build_individual_price_tab(self, parent):
        box = ctk.CTkFrame(parent, fg_color=COLOR_CREAM, corner_radius=12)
        box.pack(fill="x", padx=16, pady=16)

        if not self.manager.products:
            ctk.CTkLabel(box, text="محصولی ثبت نشده است.", font=get_ui_font(13)).pack(pady=24)
            return

        options = [f"{p['id']} | {p['name']}" for p in self.manager.products]
        self.single_product_var = ctk.StringVar(value=options[0])

        ctk.CTkLabel(box, text="انتخاب فرش:", font=get_ui_font(12, "bold")).pack(
            anchor="e", padx=16, pady=(14, 4)
        )
        ctk.CTkOptionMenu(
            box,
            variable=self.single_product_var,
            values=options,
            width=480,
            height=38,
            font=get_ui_font(12),
            fg_color=COLOR_NAVY,
            button_color=COLOR_BURGUNDY,
            command=lambda _v: self._refresh_single_current_price(),
        ).pack(anchor="e", padx=16, pady=(0, 10))

        self.single_current_label = ctk.CTkLabel(
            box, text="", font=get_ui_font(13, "bold"), text_color=COLOR_BURGUNDY
        )
        self.single_current_label.pack(anchor="e", padx=16, pady=4)

        self.single_new_price_var = ctk.StringVar()
        ctk.CTkEntry(
            box,
            textvariable=self.single_new_price_var,
            placeholder_text="قیمت جدید به تومان (مثلاً 28500000)",
            width=320,
            height=38,
            justify="right",
            font=get_ui_font(13),
        ).pack(anchor="e", padx=16, pady=8)

        btn_row = ctk.CTkFrame(box, fg_color="transparent")
        btn_row.pack(anchor="e", padx=16, pady=10)

        ctk.CTkButton(
            btn_row,
            text="پیش‌نمایش تغییر",
            width=140,
            height=36,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_NAVY,
            command=self._preview_single_price,
        ).pack(side="right", padx=4)

        self.apply_single_btn = ctk.CTkButton(
            btn_row,
            text="تایید و ذخیره قیمت جدید",
            width=170,
            height=36,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_BURGUNDY,
            state="disabled",
            command=self._apply_single_price,
        )
        self.apply_single_btn.pack(side="right", padx=4)

        self.single_preview_label = ctk.CTkLabel(
            parent, text="", font=get_ui_font(13), text_color=COLOR_NAVY, justify="right"
        )
        self.single_preview_label.pack(anchor="e", padx=24, pady=12)

        self._refresh_single_current_price()

    def _get_selected_single_product(self) -> Optional[dict]:
        selected = self.single_product_var.get()
        pid = selected.split("|")[0].strip()
        return next((p for p in self.manager.products if p["id"] == pid), None)

    def _refresh_single_current_price(self):
        p = self._get_selected_single_product()
        self.current_individual_preview = None
        self.apply_single_btn.configure(state="disabled")
        if p:
            self.single_current_label.configure(text=f"قیمت فعلی: {format_toman(p['price'])}")
            self.single_preview_label.configure(text="")

    def _preview_single_price(self):
        product = self._get_selected_single_product()
        if not product:
            return
        try:
            preview = build_individual_preview(product, self.single_new_price_var.get())
        except ValueError as exc:
            messagebox.showwarning("خطا", str(exc))
            return

        self.current_individual_preview = preview
        self.apply_single_btn.configure(state="normal")
        row = preview.rows[0]
        self.single_preview_label.configure(
            text=(
                f"فرش: {row.product_name}\n"
                f"قیمت قبلی: {format_toman(row.old_price)}\n"
                f"قیمت جدید: {format_toman(row.new_price)}\n"
                f"اختلاف: {format_signed_diff(row.difference)} تومان"
            )
        )

    def _apply_single_price(self):
        if not self.current_individual_preview:
            return
        preview = self.current_individual_preview
        row = preview.rows[0]
        if not messagebox.askyesno(
            "تایید ویرایش قیمت",
            f"قیمت «{row.product_name}» از {format_toman(row.old_price)} به {format_toman(row.new_price)} تغییر یابد؟",
        ):
            return

        self.current_individual_preview = None
        self.apply_single_btn.configure(state="disabled")
        self.manager.create_timestamped_backup(reason="single_price")
        entry = apply_preview_to_products(self.manager.products, preview)
        ok, msg = self.manager.save_products(create_backup=False)
        if ok:
            self.manager.append_price_history(entry)
            messagebox.showinfo("ذخیره شد", "قیمت جدید ثبت شد.")
            self.show_section("prices")
        else:
            messagebox.showerror("خطا", msg)

    def _build_price_history_tab(self, parent):
        top = ctk.CTkFrame(parent, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=10)

        ctk.CTkLabel(
            top,
            text="تاریخچه تغییرات قیمت (بازگردانی فقط قیمت‌ها را برمی‌گرداند و سایر ویرایش‌ها دست‌نخورده می‌مانند):",
            font=get_ui_font(12, "bold"),
            text_color=COLOR_NAVY,
        ).pack(side="right")

        ctk.CTkButton(
            top,
            text="بازگردانی آخرین تغییر قیمت (Undo)",
            height=36,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_DANGER,
            hover_color="#7A1422",
            command=self._undo_last_price_change,
        ).pack(side="left")

        scroll = ctk.CTkScrollableFrame(parent, fg_color=COLOR_CREAM, corner_radius=10)
        scroll.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        if not self.manager.price_history:
            ctk.CTkLabel(scroll, text="هنوز تغییری در تاریخچه ثبت نشده است.", font=get_ui_font(13)).pack(
                pady=30
            )
            return

        for entry in reversed(self.manager.price_history):
            undone = entry.get("undone", False)
            card = ctk.CTkFrame(
                scroll,
                fg_color=COLOR_IVORY,
                corner_radius=10,
                border_width=1,
                border_color=COLOR_BORDER,
            )
            card.pack(fill="x", padx=6, pady=5)

            status = " (بازگردانی شده)" if undone else " (فعال)"
            header = (
                f"{entry.get('adjustment_label', '')} | مقدار: {entry.get('adjustment_value', '')} | "
                f"تعداد فرش‌ها: {len(entry.get('affected_product_ids', []))} | "
                f"تاریخ: {entry.get('timestamp', '')}{status}"
            )
            ctk.CTkLabel(
                card,
                text=header,
                font=get_ui_font(12, "bold"),
                text_color=COLOR_MUTED if undone else COLOR_BURGUNDY,
                anchor="e",
            ).pack(fill="x", padx=12, pady=(8, 4))

            sample_lines = []
            prev_map = entry.get("previous_prices", {})
            new_map = entry.get("new_prices", {})
            for pid in list(prev_map.keys())[:5]:
                sample_lines.append(f"{pid}: {prev_map[pid]:,} ← {new_map.get(pid, 0):,} تومان")
            if len(prev_map) > 5:
                sample_lines.append(f"... و {len(prev_map) - 5} محصول دیگر")

            ctk.CTkLabel(
                card,
                text="  |  ".join(sample_lines),
                font=get_ui_font(11),
                text_color=COLOR_TEXT,
                anchor="e",
                wraplength=920,
                justify="right",
            ).pack(fill="x", padx=12, pady=(0, 10))

    def _undo_last_price_change(self):
        active_entries = [e for e in self.manager.price_history if not e.get("undone", False)]
        if not active_entries:
            messagebox.showinfo("تاریخچه", "تغییر قیمت فعالی برای بازگردانی وجود ندارد.")
            return

        last = active_entries[-1]
        if not messagebox.askyesno(
            "تایید بازگردانی قیمت",
            f"آیا آخرین تغییر ({last.get('adjustment_label')} — {last.get('timestamp')}) بازگردانی شود؟\n"
            "قیمت‌های قبلی دقیقاً بازیابی می‌شوند و نام یا توضیحات تغییر نخواهد کرد.",
        ):
            return

        self.manager.create_timestamped_backup(reason="pre_undo")
        undone_entry, restored_count, missing_ids = undo_last_adjustment(
            self.manager.products, self.manager.price_history
        )
        if not undone_entry:
            return

        ok, msg = self.manager.save_products(create_backup=False)
        if ok:
            self.manager.save_price_history()
            extra = f"\n({len(missing_ids)} محصول قبلاً حذف شده بود)" if missing_ids else ""
            messagebox.showinfo("بازگردانی انجام شد", f"قیمت {restored_count} فرش به حالت قبل بازگشت.{extra}")
            self.show_section("prices")
        else:
            messagebox.showerror("خطا", msg)

    # =========================================================================
    # SECTION 4: IMAGE MANAGEMENT & AUDIT
    # =========================================================================

    def _render_images_section(self):
        if not self.manager.images_dir:
            ctk.CTkLabel(self.content_frame, text="ابتدا فایل carpets.json را باز کنید.").pack(pady=30)
            return

        missing_refs, orphan_files = self.manager.audit_images()
        usage_map = self.manager.get_image_usage_map()

        summary = ctk.CTkFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        summary.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            summary,
            text=(
                f"مسیر پوشه تصاویر: {self.manager.images_dir}  |  "
                f"تصاویر استفاده‌شده: {len(usage_map)}  |  "
                f"ارجاعات مفقود: {len(missing_refs)}  |  "
                f"فایل‌های بدون استفاده: {len(orphan_files)}"
            ),
            font=get_ui_font(12, "bold"),
            text_color=COLOR_NAVY,
            anchor="e",
            wraplength=980,
            justify="right",
        ).pack(fill="x", padx=16, pady=12)

        scroll = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        scroll.pack(fill="both", expand=True)

        # Missing references alert
        if missing_refs:
            ctk.CTkLabel(
                scroll,
                text="هشدار — تصاویر ثبت‌شده در JSON که فایل آن‌ها در پوشه images وجود ندارد:",
                font=get_ui_font(12, "bold"),
                text_color=COLOR_DANGER,
                anchor="e",
            ).pack(fill="x", padx=12, pady=(8, 4))
            for pid, fname in missing_refs:
                ctk.CTkLabel(
                    scroll,
                    text=f"• محصول {pid} ← فایل مفقود: {fname}",
                    font=get_ui_font(11),
                    text_color=COLOR_DANGER,
                    anchor="e",
                ).pack(fill="x", padx=20)

        # Orphan files cleanup
        if orphan_files:
            ctk.CTkLabel(
                scroll,
                text="فایل‌های موجود در پوشه images که به هیچ محصولی متصل نیستند:",
                font=get_ui_font(12, "bold"),
                text_color=COLOR_GOLD_DARK,
                anchor="e",
            ).pack(fill="x", padx=12, pady=(12, 4))

            for fname in orphan_files:
                row = ctk.CTkFrame(scroll, fg_color=COLOR_CREAM, corner_radius=8)
                row.pack(fill="x", padx=12, pady=3)
                ctk.CTkLabel(row, text=fname, font=get_ui_font(11), anchor="e").pack(
                    side="right", padx=10, pady=6
                )
                ctk.CTkButton(
                    row,
                    text="حذف فایل بدون استفاده",
                    width=145,
                    height=28,
                    font=get_ui_font(11),
                    fg_color=COLOR_DANGER,
                    command=lambda fn=fname: self._delete_orphan_image(fn),
                ).pack(side="left", padx=10, pady=6)

        # Active gallery by product
        ctk.CTkLabel(
            scroll,
            text="نمای کلی تصاویر متصل به محصولات:",
            font=get_ui_font(13, "bold"),
            text_color=COLOR_BURGUNDY,
            anchor="e",
        ).pack(fill="x", padx=12, pady=(14, 6))

        for product in self.manager.products:
            p_card = ctk.CTkFrame(scroll, fg_color=COLOR_CREAM, corner_radius=10)
            p_card.pack(fill="x", padx=12, pady=5)

            top = ctk.CTkFrame(p_card, fg_color="transparent")
            top.pack(fill="x", padx=10, pady=6)
            ctk.CTkLabel(
                top,
                text=f"{product['name']} ({product['id']}) — {len(product.get('images', []))} تصویر",
                font=get_ui_font(12, "bold"),
                text_color=COLOR_NAVY,
            ).pack(side="right")

            ctk.CTkButton(
                top,
                text="افزودن / مدیریت تصاویر این فرش",
                width=195,
                height=28,
                font=get_ui_font(11),
                fg_color=COLOR_NAVY,
                command=lambda pid=product["id"]: self._start_edit_product(pid),
            ).pack(side="left")

            thumbs_row = ctk.CTkFrame(p_card, fg_color="transparent")
            thumbs_row.pack(fill="x", padx=10, pady=(0, 8))

            for img_name in product.get("images", []):
                img_path = self.manager.images_dir / img_name
                box = ctk.CTkFrame(thumbs_row, fg_color=COLOR_IVORY, corner_radius=8)
                box.pack(side="right", padx=4, pady=4)
                thumb = self._load_thumbnail(img_path, size=(68, 68))
                if thumb:
                    ctk.CTkLabel(box, image=thumb, text="").pack(padx=6, pady=(6, 2))
                else:
                    status = "موجود (SVG)" if img_path.exists() else "مفقود!"
                    ctk.CTkLabel(
                        box,
                        text=status,
                        width=68,
                        height=50,
                        font=get_ui_font(10),
                        text_color=COLOR_GOLD_DARK if img_path.exists() else COLOR_DANGER,
                    ).pack(padx=6, pady=(6, 2))
                ctk.CTkLabel(box, text=img_name[:18], font=get_ui_font(9)).pack(padx=6, pady=(0, 4))

    def _delete_orphan_image(self, filename: str):
        if not messagebox.askyesno(
            "تایید حذف تصویر بدون استفاده",
            f"آیا فایل «{filename}» از پوشه images حذف شود؟",
        ):
            return
        ok, msg = self.manager.safe_delete_image_file(filename)
        if ok:
            messagebox.showinfo("حذف شد", msg)
            self.show_section("images")
        else:
            messagebox.showwarning("امکان حذف نیست", msg)

    # =========================================================================
    # SECTION 5: BACKUP & RESTORE
    # =========================================================================

    def _render_backups_section(self):
        actions = ctk.CTkFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        actions.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            actions,
            text="مدیریت نسخه‌های پشتیبان فایل carpets.json",
            font=get_ui_font(14, "bold"),
            text_color=COLOR_BURGUNDY,
            anchor="e",
        ).pack(fill="x", padx=16, pady=(14, 6))

        btn_bar = ctk.CTkFrame(actions, fg_color="transparent")
        btn_bar.pack(fill="x", padx=16, pady=(4, 14))

        ctk.CTkButton(
            btn_bar,
            text="ذخیره نسخه پشتیبان در مسیر دلخواه (Export)",
            height=38,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_NAVY,
            hover_color=COLOR_NAVY_SOFT,
            command=self._export_backup_dialog,
        ).pack(side="right", padx=6)

        ctk.CTkButton(
            btn_bar,
            text="بازیابی از فایل پشتیبان (Import)",
            height=38,
            font=get_ui_font(12, "bold"),
            fg_color=COLOR_BURGUNDY,
            hover_color=COLOR_BURGUNDY_HOVER,
            command=self._import_backup_dialog,
        ).pack(side="right", padx=6)

        ctk.CTkButton(
            btn_bar,
            text="ایجاد پشتیبان فوری محلی",
            height=38,
            font=get_ui_font(12),
            fg_color=COLOR_GOLD_DARK,
            hover_color=COLOR_GOLD,
            command=self._create_manual_local_backup,
        ).pack(side="right", padx=6)

        # Automatic timestamped backups list
        list_frame = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color=COLOR_IVORY,
            corner_radius=12,
            border_width=1,
            border_color=COLOR_BORDER,
        )
        list_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(
            list_frame,
            text="پشتیبان‌های خودکار زمان‌دار (ذخیره‌شده پیش از عملیات‌های حساس):",
            font=get_ui_font(13, "bold"),
            text_color=COLOR_NAVY,
            anchor="e",
        ).pack(fill="x", padx=12, pady=(10, 8))

        backups = self.manager.list_local_backups()
        if not backups:
            ctk.CTkLabel(list_frame, text="هنوز نسخه پشتیبانی ایجاد نشده است.", font=get_ui_font(12)).pack(
                pady=30
            )
            return

        for bpath in backups:
            row = ctk.CTkFrame(list_frame, fg_color=COLOR_CREAM, corner_radius=8)
            row.pack(fill="x", padx=10, pady=4)
            size_kb = bpath.stat().st_size / 1024
            ctk.CTkLabel(
                row,
                text=f"{bpath.name}   ({size_kb:.1f} KB)",
                font=get_ui_font(11, "bold"),
                anchor="e",
            ).pack(side="right", padx=12, pady=8)
            ctk.CTkButton(
                row,
                text="بازیابی این نسخه",
                width=130,
                height=30,
                font=get_ui_font(11, "bold"),
                fg_color=COLOR_BURGUNDY,
                command=lambda bp=bpath: self._restore_specific_backup(bp),
            ).pack(side="left", padx=10, pady=6)

    def _export_backup_dialog(self):
        target = filedialog.asksaveasfilename(
            title="ذخیره نسخه پشتیبان JSON",
            defaultextension=".json",
            initialfile="carpets_backup.json",
            filetypes=[("JSON Files", "*.json")],
        )
        if not target:
            return
        ok, msg = self.manager.export_backup(Path(target))
        if ok:
            messagebox.showinfo("موفق", msg)
        else:
            messagebox.showerror("خطا", msg)

    def _import_backup_dialog(self):
        selected = filedialog.askopenfilename(
            title="انتخاب فایل پشتیبان جهت بازیابی",
            filetypes=[("JSON Files", "*.json")],
        )
        if not selected:
            return
        self._restore_specific_backup(Path(selected))

    def _create_manual_local_backup(self):
        created = self.manager.create_timestamped_backup(reason="manual")
        if created:
            messagebox.showinfo("پشتیبان ایجاد شد", f"نسخه پشتیبان ذخیره شد:\n{created.name}")
            self.show_section("backups")
        else:
            messagebox.showwarning("خطا", "ابتدا فایل carpets.json را بارگذاری کنید.")

    def _restore_specific_backup(self, backup_path: Path):
        valid, msg, _ = self.manager.validate_backup_file(backup_path)
        if not valid:
            messagebox.showerror("فایل نامعتبر", msg)
            return
        if not messagebox.askyesno(
            "تایید بازیابی پشتیبان",
            f"{msg}\n\nآیا فایل فعلی carpets.json با این نسخه جایگزین شود؟\n"
            "(پیش از جایگزینی، یک پشتیبان خودکار از وضعیت فعلی ذخیره می‌شود.)",
        ):
            return
        ok, res_msg = self.manager.restore_from_backup(backup_path)
        if ok:
            messagebox.showinfo("بازیابی شد", res_msg)
            self.show_section("products")
        else:
            messagebox.showerror("خطا", res_msg)


if __name__ == "__main__":
    app = FarshMamaghaniAdminApp()
    app.mainloop()
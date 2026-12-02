from datetime import datetime
import json
import os
from pathlib import Path
import re
import shutil
import tempfile
from typing import Dict, List, Optional, Set, Tuple

from .validator import ALLOWED_IMAGE_EXTENSIONS, validate_catalog


def atomic_write_json(target_path: Path, data) -> None:
    """Write JSON to a temporary file in the same directory and atomically replace."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        dir=str(target_path.parent),
        prefix=".tmp_",
        suffix=".json",
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
            json.dump(data, tmp_file, ensure_ascii=False, indent=2)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())
        os.replace(temp_name, target_path)
    except Exception:
        if os.path.exists(temp_name):
            os.remove(temp_name)
        raise


class DataManager:
    """Manages shared carpets.json, shared images folder, local backups, and price history."""

    def __init__(self, app_base_dir: Optional[Path] = None):
        self.app_base_dir = Path(app_base_dir) if app_base_dir else Path(__file__).resolve().parent.parent
        self.admin_data_dir = self.app_base_dir / "admin_data"
        self.backups_dir = self.admin_data_dir / "backups"
        self.config_file = self.admin_data_dir / "config.json"
        self.history_file = self.admin_data_dir / "price_history.json"

        self.admin_data_dir.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)

        self.json_path: Optional[Path] = None
        self.images_dir: Optional[Path] = None
        self.products: List[dict] = []
        self.price_history: List[dict] = self._load_price_history()

        self._auto_locate_catalog()

    def _auto_locate_catalog(self) -> None:
        """Load saved path from config.json or auto-detect ../products/carpets.json."""
        if self.config_file.exists():
            try:
                cfg = json.loads(self.config_file.read_text(encoding="utf-8"))
                saved = Path(cfg.get("json_path", ""))
                if saved.exists() and saved.is_file():
                    self.set_json_path(saved)
                    return
            except Exception:
                pass

        default_candidate = self.app_base_dir.parent / "products" / "carpets.json"
        if default_candidate.exists():
            self.set_json_path(default_candidate)

    def _save_config(self) -> None:
        if self.json_path:
            atomic_write_json(self.config_file, {"json_path": str(self.json_path)})

    def set_project_folder(self, folder_path: Path) -> Tuple[bool, str]:
        """Accept either repository root (farsh-mamaghani/) or products/ folder."""
        folder = Path(folder_path)
        if (folder / "products" / "carpets.json").exists():
            return self.set_json_path(folder / "products" / "carpets.json")
        if (folder / "carpets.json").exists():
            return self.set_json_path(folder / "carpets.json")
        return False, "فایل carpets.json در پوشه انتخاب‌شده پیدا نشد."

    def set_json_path(self, json_path: Path) -> Tuple[bool, str]:
        path = Path(json_path).resolve()
        if not path.exists():
            return False, f"فایل یافت نشد: {path}"
        self.json_path = path
        self.images_dir = path.parent / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)
        self._save_config()
        return self.load_products()

    def load_products(self) -> Tuple[bool, str]:
        if not self.json_path or not self.json_path.exists():
            return False, "مسیر فایل carpets.json انتخاب نشده است."
        try:
            raw = json.loads(self.json_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            return False, f"خطای نحو JSON در فایل carpets.json:\n{exc}"
        except Exception as exc:
            return False, f"خطا در خواندن فایل:\n{exc}"

        valid, errors = validate_catalog(raw)
        if not valid:
            return False, "فایل carpets.json معتبر نیست:\n• " + "\n• ".join(errors[:6])

        # Normalize images list consistency without mutating IDs
        for item in raw:
            imgs = list(dict.fromkeys([x.strip() for x in item.get("images", []) if x.strip()]))
            main_img = item.get("image", "").strip()
            if main_img and main_img not in imgs:
                imgs.insert(0, main_img)
            item["images"] = imgs
            item["image"] = imgs[0] if imgs else ""
            item.setdefault("currency", "TOMAN")
            item.setdefault("is_active", True)

        self.products = raw
        return True, f"{len(self.products)} محصول با موفقیت بارگذاری شد."

    def save_products(self, create_backup: bool = False, backup_reason: str = "manual") -> Tuple[bool, str]:
        if not self.json_path:
            return False, "مسیر فایل carpets.json مشخص نشده است."

        valid, errors = validate_catalog(self.products)
        if not valid:
            return False, "خطای اعتبارسنجی پیش از ذخیره:\n• " + "\n• ".join(errors[:6])

        if create_backup and self.json_path.exists():
            self.create_timestamped_backup(reason=backup_reason)

        try:
            atomic_write_json(self.json_path, self.products)
            return True, "تغییرات با موفقیت و به صورت ایمن ذخیره شد."
        except Exception as exc:
            return False, f"خطا در ذخیره‌سازی فایل JSON:\n{exc}"

    def generate_unique_id(self) -> str:
        """Generate permanent unique IDs in format carpet-001, carpet-002, ..."""
        max_num = 0
        existing_ids = {p["id"] for p in self.products}
        for pid in existing_ids:
            match = re.match(r"^carpet-(\d+)$", pid)
            if match:
                max_num = max(max_num, int(match.group(1)))
        candidate_num = max_num + 1
        while f"carpet-{candidate_num:03d}" in existing_ids:
            candidate_num += 1
        return f"carpet-{candidate_num:03d}"

    def import_images_for_product(self, product_id: str, source_paths: List[str]) -> List[str]:
        """Copy selected images into shared products/images/ with safe unique filenames."""
        if not self.images_dir:
            raise RuntimeError("پوشه تصاویر تنظیم نشده است.")
        self.images_dir.mkdir(parents=True, exist_ok=True)

        copied_filenames: List[str] = []
        existing_files = {p.name.lower() for p in self.images_dir.iterdir() if p.is_file()}

        for src in source_paths:
            src_path = Path(src)
            if not src_path.exists() or not src_path.is_file():
                continue
            ext = src_path.suffix.lower()
            if ext not in ALLOWED_IMAGE_EXTENSIONS:
                raise ValueError(f"فرمت تصویر پشتیبانی نمی‌شود: {src_path.name}")

            # If file is already inside products/images/, keep its filename without duplicating
            if src_path.resolve().parent == self.images_dir.resolve():
                copied_filenames.append(src_path.name)
                continue

            counter = 1
            while True:
                candidate = f"{product_id}.jpg" if (counter == 1 and ext == ".jpg") else f"{product_id}-{counter}{ext}"
                if counter == 1 and ext != ".jpg":
                    candidate = f"{product_id}{ext}"
                if candidate.lower() not in existing_files:
                    break
                counter += 1

            dest_path = self.images_dir / candidate
            shutil.copy2(src_path, dest_path)
            existing_files.add(candidate.lower())
            copied_filenames.append(candidate)

        return copied_filenames

    def get_image_usage_map(self) -> Dict[str, List[str]]:
        """Return mapping of image filename -> list of product IDs referencing it."""
        usage: Dict[str, List[str]] = {}
        for p in self.products:
            refs = set(p.get("images", []))
            if p.get("image"):
                refs.add(p["image"])
            for filename in refs:
                usage.setdefault(filename, []).append(p["id"])
        return usage

    def safe_delete_image_file(self, filename: str, ignoring_product_id: Optional[str] = None) -> Tuple[bool, str]:
        """Delete an image file ONLY if no other product references it."""
        if not self.images_dir:
            return False, "پوشه تصاویر تنظیم نشده است."
        usage = self.get_image_usage_map()
        referrers = [pid for pid in usage.get(filename, []) if pid != ignoring_product_id]
        if referrers:
            return False, f"تصویر {filename} در محصول دیگر ({', '.join(referrers)}) استفاده شده و حذف نشد."

        target = self.images_dir / filename
        if target.exists() and target.is_file():
            target.unlink()
            return True, f"فایل تصویر {filename} حذف شد."
        return True, "فایل تصویر روی دیسک وجود نداشت."

    def delete_product(self, product_id: str, delete_unused_images: bool = False) -> Tuple[bool, str]:
        target = next((p for p in self.products if p["id"] == product_id), None)
        if not target:
            return False, "محصول مورد نظر یافت نشد."

        associated_images = list(dict.fromkeys(([target.get("image", "")] + target.get("images", []))))
        associated_images = [img for img in associated_images if img]

        self.create_timestamped_backup(reason=f"delete_{product_id}")
        self.products = [p for p in self.products if p["id"] != product_id]
        ok, msg = self.save_products(create_backup=False)
        if not ok:
            return False, msg

        deleted_imgs = 0
        if delete_unused_images:
            for img in associated_images:
                removed, _ = self.safe_delete_image_file(img)
                if removed:
                    deleted_imgs += 1

        note = f" ({deleted_imgs} فایل تصویر بدون استفاده نیز حذف شد)" if delete_unused_images else ""
        return True, f"محصول «{target['name']}» با موفقیت حذف شد{note}."

    def audit_images(self) -> Tuple[List[Tuple[str, str]], List[str]]:
        """
        Return:
          - missing_refs: list of (product_id, missing_filename)
          - orphan_files: list of filenames inside products/images/ not used by any product
        """
        if not self.images_dir or not self.images_dir.exists():
            return [], []

        disk_files: Set[str] = {
            f.name for f in self.images_dir.iterdir()
            if f.is_file() and f.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS
        }
        usage = self.get_image_usage_map()

        missing_refs: List[Tuple[str, str]] = []
        for filename, pids in usage.items():
            if filename not in disk_files:
                for pid in pids:
                    missing_refs.append((pid, filename))

        orphan_files = sorted(list(disk_files - set(usage.keys())))
        return missing_refs, orphan_files

    # ---------------- Statistics ----------------

    def get_statistics(self) -> dict:
        total = len(self.products)
        active = sum(1 for p in self.products if p.get("is_active", True))
        inactive = total - active
        categories = sorted({p.get("category", "").strip() for p in self.products if p.get("category", "").strip()})
        return {
            "total": total,
            "active": active,
            "inactive": inactive,
            "categories_count": len(categories),
            "categories": categories,
        }

    # ---------------- Price History ----------------

    def _load_price_history(self) -> List[dict]:
        if not self.history_file.exists():
            return []
        try:
            data = json.loads(self.history_file.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def save_price_history(self) -> None:
        atomic_write_json(self.history_file, self.price_history)

    def append_price_history(self, entry: dict) -> None:
        self.price_history.append(entry)
        self.save_price_history()

    # ---------------- Backups & Restore ----------------

    def create_timestamped_backup(self, reason: str = "auto") -> Optional[Path]:
        if not self.json_path or not self.json_path.exists():
            return None
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_reason = re.sub(r"[^a-zA-Z0-9_-]+", "", reason)[:24] or "auto"
        backup_path = self.backups_dir / f"carpets_backup_{stamp}_{safe_reason}.json"
        shutil.copy2(self.json_path, backup_path)
        return backup_path

    def export_backup(self, destination_path: Path) -> Tuple[bool, str]:
        valid, errors = validate_catalog(self.products)
        if not valid:
            return False, "داده فعلی معتبر نیست:\n" + "\n".join(errors[:4])
        try:
            atomic_write_json(Path(destination_path), self.products)
            return True, f"نسخه پشتیبان با موفقیت ذخیره شد:\n{destination_path}"
        except Exception as exc:
            return False, f"خطا در خروجی گرفتن پشتیبان:\n{exc}"

    def validate_backup_file(self, backup_path: Path) -> Tuple[bool, str, Optional[List[dict]]]:
        try:
            data = json.loads(Path(backup_path).read_text(encoding="utf-8"))
        except Exception as exc:
            return False, f"فایل انتخاب‌شده JSON معتبر نیست:\n{exc}", None

        valid, errors = validate_catalog(data)
        if not valid:
            return False, "فایل پشتیبان ساختار صحیح ندارد:\n• " + "\n• ".join(errors[:5]), None
        return True, f"فایل معتبر است ({len(data)} محصول).", data

    def restore_from_backup(self, backup_path: Path) -> Tuple[bool, str]:
        ok, msg, data = self.validate_backup_file(backup_path)
        if not ok or data is None:
            return False, msg

        self.create_timestamped_backup(reason="pre_restore")
        self.products = data
        save_ok, save_msg = self.save_products(create_backup=False)
        if not save_ok:
            return False, save_msg
        return True, f"بازیابی با موفقیت انجام شد ({len(data)} محصول جایگزین گردید)."

    def list_local_backups(self) -> List[Path]:
        if not self.backups_dir.exists():
            return []
        files = [f for f in self.backups_dir.iterdir() if f.is_file() and f.suffix == ".json"]
        return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)
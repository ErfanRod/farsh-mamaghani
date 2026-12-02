from typing import Any, List, Tuple

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".svg"}


def validate_product_record(record: Any, index: int = 0) -> List[str]:
    """Validate a single carpet product dictionary and return a list of errors."""
    errors: List[str] = []
    prefix = f"ردیف {index + 1}"

    if not isinstance(record, dict):
        return [f"{prefix}: ساختار محصول باید یک شیء (Object) باشد."]

    pid = record.get("id")
    if not isinstance(pid, str) or not pid.strip():
        errors.append(f"{prefix}: شناسه محصول (id) نامعتبر یا خالی است.")

    name = record.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): نام محصول الزامی است.")

    price = record.get("price")
    if isinstance(price, bool) or not isinstance(price, int) or price < 0:
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): قیمت باید عدد صحیح غیرمنفی (تومان) باشد.")

    currency = record.get("currency", "TOMAN")
    if not isinstance(currency, str) or not currency.strip():
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): واحد پول نامعتبر است.")

    dimensions = record.get("dimensions", "")
    if not isinstance(dimensions, str):
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): ابعاد باید متن باشد.")

    description = record.get("description", "")
    if not isinstance(description, str):
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): توضیحات باید متن باشد.")

    category = record.get("category", "")
    if not isinstance(category, str) or not category.strip():
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): دسته‌بندی الزامی است.")

    is_active = record.get("is_active", True)
    if not isinstance(is_active, bool):
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): وضعیت فعال بودن (is_active) باید بولی باشد.")

    image = record.get("image", "")
    if not isinstance(image, str):
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): نام تصویر اصلی باید متن باشد.")

    images = record.get("images", [])
    if not isinstance(images, list) or any(not isinstance(x, str) for x in images):
        errors.append(f"{prefix} ({pid or 'بدون شناسه'}): لیست تصاویر (images) باید آرایه‌ای از نام فایل‌ها باشد.")

    return errors


def validate_catalog(data: Any) -> Tuple[bool, List[str]]:
    """Validate the full carpets.json catalog array."""
    if not isinstance(data, list):
        return False, ["ساختار اصلی فایل carpets.json باید یک آرایه (List) باشد."]

    errors: List[str] = []
    seen_ids = set()

    for idx, item in enumerate(data):
        item_errors = validate_product_record(item, idx)
        errors.extend(item_errors)
        if isinstance(item, dict) and isinstance(item.get("id"), str):
            pid = item["id"].strip()
            if pid in seen_ids:
                errors.append(f"شناسه تکراری یافت شد: {pid}")
            seen_ids.add(pid)

    return len(errors) == 0, errors
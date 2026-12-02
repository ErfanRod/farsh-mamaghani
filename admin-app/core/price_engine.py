from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Dict, List, Optional, Tuple
import uuid

from .rtl_helper import normalize_digits

# Documented Rounding Policy:
# All fractional Toman values resulting from multiplicative or percentage adjustments
# are rounded to the nearest whole Toman using ROUND_HALF_UP (0.5 rounds up).
ROUNDING_POLICY_NAME = "ROUND_HALF_UP (گرد کردن به نزدیک‌ترین تومان صحیح)"

MODE_MULTIPLIER = "multiplier"
MODE_FIXED = "fixed"
MODE_PERCENTAGE = "percentage"
MODE_INDIVIDUAL = "individual"

MODE_LABELS_FA = {
    MODE_MULTIPLIER: "تغییر ضریبی",
    MODE_FIXED: "افزایش/کاهش مبلغ ثابت",
    MODE_PERCENTAGE: "تغییر درصدی",
    MODE_INDIVIDUAL: "ویرایش تکی قیمت",
}


@dataclass
class PricePreviewRow:
    product_id: str
    product_name: str
    old_price: int
    new_price: int
    difference: int


@dataclass
class PriceAdjustmentPreview:
    mode: str
    raw_value: str
    rows: List[PricePreviewRow]
    total_old: int
    total_new: int
    total_difference: int


def parse_decimal_input(raw_value: str) -> Decimal:
    cleaned = normalize_digits(raw_value).replace(",", "").replace(" ", "")
    if not cleaned:
        raise ValueError("لطفاً مقدار عددی وارد کنید.")
    try:
        return Decimal(cleaned)
    except InvalidOperation as exc:
        raise ValueError("مقدار واردشده عدد معتبر نیست.") from exc


def calculate_new_price(old_price: int, mode: str, value: Decimal) -> int:
    """Compute new integer Toman price using Decimal with ROUND_HALF_UP."""
    old_dec = Decimal(int(old_price))

    if mode == MODE_MULTIPLIER:
        if value < Decimal("0"):
            raise ValueError("ضریب قیمت نمی‌تواند منفی باشد.")
        new_dec = (old_dec * value).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    elif mode == MODE_FIXED:
        if value != value.to_integral_value():
            raise ValueError("مبلغ ثابت باید عدد صحیح (به تومان) باشد.")
        new_dec = (old_dec + value).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    elif mode == MODE_PERCENTAGE:
        if value < Decimal("-100"):
            raise ValueError("کاهش درصدی نمی‌تواند بیشتر از ۱۰۰- درصد باشد.")
        factor = Decimal("1") + (value / Decimal("100"))
        new_dec = (old_dec * factor).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    else:
        raise ValueError(f"نوع تغییر قیمت نامعتبر است: {mode}")

    result = int(new_dec)
    if result < 0:
        raise ValueError("قیمت محاسبه‌شده منفی شد.")
    return result


def build_bulk_preview(
    products: List[dict],
    mode: str,
    raw_value: str,
    only_active: bool = False,
) -> PriceAdjustmentPreview:
    """Calculate a complete preview without mutating any product data."""
    if not products:
        raise ValueError("هیچ محصولی برای اعمال تغییر قیمت وجود ندارد.")

    dec_value = parse_decimal_input(raw_value)
    rows: List[PricePreviewRow] = []
    negative_conflicts: List[str] = []

    for product in products:
        if only_active and not product.get("is_active", True):
            continue
        old_price = int(product["price"])
        try:
            new_price = calculate_new_price(old_price, mode, dec_value)
        except ValueError as err:
            if "منفی" in str(err):
                negative_conflicts.append(product["name"])
                continue
            raise

        rows.append(
            PricePreviewRow(
                product_id=product["id"],
                product_name=product["name"],
                old_price=old_price,
                new_price=new_price,
                difference=new_price - old_price,
            )
        )

    if negative_conflicts:
        sample = "، ".join(negative_conflicts[:3])
        raise ValueError(
            f"اعمال این تغییر باعث منفی شدن قیمت در {len(negative_conflicts)} فرش می‌شود ({sample}). عملیات متوقف شد."
        )

    if not rows:
        raise ValueError("هیچ فرشی با فیلتر انتخاب‌شده یافت نشد.")

    total_old = sum(r.old_price for r in rows)
    total_new = sum(r.new_price for r in rows)

    return PriceAdjustmentPreview(
        mode=mode,
        raw_value=normalize_digits(raw_value).replace(",", ""),
        rows=rows,
        total_old=total_old,
        total_new=total_new,
        total_difference=total_new - total_old,
    )


def build_individual_preview(product: dict, raw_new_price: str) -> PriceAdjustmentPreview:
    """Create a single-product price change preview."""
    dec_value = parse_decimal_input(raw_new_price)
    if dec_value < Decimal("0") or dec_value != dec_value.to_integral_value():
        raise ValueError("قیمت جدید باید عدد صحیح غیرمنفی (به تومان) باشد.")

    old_price = int(product["price"])
    new_price = int(dec_value)
    row = PricePreviewRow(
        product_id=product["id"],
        product_name=product["name"],
        old_price=old_price,
        new_price=new_price,
        difference=new_price - old_price,
    )
    return PriceAdjustmentPreview(
        mode=MODE_INDIVIDUAL,
        raw_value=str(new_price),
        rows=[row],
        total_old=old_price,
        total_new=new_price,
        total_difference=new_price - old_price,
    )


def apply_preview_to_products(
    products: List[dict],
    preview: PriceAdjustmentPreview,
) -> dict:
    """Apply previewed prices to product records and build a history entry."""
    price_map: Dict[str, PricePreviewRow] = {r.product_id: r for r in preview.rows}
    previous_prices: Dict[str, int] = {}
    new_prices: Dict[str, int] = {}
    affected_ids: List[str] = []

    for product in products:
        pid = product["id"]
        if pid in price_map:
            row = price_map[pid]
            previous_prices[pid] = int(product["price"])
            product["price"] = row.new_price
            new_prices[pid] = row.new_price
            affected_ids.append(pid)

    return {
        "history_id": str(uuid.uuid4())[:8],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "adjustment_type": preview.mode,
        "adjustment_label": MODE_LABELS_FA.get(preview.mode, preview.mode),
        "adjustment_value": preview.raw_value,
        "affected_product_ids": affected_ids,
        "previous_prices": previous_prices,
        "new_prices": new_prices,
        "undone": False,
    }


def undo_last_adjustment(
    products: List[dict],
    history: List[dict],
) -> Tuple[Optional[dict], int, List[str]]:
    """
    Surgically restore exact previous prices for the most recent active history entry.
    Never overwrites unrelated product fields (name, description, images, dimensions, etc.).
    Returns (undone_entry, restored_count, missing_ids).
    """
    target_entry = None
    for entry in reversed(history):
        if not entry.get("undone", False):
            target_entry = entry
            break

    if target_entry is None:
        return None, 0, []

    prev_prices: Dict[str, int] = target_entry.get("previous_prices", {})
    product_lookup = {p["id"]: p for p in products}

    restored_count = 0
    missing_ids: List[str] = []

    for pid, old_price in prev_prices.items():
        if pid in product_lookup:
            product_lookup[pid]["price"] = int(old_price)
            restored_count += 1
        else:
            missing_ids.append(pid)

    target_entry["undone"] = True
    target_entry["undone_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return target_entry, restored_count, missing_ids
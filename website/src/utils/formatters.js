const PERSIAN_DIGITS = ['۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹'];

export function toPersianDigits(input) {
  return String(input ?? '').replace(/\d/g, (digit) => PERSIAN_DIGITS[Number(digit)]);
}

export function formatToman(price) {
  const numeric = Number(price);
  if (!Number.isFinite(numeric) || numeric < 0) {
    return 'تماس بگیرید';
  }
  const formatted = Math.round(numeric).toLocaleString('en-US');
  return `${toPersianDigits(formatted)} تومان`;
}

export function resolveCarpetImageUrl(filename) {
  if (!filename || typeof filename !== 'string') {
    return null;
  }
  const cleanName = filename.trim().replace(/^\/+/, '');
  if (!cleanName || cleanName.includes('..')) {
    return null;
  }
  const base = import.meta.env.BASE_URL || './';
  const normalizedBase = base.endsWith('/') ? base : `${base}/`;
  return `${normalizedBase}products/images/${encodeURIComponent(cleanName)}`;
}

export function normalizeProductImages(carpet) {
  const list = [];
  if (Array.isArray(carpet?.images)) {
    for (const img of carpet.images) {
      if (typeof img === 'string' && img.trim() && !list.includes(img.trim())) {
        list.push(img.trim());
      }
    }
  }
  if (typeof carpet?.image === 'string' && carpet.image.trim() && !list.includes(carpet.image.trim())) {
    list.unshift(carpet.image.trim());
  }
  return list;
}

export const FALLBACK_CARPET_SVG =
  'data:image/svg+xml;charset=UTF-8,' +
  encodeURIComponent(`
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 750">
      <rect width="600" height="750" fill="#F2E8D5"/>
      <rect x="28" y="28" width="544" height="694" fill="none" stroke="#C59B43" stroke-width="3"/>
      <rect x="48" y="48" width="504" height="654" fill="none" stroke="#7C1928" stroke-width="1.5" stroke-dasharray="6 6"/>
      <path d="M300 220 L380 340 L300 460 L220 340 Z" fill="none" stroke="#7C1928" stroke-width="2.5"/>
      <circle cx="300" cy="340" r="24" fill="#C59B43" fill-opacity="0.35"/>
      <text x="300" y="530" text-anchor="middle" fill="#5A1220" font-family="Tahoma, sans-serif" font-size="22">تصویر در دسترس نیست</text>
      <text x="300" y="566" text-anchor="middle" fill="#6B6257" font-family="Tahoma, sans-serif" font-size="16">گالری فرش ممقانی</text>
    </svg>
  `);
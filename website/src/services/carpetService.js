import { normalizeProductImages } from '../utils/formatters.js';

function isValidCarpetRecord(item) {
  if (!item || typeof item !== 'object') return false;
  if (typeof item.id !== 'string' || !item.id.trim()) return false;
  if (typeof item.name !== 'string' || !item.name.trim()) return false;
  if (typeof item.price !== 'number' || !Number.isFinite(item.price) || item.price < 0) return false;
  return true;
}

export async function fetchCarpets() {
  const base = import.meta.env.BASE_URL || './';
  const normalizedBase = base.endsWith('/') ? base : `${base}/`;
  // Cache-busting query string + no-store header prevents stale GitHub Pages JSON caching
  const url = `${normalizedBase}products/carpets.json?v=${Date.now()}`;

  const response = await fetch(url, {
    method: 'GET',
    cache: 'no-store',
    headers: {
      Accept: 'application/json',
    },
  });

  if (!response.ok) {
    throw new Error(`خطا در دریافت اطلاعات کاتالوگ (کد ${response.status})`);
  }

  let rawData;
  try {
    rawData = await response.json();
  } catch {
    throw new Error('ساختار فایل اطلاعات محصولات (carpets.json) معتبر نیست.');
  }

  if (!Array.isArray(rawData)) {
    throw new Error('فایل carpets.json باید شامل فهرست محصولات باشد.');
  }

  const seenIds = new Set();
  const validProducts = [];

  for (const item of rawData) {
    if (!isValidCarpetRecord(item)) continue;
    if (seenIds.has(item.id)) continue;
    seenIds.add(item.id);

    const isActive = item.is_active !== false;
    if (!isActive) continue;

    const images = normalizeProductImages(item);

    validProducts.push({
      id: item.id.trim(),
      name: item.name.trim(),
      image: images[0] || '',
      images,
      price: Math.round(item.price),
      currency: item.currency || 'TOMAN',
      dimensions: typeof item.dimensions === 'string' && item.dimensions.trim() ? item.dimensions.trim() : 'نامشخص',
      description: typeof item.description === 'string' ? item.description.trim() : '',
      category: typeof item.category === 'string' && item.category.trim() ? item.category.trim() : 'سایر طرح‌ها',
      is_active: true,
    });
  }

  return validProducts;
}
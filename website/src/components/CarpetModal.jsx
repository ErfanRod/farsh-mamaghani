import React, { useEffect, useState } from 'react';
import { X, ChevronRight, ChevronLeft, Ruler, Tag, Phone, MapPin } from 'lucide-react';
import {
  FALLBACK_CARPET_SVG,
  formatToman,
  resolveCarpetImageUrl,
  toPersianDigits,
} from '../utils/formatters.js';
import { STORE_INFO } from '../config/storeConfig.js';

export default function CarpetModal({ carpet, onClose }) {
  const imageList = carpet?.images?.length ? carpet.images : [''];
  const [activeIndex, setActiveIndex] = useState(0);
  const [brokenImages, setBrokenImages] = useState({});

  useEffect(() => {
    setActiveIndex(0);
    setBrokenImages({});
  }, [carpet?.id]);

  useEffect(() => {
    if (!carpet) return undefined;
    const handleKey = (e) => {
      if (e.key === 'Escape') onClose();
      if (e.key === 'ArrowLeft') {
        setActiveIndex((prev) => (prev + 1) % imageList.length);
      }
      if (e.key === 'ArrowRight') {
        setActiveIndex((prev) => (prev - 1 + imageList.length) % imageList.length);
      }
    };
    document.body.style.overflow = 'hidden';
    window.addEventListener('keydown', handleKey);
    return () => {
      document.body.style.overflow = '';
      window.removeEventListener('keydown', handleKey);
    };
  }, [carpet, imageList.length, onClose]);

  if (!carpet) return null;

  const getSafeSrc = (idx) => {
    if (brokenImages[idx]) return FALLBACK_CARPET_SVG;
    return resolveCarpetImageUrl(imageList[idx]) || FALLBACK_CARPET_SVG;
  };

  const primaryPhone = STORE_INFO.phones[0];

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-navy/80 p-3 backdrop-blur-sm sm:p-6"
      onClick={onClose}
      role="dialog"
      aria-modal="true"
      aria-labelledby="carpet-modal-title"
    >
      <div
        className="relative max-h-[92vh] w-full max-w-5xl overflow-y-auto rounded-3xl border border-gold/40 bg-ivory shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Close button */}
        <button
          type="button"
          onClick={onClose}
          className="absolute left-4 top-4 z-10 flex h-10 w-10 items-center justify-center rounded-full border border-gold/40 bg-ivory/95 text-navy shadow transition-colors hover:bg-burgundy hover:text-cream"
          aria-label="بستن پنجره"
        >
          <X className="h-5 w-5" />
        </button>

        <div className="grid gap-6 p-5 sm:p-8 lg:grid-cols-12">
          {/* Image viewer column */}
          <div className="lg:col-span-6">
            <div className="relative aspect-[4/5] overflow-hidden rounded-2xl border border-gold/30 bg-cream-warm">
              <img
                src={getSafeSrc(activeIndex)}
                alt={`${carpet.name} — تصویر ${toPersianDigits(activeIndex + 1)}`}
                onError={() =>
                  setBrokenImages((prev) => ({
                    ...prev,
                    [activeIndex]: true,
                  }))
                }
                className="h-full w-full object-contain bg-cream/70"
              />

              {imageList.length > 1 && (
                <>
                  <button
                    type="button"
                    onClick={() =>
                      setActiveIndex((prev) => (prev - 1 + imageList.length) % imageList.length)
                    }
                    className="absolute right-3 top-1/2 -translate-y-1/2 rounded-full border border-gold/50 bg-ivory/90 p-2 text-navy shadow hover:bg-burgundy hover:text-cream"
                    aria-label="تصویر قبلی"
                  >
                    <ChevronRight className="h-5 w-5" />
                  </button>
                  <button
                    type="button"
                    onClick={() => setActiveIndex((prev) => (prev + 1) % imageList.length)}
                    className="absolute left-3 top-1/2 -translate-y-1/2 rounded-full border border-gold/50 bg-ivory/90 p-2 text-navy shadow hover:bg-burgundy hover:text-cream"
                    aria-label="تصویر بعدی"
                  >
                    <ChevronLeft className="h-5 w-5" />
                  </button>
                  <span className="absolute bottom-3 left-1/2 -translate-x-1/2 rounded-full bg-navy/80 px-3 py-1 text-xs font-medium text-gold-light">
                    {toPersianDigits(activeIndex + 1)} / {toPersianDigits(imageList.length)}
                  </span>
                </>
              )}
            </div>

            {/* Thumbnails */}
            {imageList.length > 1 && (
              <div className="mt-3 flex gap-2.5 overflow-x-auto pb-1">
                {imageList.map((imgName, idx) => (
                  <button
                    key={`${imgName}-${idx}`}
                    type="button"
                    onClick={() => setActiveIndex(idx)}
                    className={`h-16 w-16 shrink-0 overflow-hidden rounded-xl border-2 transition-all ${
                      idx === activeIndex
                        ? 'border-burgundy ring-2 ring-gold/60'
                        : 'border-gold/25 opacity-70 hover:opacity-100'
                    }`}
                  >
                    <img
                      src={getSafeSrc(idx)}
                      alt={`نمای ${toPersianDigits(idx + 1)}`}
                      loading="lazy"
                      onError={() =>
                        setBrokenImages((prev) => ({
                          ...prev,
                          [idx]: true,
                        }))
                      }
                      className="h-full w-full object-cover"
                    />
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Information column */}
          <div className="flex flex-col lg:col-span-6">
            <div className="inline-flex w-fit items-center gap-1.5 rounded-full border border-gold/40 bg-cream px-3.5 py-1 text-xs font-semibold text-burgundy">
              <Tag className="h-3.5 w-3.5 text-gold-dark" />
              <span>طرح {carpet.category}</span>
            </div>

            <h2
              id="carpet-modal-title"
              className="mt-4 text-2xl font-extrabold leading-snug text-navy sm:text-3xl"
            >
              {carpet.name}
            </h2>

            <p className="mt-1.5 text-xs text-navy/50" dir="ltr">
              کد شناسه: {carpet.id}
            </p>

            {/* Price box */}
            <div className="mt-6 rounded-2xl border border-gold/40 bg-cream p-4">
              <span className="block text-xs font-medium text-navy/65">قیمت نمایشگاهی:</span>
              <span className="mt-1 block text-2xl font-extrabold text-burgundy">
                {formatToman(carpet.price)}
              </span>
            </div>

            {/* Specs */}
            <div className="mt-5 grid grid-cols-2 gap-3">
              <div className="rounded-xl border border-gold/25 bg-ivory p-3.5">
                <span className="flex items-center gap-1.5 text-[11px] text-navy/60">
                  <Ruler className="h-3.5 w-3.5 text-gold-dark" />
                  ابعاد فرش
                </span>
                <span className="mt-1 block text-sm font-bold text-navy">
                  {toPersianDigits(carpet.dimensions)}
                </span>
              </div>

              <div className="rounded-xl border border-gold/25 bg-ivory p-3.5">
                <span className="flex items-center gap-1.5 text-[11px] text-navy/60">
                  <Tag className="h-3.5 w-3.5 text-gold-dark" />
                  دسته‌بندی نقشه
                </span>
                <span className="mt-1 block text-sm font-bold text-navy">{carpet.category}</span>
              </div>
            </div>

            {/* Description */}
            <div className="mt-6">
              <h3 className="text-sm font-bold text-navy">معرفی و ویژگی‌های اثر</h3>
              <p className="mt-2 whitespace-pre-line text-sm leading-8 text-navy/80">
                {carpet.description || 'فرش دستباف اصیل ایرانی، موجود جهت بازدید حضوری در گالری فرش ممقانی.'}
              </p>
            </div>

            {/* Inquiry CTA (No cart/checkout) */}
            <div className="mt-auto pt-8">
              <div className="rounded-2xl border border-burgundy/20 bg-burgundy/5 p-4">
                <p className="text-xs leading-6 text-navy/80">
                  برای استعلام موجودی لحظه‌ای، دریافت اطلاعات بیشتر یا هماهنگی بازدید حضوری با گالری
                  تماس بگیرید:
                </p>
                <div className="mt-3 flex flex-wrap gap-3">
                  <a
                    href={`tel:${primaryPhone.tel}`}
                    className="inline-flex flex-1 items-center justify-center gap-2 rounded-xl bg-burgundy px-4 py-2.5 text-sm font-bold text-cream transition-colors hover:bg-burgundy-crimson"
                  >
                    <Phone className="h-4 w-4 text-gold-light" />
                    <span dir="ltr">{primaryPhone.display}</span>
                  </a>
                  <a
                    href="#contact"
                    onClick={onClose}
                    className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-gold/60 bg-ivory px-4 py-2.5 text-xs font-bold text-navy hover:bg-cream"
                  >
                    <MapPin className="h-4 w-4 text-burgundy" />
                    <span>نشانی گالری</span>
                  </a>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
import React, { useState } from 'react';
import { Maximize2, Images, Ruler } from 'lucide-react';
import {
  FALLBACK_CARPET_SVG,
  formatToman,
  resolveCarpetImageUrl,
  toPersianDigits,
} from '../utils/formatters.js';

export default function CarpetCard({ carpet, onSelect }) {
  const initialSrc = resolveCarpetImageUrl(carpet.image) || FALLBACK_CARPET_SVG;
  const [imgSrc, setImgSrc] = useState(initialSrc);

  return (
    <article
      onClick={() => onSelect(carpet)}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onSelect(carpet);
        }
      }}
      className="group flex cursor-pointer flex-col overflow-hidden rounded-2xl border border-gold/30 bg-ivory shadow-sm transition-all duration-300 hover:-translate-y-1.5 hover:border-gold hover:shadow-luxury focus:outline-none focus:ring-2 focus:ring-burgundy"
    >
      {/* Image Frame */}
      <div className="relative aspect-[4/5] w-full overflow-hidden bg-cream-warm">
        <img
          src={imgSrc}
          alt={carpet.name}
          loading="lazy"
          onError={() => setImgSrc(FALLBACK_CARPET_SVG)}
          className="h-full w-full object-cover transition-transform duration-700 ease-out group-hover:scale-105"
        />

        {/* Category badge */}
        <span className="absolute right-3 top-3 rounded-full border border-gold/50 bg-navy/85 px-3 py-1 text-[11px] font-semibold text-gold-light backdrop-blur-sm">
          {carpet.category}
        </span>

        {/* Multiple images badge */}
        {carpet.images.length > 1 && (
          <span className="absolute left-3 top-3 inline-flex items-center gap-1 rounded-full bg-ivory/90 px-2.5 py-1 text-[11px] font-semibold text-navy shadow-sm">
            <Images className="h-3 w-3 text-burgundy" />
            {toPersianDigits(carpet.images.length)}
          </span>
        )}

        {/* Hover overlay */}
        <div className="absolute inset-0 flex items-end justify-center bg-gradient-to-t from-navy/70 via-transparent to-transparent opacity-0 transition-opacity duration-300 group-hover:opacity-100">
          <span className="mb-4 inline-flex items-center gap-1.5 rounded-full border border-gold/70 bg-ivory/95 px-4 py-1.5 text-xs font-bold text-burgundy shadow">
            <Maximize2 className="h-3.5 w-3.5" />
            مشاهده جزئیات و تصاویر
          </span>
        </div>
      </div>

      {/* Card Body */}
      <div className="flex flex-1 flex-col p-5">
        <h3 className="line-clamp-2 text-base font-bold leading-7 text-navy transition-colors group-hover:text-burgundy">
          {carpet.name}
        </h3>

        <div className="mt-2 inline-flex items-center gap-1.5 text-xs font-medium text-navy/70">
          <Ruler className="h-3.5 w-3.5 text-gold-dark" />
          <span>ابعاد: {toPersianDigits(carpet.dimensions)}</span>
        </div>

        {carpet.description && (
          <p className="mt-3 line-clamp-2 text-xs leading-6 text-navy/70">
            {carpet.description}
          </p>
        )}

        <div className="mt-auto pt-4">
          <div className="gold-divider mb-3 opacity-60" />
          <div className="flex items-center justify-between">
            <span className="text-[11px] text-navy/60">قیمت:</span>
            <span className="text-base font-extrabold text-burgundy">
              {formatToman(carpet.price)}
            </span>
          </div>
        </div>
      </div>
    </article>
  );
}
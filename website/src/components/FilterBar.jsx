import React from 'react';
import { Search, SlidersHorizontal, X } from 'lucide-react';
import { toPersianDigits } from '../utils/formatters.js';

export default function FilterBar({
  searchQuery,
  onSearchChange,
  categories,
  selectedCategory,
  onCategoryChange,
  filteredCount,
  totalCount,
}) {
  return (
    <div className="rounded-2xl border border-gold/30 bg-ivory p-4 shadow-sm sm:p-5">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        {/* Search input */}
        <div className="relative flex-1 lg:max-w-md">
          <Search className="pointer-events-none absolute right-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-gold-dark" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="جستجو بر اساس نام فرش، طرح، ابعاد یا توضیحات..."
            className="w-full rounded-xl border border-gold/35 bg-cream/60 py-2.5 pl-9 pr-10 text-sm text-navy placeholder:text-navy/45 focus:border-burgundy focus:bg-ivory focus:outline-none focus:ring-2 focus:ring-burgundy/15"
          />
          {searchQuery && (
            <button
              type="button"
              onClick={() => onSearchChange('')}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-navy/45 hover:text-burgundy"
              aria-label="پاک کردن جستجو"
            >
              <X className="h-4 w-4" />
            </button>
          )}
        </div>

        {/* Result counter */}
        <div className="flex items-center gap-2 text-xs font-medium text-navy/70">
          <SlidersHorizontal className="h-4 w-4 text-gold-dark" />
          <span>
            نمایش{' '}
            <strong className="text-burgundy">{toPersianDigits(filteredCount)}</strong> از{' '}
            <strong>{toPersianDigits(totalCount)}</strong> تخته فرش
          </span>
        </div>
      </div>

      {/* Category chips */}
      <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-gold/15 pt-4">
        <button
          type="button"
          onClick={() => onCategoryChange('ALL')}
          className={`rounded-full px-4 py-1.5 text-xs font-semibold transition-all ${
            selectedCategory === 'ALL'
              ? 'bg-burgundy text-cream shadow-sm'
              : 'border border-gold/35 bg-cream/70 text-navy/80 hover:border-burgundy/40 hover:text-burgundy'
          }`}
        >
          همه طرح‌ها
        </button>

        {categories.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => onCategoryChange(cat)}
            className={`rounded-full px-4 py-1.5 text-xs font-semibold transition-all ${
              selectedCategory === cat
                ? 'bg-burgundy text-cream shadow-sm'
                : 'border border-gold/35 bg-cream/70 text-navy/80 hover:border-burgundy/40 hover:text-burgundy'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>
    </div>
  );
}
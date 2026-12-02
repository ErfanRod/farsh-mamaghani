import React from 'react';
import { ArrowDownLeft, Sparkles } from 'lucide-react';
import { STORE_INFO } from '../config/storeConfig.js';
import { toPersianDigits } from '../utils/formatters.js';

export default function Hero({ totalCount }) {
  return (
    <section id="top" className="persian-pattern-bg relative overflow-hidden text-cream">
      {/* Decorative antique gold corner frames */}
      <div className="pointer-events-none absolute inset-4 rounded-2xl border border-gold/25 sm:inset-6" />
      <div className="pointer-events-none absolute inset-6 rounded-xl border border-gold/10 sm:inset-8" />

      <div className="relative mx-auto max-w-7xl px-6 py-20 sm:py-28 lg:px-8 lg:py-32">
        <div className="mx-auto max-w-3xl text-center">
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-gold/40 bg-burgundy/60 px-4 py-1.5 text-xs font-medium text-gold-light backdrop-blur-sm">
            <Sparkles className="h-3.5 w-3.5" />
            <span>نمایشگاه دائمی فرش‌های دستباف نفیس ایرانی</span>
          </div>

          <h1 className="text-4xl font-extrabold leading-tight tracking-tight text-ivory sm:text-5xl lg:text-6xl">
            {STORE_INFO.name}
          </h1>

          <p className="mt-4 text-lg font-medium text-gold-light sm:text-xl">
            {STORE_INFO.tagline}
          </p>

          <div className="gold-divider mx-auto my-7 w-48" />

          <p className="mx-auto max-w-2xl text-sm leading-8 text-cream/85 sm:text-base">
            هر تخته فرش دستباف، روایتی زنده از صبر، ذوق و مهارت بافندگان سرزمین ایران است. در گالری{' '}
            <strong className="mx-1 text-gold-light">{STORE_INFO.name}</strong>{' '}
            مجموعه‌ای گزیده از فرش‌های اصیل با رنگرزی طبیعی، الیاف مرغوب و نقش‌مایه‌های ماندگار گردآوری
            شده تا شکوه هنر ایرانی را به خانه شما بیاورد.
          </p>

          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <a
              href="#collection"
              className="inline-flex items-center gap-2.5 rounded-full bg-gold px-7 py-3.5 text-sm font-bold text-navy shadow-gold transition-all duration-300 hover:bg-gold-light hover:-translate-y-0.5"
            >
              <span>مشاهده کلکسیون فرش‌ها</span>
              <ArrowDownLeft className="h-4 w-4" />
            </a>

            <a
              href="#contact"
              className="inline-flex items-center gap-2 rounded-full border border-gold/50 bg-navy/40 px-6 py-3.5 text-sm font-medium text-cream transition-all hover:border-gold hover:bg-burgundy/60"
            >
              <span>مشاوره و بازدید حضوری</span>
            </a>
          </div>

          {totalCount > 0 && (
            <p className="mt-8 text-xs text-cream/70">
              هم‌اکنون{' '}
              <span className="font-bold text-gold-light">{toPersianDigits(totalCount)}</span> اثر
              دستباف اصیل در نمایشگاه آنلاین آماده بازدید است.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
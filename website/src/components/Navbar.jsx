import React, { useState } from 'react';
import { Menu, X, Phone } from 'lucide-react';
import { STORE_INFO } from '../config/storeConfig.js';

export default function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);

  const navLinks = [
    { href: '#top', label: 'خانه' },
    { href: '#collection', label: 'کلکسیون فرش‌ها' },
    { href: '#heritage', label: 'اصالت و هنر بافت' },
    { href: '#contact', label: 'تماس با فروشگاه' },
  ];

  const primaryPhone = STORE_INFO.phones[0];

  return (
    <header className="sticky top-0 z-40 border-b border-gold/25 bg-ivory/95 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        {/* Brand mark */}
        <a href="#top" className="flex items-center gap-3 group">
          <div className="flex h-11 w-11 items-center justify-center rounded-full border border-gold/60 bg-burgundy text-gold shadow-sm transition-transform duration-300 group-hover:scale-105">
            <svg viewBox="0 0 36 36" className="h-6 w-6" fill="none" aria-hidden="true">
              <path d="M18 3 L31 18 L18 33 L5 18 Z" stroke="currentColor" strokeWidth="1.8" />
              <path d="M18 9 L25 18 L18 27 L11 18 Z" fill="currentColor" fillOpacity="0.25" stroke="currentColor" strokeWidth="1.2" />
              <circle cx="18" cy="18" r="2.5" fill="currentColor" />
            </svg>
          </div>
          <div>
            <span className="block text-xl font-extrabold tracking-tight text-burgundy">
              {STORE_INFO.name}
            </span>
            <span className="block text-[11px] font-medium text-gold-dark">
              {STORE_INFO.subtitle}
            </span>
          </div>
        </a>

        {/* Desktop navigation */}
        <nav className="hidden items-center gap-8 md:flex" aria-label="منوی اصلی">
          {navLinks.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className="text-sm font-medium text-navy/85 transition-colors hover:text-burgundy"
            >
              {link.label}
            </a>
          ))}
        </nav>

        {/* Direct phone CTA */}
        <div className="hidden items-center gap-3 md:flex">
          <a
            href={`tel:${primaryPhone.tel}`}
            className="inline-flex items-center gap-2 rounded-full border border-gold/60 bg-burgundy px-4 py-2 text-xs font-semibold text-cream shadow-sm transition-all hover:bg-burgundy-crimson hover:shadow-gold"
          >
            <Phone className="h-3.5 w-3.5 text-gold-light" />
            <span dir="ltr">{primaryPhone.display}</span>
          </a>
        </div>

        {/* Mobile menu button */}
        <button
          type="button"
          onClick={() => setMenuOpen((prev) => !prev)}
          className="inline-flex items-center justify-center rounded-lg border border-gold/40 p-2 text-burgundy md:hidden"
          aria-label="باز کردن منو"
        >
          {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {/* Mobile drawer */}
      {menuOpen && (
        <div className="border-t border-gold/20 bg-cream px-4 py-4 md:hidden">
          <nav className="flex flex-col gap-3">
            {navLinks.map((link) => (
              <a
                key={link.href}
                href={link.href}
                onClick={() => setMenuOpen(false)}
                className="rounded-lg px-3 py-2 text-sm font-medium text-navy hover:bg-ivory hover:text-burgundy"
              >
                {link.label}
              </a>
            ))}
            <a
              href={`tel:${primaryPhone.tel}`}
              className="mt-2 inline-flex items-center justify-center gap-2 rounded-xl bg-burgundy px-4 py-2.5 text-sm font-semibold text-cream"
            >
              <Phone className="h-4 w-4 text-gold-light" />
              <span dir="ltr">{primaryPhone.display}</span>
            </a>
          </nav>
        </div>
      )}
    </header>
  );
}
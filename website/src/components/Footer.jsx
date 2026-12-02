import React from 'react';
import { Phone, MapPin, Clock, Instagram, Send, MessageCircle } from 'lucide-react';
import { STORE_INFO } from '../config/storeConfig.js';
import { toPersianDigits } from '../utils/formatters.js';

export default function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer id="contact" className="persian-pattern-bg border-t-4 border-gold text-cream">
      <div className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <div className="grid gap-10 md:grid-cols-3">
          {/* Store identity */}
          <div>
            <h2 className="text-2xl font-extrabold text-gold-light">{STORE_INFO.name}</h2>
            <p className="mt-2 text-xs font-medium text-cream/75">{STORE_INFO.subtitle}</p>
            <p className="mt-4 text-sm leading-7 text-cream/80">
              نمایشگاه تخصصی عرضه فرش‌های دستباف اصیل ایرانی. تمامی آثار ارائه‌شده به صورت مستقیم و
              با تضمین اصالت بافت جهت بازدید حضوری در فروشگاه موجود هستند.
            </p>
          </div>

          {/* Contact details */}
          <div>
            <h3 className="text-base font-bold text-gold-light">اطلاعات تماس و نشانی</h3>
            <ul className="mt-4 space-y-3.5 text-sm text-cream/85">
              {STORE_INFO.phones.map((phone) => (
                <li key={phone.tel} className="flex items-start gap-2.5">
                  <Phone className="mt-1 h-4 w-4 shrink-0 text-gold" />
                  <div>
                    <span className="block text-[11px] text-cream/65">{phone.label}</span>
                    <a
                      href={`tel:${phone.tel}`}
                      dir="ltr"
                      className="font-semibold text-ivory transition-colors hover:text-gold-light"
                    >
                      {phone.display}
                    </a>
                  </div>
                </li>
              ))}
              <li className="flex items-start gap-2.5">
                <MapPin className="mt-1 h-4 w-4 shrink-0 text-gold" />
                <span className="leading-6">{STORE_INFO.address}</span>
              </li>
              <li className="flex items-start gap-2.5">
                <Clock className="mt-1 h-4 w-4 shrink-0 text-gold" />
                <span>{STORE_INFO.workingHours}</span>
              </li>
            </ul>
          </div>

          {/* Social links */}
          <div>
            <h3 className="text-base font-bold text-gold-light">شبکه‌های اجتماعی</h3>
            <p className="mt-3 text-xs leading-6 text-cream/75">
              برای مشاهده تازه‌ترین فرش‌های اضافه‌شده به کلکسیون و ارتباط سریع با ما در شبکه‌های
              اجتماعی همراه باشید:
            </p>
            <div className="mt-5 flex flex-wrap gap-3">
              <a
                href={STORE_INFO.socials.instagram}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-xl border border-gold/40 bg-navy/50 px-4 py-2.5 text-xs font-semibold text-cream transition-all hover:border-gold hover:bg-burgundy"
              >
                <Instagram className="h-4 w-4 text-gold-light" />
                <span>اینستاگرام</span>
              </a>
              <a
                href={STORE_INFO.socials.telegram}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-xl border border-gold/40 bg-navy/50 px-4 py-2.5 text-xs font-semibold text-cream transition-all hover:border-gold hover:bg-burgundy"
              >
                <Send className="h-4 w-4 text-gold-light" />
                <span>تلگرام</span>
              </a>
              <a
                href={STORE_INFO.socials.whatsapp}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-xl border border-gold/40 bg-navy/50 px-4 py-2.5 text-xs font-semibold text-cream transition-all hover:border-gold hover:bg-burgundy"
              >
                <MessageCircle className="h-4 w-4 text-gold-light" />
                <span>واتساپ</span>
              </a>
            </div>
          </div>
        </div>

        <div className="gold-divider my-8 opacity-40" />

        <div className="flex flex-col items-center justify-between gap-2 text-xs text-cream/65 sm:flex-row">
          <p>
            © {toPersianDigits(currentYear)} {STORE_INFO.name} — تمامی حقوق محفوظ است.
          </p>
          <p>ساخته‌شده با احترام به هنر اصیل فرش‌بافی ایران</p>
        </div>
      </div>
    </footer>
  );
}
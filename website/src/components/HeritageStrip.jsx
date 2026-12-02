import React from 'react';
import { Award, Palette, ShieldCheck } from 'lucide-react';

const PILLARS = [
  {
    icon: Award,
    title: 'اصالت صددرصد دستباف',
    text: 'تمامی فرش‌ها با گره دستی استادکاران ایرانی بافته شده و دارای هویت هنری و اصالت تضمینی هستند.',
  },
  {
    icon: Palette,
    title: 'رنگرزی اصیل و الیاف طبیعی',
    text: 'بهره‌گیری از پشم دست‌ریس، کرک و ابریشم طبیعی با رنگ‌های برگرفته از روناس، نیل، پوست گردو و اسپرک.',
  },
  {
    icon: ShieldCheck,
    title: 'مشاوره تخصصی انتخاب فرش',
    text: 'برای انتخاب بهترین طرح و ابعاد متناسب با فضای منزل، پاسخگویی و بازدید حضوری در گالری فراهم است.',
  },
];

export default function HeritageStrip() {
  return (
    <section id="heritage" className="border-y border-gold/25 bg-cream py-12">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid gap-6 md:grid-cols-3">
          {PILLARS.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.title}
                className="flex items-start gap-4 rounded-2xl border border-gold/20 bg-ivory/90 p-5 shadow-sm"
              >
                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-burgundy/10 text-burgundy">
                  <Icon className="h-5 w-5" />
                </div>
                <div>
                  <h2 className="text-base font-bold text-navy">{item.title}</h2>
                  <p className="mt-1.5 text-xs leading-6 text-navy/75">{item.text}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
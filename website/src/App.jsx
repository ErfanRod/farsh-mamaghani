import React, { useEffect, useMemo, useState } from 'react';
import { AlertTriangle, RefreshCw, Sparkles, SearchX } from 'lucide-react';
import Navbar from './components/Navbar.jsx';
import Hero from './components/Hero.jsx';
import HeritageStrip from './components/HeritageStrip.jsx';
import FilterBar from './components/FilterBar.jsx';
import CarpetCard from './components/CarpetCard.jsx';
import CarpetModal from './components/CarpetModal.jsx';
import Footer from './components/Footer.jsx';
import { fetchCarpets } from './services/carpetService.js';

export default function App() {
  const [carpets, setCarpets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [activeCarpet, setActiveCarpet] = useState(null);

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const items = await fetchCarpets();
      setCarpets(items);
    } catch (err) {
      setError(err?.message || 'خطا در بارگذاری اطلاعات محصولات.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const categories = useMemo(() => {
    const unique = new Set(carpets.map((item) => item.category).filter(Boolean));
    return Array.from(unique).sort((a, b) => a.localeCompare(b, 'fa'));
  }, [carpets]);

  const filteredCarpets = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return carpets.filter((carpet) => {
      const matchesCategory =
        selectedCategory === 'ALL' || carpet.category === selectedCategory;
      if (!matchesCategory) return false;
      if (!q) return true;
      return (
        carpet.name.toLowerCase().includes(q) ||
        carpet.category.toLowerCase().includes(q) ||
        carpet.dimensions.toLowerCase().includes(q) ||
        carpet.description.toLowerCase().includes(q) ||
        carpet.id.toLowerCase().includes(q)
      );
    });
  }, [carpets, searchQuery, selectedCategory]);

  return (
    <div className="flex min-h-screen flex-col bg-ivory">
      <Navbar />

      <main className="flex-1">
        <Hero totalCount={carpets.length} />
        <HeritageStrip />

        {/* Collection Gallery */}
        <section id="collection" className="cream-ornament-bg py-16 sm:py-20">
          <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
            <div className="mx-auto mb-10 max-w-2xl text-center">
              <div className="inline-flex items-center gap-1.5 text-xs font-bold text-gold-dark">
                <Sparkles className="h-4 w-4" />
                <span>نمایشگاه آنلاین</span>
              </div>
              <h2 className="mt-2 text-3xl font-extrabold text-burgundy sm:text-4xl">
                کلکسیون فرش‌های دستباف
              </h2>
              <p className="mt-3 text-sm leading-7 text-navy/75">
                برای مشاهده تصاویر بیشتر، ابعاد دقیق و توضیحات کامل هر اثر، روی کارت فرش کلیک کنید.
              </p>
              <div className="gold-divider mx-auto mt-5 w-36" />
            </div>

            {!loading && !error && carpets.length > 0 && (
              <div className="mb-8">
                <FilterBar
                  searchQuery={searchQuery}
                  onSearchChange={setSearchQuery}
                  categories={categories}
                  selectedCategory={selectedCategory}
                  onCategoryChange={setSelectedCategory}
                  filteredCount={filteredCarpets.length}
                  totalCount={carpets.length}
                />
              </div>
            )}

            {/* Loading State */}
            {loading && (
              <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                {[1, 2, 3, 4, 5, 6].map((n) => (
                  <div
                    key={n}
                    className="animate-pulse overflow-hidden rounded-2xl border border-gold/20 bg-ivory"
                  >
                    <div className="aspect-[4/5] bg-cream-warm" />
                    <div className="space-y-3 p-5">
                      <div className="h-4 w-3/4 rounded bg-cream-warm" />
                      <div className="h-3 w-1/2 rounded bg-cream-warm" />
                      <div className="h-5 w-2/3 rounded bg-cream-warm" />
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Error State */}
            {!loading && error && (
              <div className="mx-auto max-w-lg rounded-2xl border border-burgundy/30 bg-ivory p-8 text-center shadow-sm">
                <AlertTriangle className="mx-auto h-10 w-10 text-burgundy" />
                <h3 className="mt-4 text-lg font-bold text-navy">خطا در دریافت اطلاعات کلکسیون</h3>
                <p className="mt-2 text-sm text-navy/70">{error}</p>
                <button
                  type="button"
                  onClick={loadData}
                  className="mt-5 inline-flex items-center gap-2 rounded-xl bg-burgundy px-5 py-2.5 text-xs font-bold text-cream hover:bg-burgundy-crimson"
                >
                  <RefreshCw className="h-4 w-4" />
                  <span>تلاش مجدد</span>
                </button>
              </div>
            )}

            {/* Empty Catalog State */}
            {!loading && !error && carpets.length === 0 && (
              <div className="mx-auto max-w-lg rounded-2xl border border-gold/30 bg-ivory p-10 text-center">
                <h3 className="text-lg font-bold text-navy">کلکسیون در حال به‌روزرسانی است</h3>
                <p className="mt-2 text-sm text-navy/70">
                  در حال حاضر فرشی برای نمایش ثبت نشده است. لطفاً به‌زودی مجدداً سر بزنید یا با
                  فروشگاه تماس بگیرید.
                </p>
              </div>
            )}

            {/* Empty Search/Filter State */}
            {!loading && !error && carpets.length > 0 && filteredCarpets.length === 0 && (
              <div className="mx-auto max-w-lg rounded-2xl border border-gold/30 bg-ivory p-10 text-center">
                <SearchX className="mx-auto h-10 w-10 text-gold-dark" />
                <h3 className="mt-3 text-base font-bold text-navy">فرشی با این مشخصات یافت نشد</h3>
                <p className="mt-1.5 text-xs text-navy/70">
                  عبارت جستجو را تغییر دهید یا فیلتر دسته‌بندی را روی «همه طرح‌ها» قرار دهید.
                </p>
                <button
                  type="button"
                  onClick={() => {
                    setSearchQuery('');
                    setSelectedCategory('ALL');
                  }}
                  className="mt-4 rounded-full border border-burgundy px-5 py-2 text-xs font-bold text-burgundy hover:bg-burgundy hover:text-cream"
                >
                  نمایش همه فرش‌ها
                </button>
              </div>
            )}

            {/* Product Grid */}
            {!loading && !error && filteredCarpets.length > 0 && (
              <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                {filteredCarpets.map((carpet) => (
                  <CarpetCard key={carpet.id} carpet={carpet} onSelect={setActiveCarpet} />
                ))}
              </div>
            )}
          </div>
        </section>
      </main>

      <Footer />

      <CarpetModal carpet={activeCarpet} onClose={() => setActiveCarpet(null)} />
    </div>
  );
}
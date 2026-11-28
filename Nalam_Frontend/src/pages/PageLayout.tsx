import React from 'react';
import { HeartPulse } from 'lucide-react';
import { LanguageToggle } from '../components/LanguageToggle/LanguageToggle';
import { NalamLogo } from '../components/common/NalamLogo';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

const LEGAL_LINKS = [
  { href: '/about', en: 'About', ta: 'எங்களைப் பற்றி' },
  { href: '/disclaimer', en: 'Disclaimer', ta: 'மறுப்புரை' },
  { href: '/privacy', en: 'Privacy', ta: 'தனியுரிமை' },
  { href: '/terms', en: 'Terms', ta: 'விதிமுறைகள்' },
  { href: '/credits', en: 'Credits & sources', ta: 'ஆதாரங்கள்' },
  { href: '/limits', en: 'Usage limits', ta: 'பயன்பாட்டு வரம்புகள்' },
  { href: '/contact', en: 'Contact', ta: 'தொடர்பு' },
];

interface PageLayoutProps {
  children: React.ReactNode;
  banner?: React.ReactNode;
}

export const PageLayout: React.FC<PageLayoutProps> = ({ children, banner }) => {
  const { language } = useLanguage();

  return (
    <div className="flex min-h-dvh flex-col bg-[#F8FAFC] text-[#172554]">
      <a href="#main-content" className="sr-only z-50 rounded-lg bg-white p-3 text-[#172554] focus:not-sr-only focus:fixed focus:left-3 focus:top-3">
        {pageText(language, 'Skip to content', 'உள்ளடக்கத்திற்குச் செல்லவும்')}
      </a>
      <header className="border-b border-[#E2E8F0] bg-white">
        <div className="mx-auto flex min-h-16 w-full max-w-6xl items-center justify-between gap-3 px-4 py-2 sm:px-6">
          <a href="/" className="inline-flex min-h-11 items-center gap-2.5 rounded-lg pr-2 text-[#172554] hover:text-[#0F9D8A]">
            <NalamLogo size="md" />
            <span className="sr-only">Nalam AI</span>
          </a>
          <LanguageToggle />
        </div>
      </header>

      <main id="main-content" className="mx-auto flex w-full max-w-6xl flex-1 flex-col px-4 py-5 sm:px-6 sm:py-8">
        {banner}
        {children}
      </main>

      <footer className="mt-8 border-t border-[#E2E8F0] bg-white">
        <div className="mx-auto flex w-full max-w-6xl flex-col gap-3 px-4 py-4 sm:px-6">
          <nav aria-label={pageText(language, 'Information and legal pages', 'தகவல் மற்றும் சட்டப் பக்கங்கள்')} className="flex flex-wrap gap-x-4 gap-y-1">
            {LEGAL_LINKS.map((link) => (
              <a key={link.href} href={link.href} className="min-h-11 inline-flex items-center text-xs font-medium text-[#475569] underline-offset-4 hover:text-[#0F9D8A] hover:underline">
                {pageText(language, link.en, link.ta)}
              </a>
            ))}
          </nav>
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#64748B]">
            <span>{pageText(language, '© Nalam AI · Public health information', '© நலம் AI · பொது சுகாதாரத் தகவல்')}</span>
            <a href="tel:108" className="inline-flex min-h-11 items-center gap-1 font-semibold text-[#991B1B] hover:underline">
              <HeartPulse className="h-4 w-4" aria-hidden="true" />
              {pageText(language, 'Emergency: 108', 'அவசரம்: 108')}
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
};

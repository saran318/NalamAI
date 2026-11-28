import React from 'react';
import { Menu, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../../i18n/useTranslation';
import { LanguageToggle } from '../LanguageToggle/LanguageToggle';
import { AnimatedText } from '../common/AnimatedText';
import { NalamLogo } from '../common/NalamLogo';

interface HeaderProps {
  isSidebarOpen?: boolean;
  onToggleSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  isSidebarOpen = true,
  onToggleSidebar,
}) => {
  const { t } = useLanguage();

  return (
    <header
      id="nalam-main-header"
      className="sticky top-0 z-40 w-full bg-white border-b border-[#E2E8F0]"
    >
      <div className="flex h-16 w-full items-center justify-between gap-2 px-2.5 sm:gap-4 sm:px-4 lg:px-6">
        {/* Left: Sidebar Toggle + Brand identity */}
        <div className="flex min-w-0 shrink-0 items-center gap-1.5 sm:gap-2.5">
          {onToggleSidebar && (
            <button
              type="button"
              id="sidebar-toggle-btn"
              onClick={onToggleSidebar}
              aria-label={isSidebarOpen ? 'Close sidebar' : 'Open sidebar'}
              aria-expanded={isSidebarOpen}
              className="flex min-h-11 min-w-11 items-center justify-center rounded-xl text-[#475569] transition-colors hover:bg-[#F1F5F9] hover:text-[#0F172A] cursor-pointer"
            >
              <Menu className="w-5 h-5" aria-hidden="true" />
            </button>
          )}

          <div
            id="header-brand-container"
          onClick={() => {
            const discoveryArea = document.getElementById('nalam-discovery-area');
            if (discoveryArea) {
              discoveryArea.scrollTo({ top: 0, behavior: 'smooth' });
            }
            window.scrollTo({ top: 0, behavior: 'smooth' });
          }}
          className="flex min-w-0 items-center gap-2 sm:gap-3 shrink-0 cursor-pointer select-none"
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === 'Enter' || e.key === ' ') {
              e.preventDefault();
              const discoveryArea = document.getElementById('nalam-discovery-area');
              if (discoveryArea) {
                discoveryArea.scrollTo({ top: 0, behavior: 'smooth' });
              }
              window.scrollTo({ top: 0, behavior: 'smooth' });
            }
          }}
          aria-label="Nalam AI Home"
        >
          <NalamLogo id="nalam-brand-logo" size="md" />

          <div className="flex min-w-0 flex-col">
            <span className="sr-only">Nalam AI</span>
            <p className="hidden text-xs font-normal leading-tight text-[#64748B] sm:block">
              <AnimatedText as="span">{t.app.tagline}</AnimatedText>
            </p>
          </div>
          </div>
        </div>

        {/* Center AI Health Assistant Badge */}
        <div className="hidden md:flex items-center gap-2.5 px-3.5 py-1.5 rounded-xl bg-white border border-[#E2E8F0] shadow-2xs">
          <div className="w-6 h-6 rounded-lg bg-[#E8F7F3] flex items-center justify-center text-[#0F9D8A]">
            <ShieldCheck className="w-4 h-4 text-[#0F9D8A]" />
          </div>
          <div className="flex flex-col text-left">
            <span className="text-xs font-semibold text-[#0F172A] leading-tight">
              <AnimatedText as="span">{t.header.aiAssistantBadge}</AnimatedText>
            </span>
            <span className="text-[10px] text-[#64748B] leading-none mt-0.5">
              <AnimatedText as="span">{t.header.trustedSafePrivate}</AnimatedText>
            </span>
          </div>
        </div>

        {/* Right action area: Language Toggle */}
        <div className="flex shrink-0 items-center gap-1.5 sm:gap-2.5 [&_button]:min-h-11 [&_button]:min-w-11 [&_button]:px-2 [&_button]:py-2">
          <LanguageToggle />
        </div>
      </div>
    </header>
  );
};



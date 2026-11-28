import React from 'react';
import { motion } from 'motion/react';
import {
  Home,
  MessageSquare,
  BookOpen,
  Bookmark,
  AlertCircle,
  Info,
  ShieldCheck,
} from 'lucide-react';
import { useLanguage } from '../../i18n/useTranslation';
import { AnimatedText } from '../common/AnimatedText';
import { NalamLogo } from '../common/NalamLogo';
import { usePrefersReducedMotion } from '../../hooks/usePrefersReducedMotion';

export type SidebarNavItem = 'home' | 'new-chat' | 'topics' | 'saved' | 'disclaimer' | 'about';

interface SidebarProps {
  activeItem?: SidebarNavItem;
  onSelectNav?: (item: SidebarNavItem) => void;
  onNewChat?: () => void;
  onScrollToSection?: (sectionId: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeItem = 'home',
  onSelectNav,
  onNewChat,
  onScrollToSection,
}) => {
  const { t, language } = useLanguage();
  const prefersReducedMotion = usePrefersReducedMotion();

  const navItems: Array<{
    id: SidebarNavItem;
    label: string;
    icon: React.ComponentType<{ className?: string }>;
    action: () => void;
  }> = [
    {
      id: 'home',
      label: t.sidebar.home,
      icon: Home,
      action: () => {
        onSelectNav?.('home');
        onScrollToSection?.('nalam-hero-section');
      },
    },
    {
      id: 'new-chat',
      label: t.sidebar.newChat,
      icon: MessageSquare,
      action: () => {
        onSelectNav?.('new-chat');
        onNewChat?.();
      },
    },
    {
      id: 'topics',
      label: t.sidebar.healthTopics,
      icon: BookOpen,
      action: () => {
        onSelectNav?.('topics');
        onScrollToSection?.('nalam-health-topics-section');
      },
    },
    {
      id: 'saved',
      label: t.sidebar.savedQuestions,
      icon: Bookmark,
      action: () => {
        onSelectNav?.('saved');
        onScrollToSection?.('nalam-saved-questions-section');
      },
    },
    {
      id: 'disclaimer',
      label: t.sidebar.disclaimer,
      icon: AlertCircle,
      action: () => {
        onSelectNav?.('disclaimer');
        onScrollToSection?.('nalam-disclaimer-section');
      },
    },
    {
      id: 'about',
      label: t.sidebar.about,
      icon: Info,
      action: () => {
        onSelectNav?.('about');
        onScrollToSection?.('nalam-about-section');
      },
    },
  ];

  return (
    <aside
      id="nalam-sidebar-navigation"
      aria-label={t.sidebar.mainSidebarAriaLabel}
      className="flex h-full w-full shrink-0 flex-col justify-between overflow-y-auto p-2 md:w-44 lg:w-52 xl:w-56"
    >
      {/* Primary Navigation Menu */}
      <div className="space-y-2 pt-1">
        <div className="px-2 pb-1">
          <NalamLogo size="sm" id="sidebar-nalam-logo" />
        </div>
        <nav className="space-y-1.5" aria-label={t.sidebar.navItemsAriaLabel}>
        {navItems.map((item) => {
          const Icon = item.icon;
          const isSelected = activeItem === item.id;

          return (
            <motion.button
              key={item.id}
              type="button"
              id={`sidebar-nav-item-${item.id}`}
              title={item.label}
              onClick={item.action}
              whileHover={!prefersReducedMotion ? { x: 2 } : {}}
              whileTap={!prefersReducedMotion ? { scale: 0.98 } : {}}
              className={`flex min-h-11 w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-left text-xs font-semibold transition-all duration-150 cursor-pointer ${
                isSelected
                  ? 'bg-[#E8F7F3] text-[#0F9D8A]'
                  : 'text-[#475569] hover:bg-[#F8FAFC] hover:text-[#0F172A]'
              }`}
            >
              <Icon
                className={`w-4 h-4 shrink-0 transition-colors ${
                  isSelected ? 'text-[#0F9D8A]' : 'text-[#64748B]'
                }`}
              />
              <span className="min-w-0 flex-1 break-words leading-normal">
                <AnimatedText as="span">{item.label}</AnimatedText>
              </span>
            </motion.button>
          );
        })}
        </nav>
      </div>

      {/* Bottom Section: Verified Health Info Card + Copyright */}
      <div className="pt-4 space-y-4">
        <details className="group rounded-xl border border-[#E2E8F0] bg-white px-3">
          <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-2 text-xs font-semibold text-[#475569] marker:hidden">
            <span>{language === 'ta' ? 'தகவல் மற்றும் சட்டம்' : 'Info & Legal'}</span>
            <span aria-hidden="true" className="text-[#0F9D8A] transition-transform group-open:rotate-180">⌄</span>
          </summary>
          <nav
            aria-label={language === 'ta' ? 'தகவல் மற்றும் சட்ட இணைப்புகள்' : 'Information and legal links'}
            className="grid grid-cols-2 gap-1 border-t border-[#E2E8F0] py-2"
          >
            {[
              { href: '/about', en: 'About', ta: 'பற்றி' },
              { href: '/disclaimer', en: 'Disclaimer', ta: 'மறுப்புரை' },
              { href: '/privacy', en: 'Privacy', ta: 'தனியுரிமை' },
              { href: '/terms', en: 'Terms', ta: 'விதிமுறைகள்' },
              { href: '/credits', en: 'Sources', ta: 'ஆதாரங்கள்' },
              { href: '/limits', en: 'Limits', ta: 'வரம்புகள்' },
              { href: '/contact', en: 'Contact', ta: 'தொடர்பு' },
            ].map((link) => (
              <a
                key={link.href}
                href={link.href}
                className="inline-flex min-h-11 min-w-0 items-center rounded-lg px-1 text-[11px] text-[#475569] hover:bg-[#F8FAFC] hover:text-[#0F9D8A]"
              >
                {language === 'ta' ? link.ta : link.en}
              </a>
            ))}
          </nav>
        </details>
        <div
          id="sidebar-trust-card"
          className="space-y-2 rounded-2xl border border-[#CCFBF1] bg-[#E8F7F3]/70 p-3.5 text-left"
        >
          <div className="w-7 h-7 rounded-xl bg-white flex items-center justify-center text-[#0F9D8A] shadow-2xs">
            <ShieldCheck className="w-4 h-4 text-[#0F9D8A]" aria-hidden="true" />
          </div>
          <div>
            <h4 className="text-xs font-bold text-[#0F172A] leading-tight">
              <AnimatedText as="span">{t.sidebar.trustCardTitle}</AnimatedText>
            </h4>
            <p className="text-[11px] text-[#475569] leading-relaxed mt-1">
              <AnimatedText as="span">{t.sidebar.trustCardDesc}</AnimatedText>
            </p>
          </div>
        </div>

        {/* Footer / Copyright */}
        <div className="px-1 text-[11px] text-[#94A3B8] space-y-0.5">
          <p>
            <AnimatedText as="span">{t.sidebar.copyright}</AnimatedText>
          </p>
          <p>
            <AnimatedText as="span">{t.sidebar.rights}</AnimatedText>
          </p>
        </div>
      </div>
    </aside>
  );
};

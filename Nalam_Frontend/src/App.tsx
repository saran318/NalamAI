/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useCallback, useEffect, useState } from 'react';
import { LanguageProvider } from './i18n/LanguageContext';
import { Header } from './components/Header/Header';
import { Sidebar, type SidebarNavItem } from './components/Sidebar/Sidebar';
import { Hero } from './components/Hero/Hero';
import { QuickQuestions } from './components/QuickQuestions/QuickQuestions';
import { HealthTopics } from './components/HealthTopics/HealthTopics';
import { SavedQuestions } from './components/SavedQuestions/SavedQuestions';
import { AboutSection } from './components/About/AboutSection';
import { ChatWorkspace } from './components/Chat/ChatWorkspace';
import { MedicalDisclaimer } from './components/common/MedicalDisclaimer';
import { BackgroundAtmosphere } from './components/common/BackgroundAtmosphere';
import { AnimatedText } from './components/common/AnimatedText';
import { useLanguage } from './i18n/useTranslation';
import { HeartPulse, PhoneCall } from 'lucide-react';
import type { HealthTopicItem } from './types';
import { NalamLogo } from './components/common/NalamLogo';
import { PageLayout } from './pages/PageLayout';
import { AboutPage } from './pages/AboutPage';
import { DisclaimerPage } from './pages/DisclaimerPage';
import { PrivacyPage } from './pages/PrivacyPage';
import { TermsPage } from './pages/TermsPage';
import { CreditsPage } from './pages/CreditsPage';
import { LimitsPage } from './pages/LimitsPage';
import { ContactPage } from './pages/ContactPage';
import { StatusPage } from './pages/StatusPage';
import { NotFoundPage } from './pages/NotFoundPage';

type BackendStatus = 'checking' | 'available' | 'unavailable' | 'maintenance';

const normalizePath = (path: string): string => {
  const normalized = path.replace(/\/+$/, '') || '/';
  return normalized === '/index.html' ? '/' : normalized;
};

interface BackendStatusBannerProps {
  status: BackendStatus;
  isChecking: boolean;
  onDismiss: () => void;
  onRetry: () => void;
  language: 'en' | 'ta';
}

const BackendStatusBanner: React.FC<BackendStatusBannerProps> = ({
  status,
  isChecking,
  onDismiss,
  onRetry,
  language,
}) => {
  if (status !== 'unavailable' && status !== 'maintenance') return null;
  const maintenance = status === 'maintenance';

  return (
    <div
      role="status"
      className={`mb-4 flex flex-wrap items-center justify-between gap-3 rounded-2xl border p-4 text-sm ${
        maintenance
          ? 'border-amber-200 bg-amber-50 text-amber-950'
          : 'border-red-200 bg-red-50 text-red-950'
      }`}
    >
      <p className="min-w-0 flex-1 leading-6">
        {language === 'ta'
          ? maintenance
            ? 'சேவை பராமரிப்பில் உள்ளது அல்லது தற்காலிகமாகக் கிடைக்கவில்லை.'
            : 'சுகாதார சேவையகத்தை அணுக முடியவில்லை. பின்னர் மீண்டும் முயற்சிக்கவும்.'
          : maintenance
            ? 'The service is under maintenance or temporarily unavailable.'
            : 'The health service could not be reached. Please try again.'}
      </p>
      <div className="flex items-center gap-2">
        <button
          type="button"
          onClick={onRetry}
          disabled={isChecking}
          className="min-h-11 rounded-xl border border-current/20 bg-white/70 px-3 font-semibold hover:bg-white disabled:cursor-wait disabled:opacity-70"
        >
          {isChecking
            ? language === 'ta' ? 'சரிபார்க்கிறது…' : 'Checking…'
            : language === 'ta' ? 'மீண்டும் முயற்சிக்கவும்' : 'Retry'}
        </button>
        <button
          type="button"
          onClick={onDismiss}
          aria-label={language === 'ta' ? 'அறிவிப்பை மூடு' : 'Dismiss service notice'}
          className="flex min-h-11 min-w-11 items-center justify-center rounded-xl hover:bg-white/70"
        >
          <span aria-hidden="true" className="text-xl leading-none">×</span>
        </button>
      </div>
    </div>
  );
};

const AppContent: React.FC = () => {
  const { t, language } = useLanguage();
  const [selectedPromptText, setSelectedPromptText] = useState<string>('');
  const [activeNav, setActiveNav] = useState<SidebarNavItem>('home');
  const [chatResetKey, setChatResetKey] = useState<number>(0);
  const [isSidebarOpen, setIsSidebarOpen] = useState<boolean>(true);
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState<boolean>(false);
  const [pathname, setPathname] = useState(() => normalizePath(window.location.pathname));
  const [isDesktopViewport, setIsDesktopViewport] = useState<boolean>(() =>
    window.matchMedia('(min-width: 768px)').matches,
  );
  const [backendStatus, setBackendStatus] = useState<BackendStatus>('checking');
  const [isBackendChecking, setIsBackendChecking] = useState(false);
  const [isStatusBannerDismissed, setIsStatusBannerDismissed] = useState(false);

  const checkBackend = useCallback(async (): Promise<BackendStatus> => {
    setIsBackendChecking(true);
    setIsStatusBannerDismissed(false);
    const baseUrl = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000').replace(/\/+$/, '');
    const controller = new AbortController();
    const timeoutId = window.setTimeout(() => controller.abort(), 8000);

    try {
      const response = await fetch(`${baseUrl}/health`, {
        method: 'GET',
        signal: controller.signal,
      });
      const status: BackendStatus = response.status === 503
        ? 'maintenance'
        : response.ok
          ? 'available'
          : 'unavailable';
      setBackendStatus(status);
      return status;
    } catch {
      setBackendStatus('unavailable');
      return 'unavailable';
    } finally {
      window.clearTimeout(timeoutId);
      setIsBackendChecking(false);
    }
  }, []);

  useEffect(() => {
    void checkBackend();
  }, [checkBackend]);

  useEffect(() => {
    const syncPath = () => setPathname(normalizePath(window.location.pathname));
    window.addEventListener('popstate', syncPath);
    return () => window.removeEventListener('popstate', syncPath);
  }, []);

  useEffect(() => {
    const titles: Record<string, string> = {
      '/': 'Nalam AI — Public Health Assistant',
      '/about': 'About NalamAI',
      '/disclaimer': 'Medical Disclaimer',
      '/privacy': 'Privacy Policy',
      '/terms': 'Terms of Use',
      '/credits': 'Credits & Sources',
      '/limits': 'Usage Limits',
      '/contact': 'Contact & Support',
      '/500': 'Server Error (500)',
      '/503': 'Service Unavailable (503)',
    };
    document.title = titles[pathname] || (language === 'ta' ? 'பக்கம் கிடைக்கவில்லை — நலம் AI' : 'Page Not Found — Nalam AI');
  }, [language, pathname]);

  const navigateTo = (path: string) => {
    const nextPath = normalizePath(path);
    if (normalizePath(window.location.pathname) !== nextPath) {
      window.history.pushState({}, '', nextPath);
      setPathname(nextPath);
    }
    window.scrollTo({ top: 0, behavior: 'auto' });
  };

  const handleInternalNavigation = (event: React.MouseEvent<HTMLDivElement>) => {
    if (
      event.defaultPrevented
      || event.button !== 0
      || event.metaKey
      || event.ctrlKey
      || event.shiftKey
      || event.altKey
    ) return;

    const target = event.target;
    if (!(target instanceof Element)) return;
    const anchor = target.closest('a[href]');
    if (!(anchor instanceof HTMLAnchorElement) || anchor.target || anchor.hasAttribute('download')) return;

    const destination = new URL(anchor.href, window.location.href);
    if (destination.origin !== window.location.origin || destination.hash) return;

    event.preventDefault();
    navigateTo(destination.pathname);
  };

  const serviceBanner = !isStatusBannerDismissed && (
    <BackendStatusBanner
      status={backendStatus}
      isChecking={isBackendChecking}
      onDismiss={() => setIsStatusBannerDismissed(true)}
      onRetry={() => void checkBackend()}
      language={language}
    />
  );

  if (pathname !== '/') {
    let page: React.ReactNode;
    switch (pathname) {
      case '/about':
        page = <AboutPage />;
        break;
      case '/disclaimer':
        page = <DisclaimerPage />;
        break;
      case '/privacy':
        page = <PrivacyPage />;
        break;
      case '/terms':
        page = <TermsPage />;
        break;
      case '/credits':
        page = <CreditsPage />;
        break;
      case '/limits':
        page = <LimitsPage />;
        break;
      case '/contact':
        page = <ContactPage />;
        break;
      case '/500':
      case '/503': {
        const statusCode = pathname === '/500' ? 500 : 503;
        page = (
          <StatusPage
            statusCode={statusCode}
            isRetrying={isBackendChecking}
            onRetry={() => {
              void checkBackend().then((status) => {
                if (status === 'available') navigateTo('/');
              });
            }}
          />
        );
        break;
      }
      default:
        page = <NotFoundPage />;
    }
    return (
      <div onClick={handleInternalNavigation}>
        <PageLayout banner={serviceBanner}>{page}</PageLayout>
      </div>
    );
  }

  useEffect(() => {
    const desktopQuery = window.matchMedia('(min-width: 768px)');
    const updateViewport = () => {
      setIsDesktopViewport(desktopQuery.matches);
      if (desktopQuery.matches) {
        setIsMobileSidebarOpen(false);
      }
    };

    desktopQuery.addEventListener('change', updateViewport);
    return () => desktopQuery.removeEventListener('change', updateViewport);
  }, []);

  useEffect(() => {
    if (!isMobileSidebarOpen) return;

    const previousOverflow = document.body.style.overflow;
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setIsMobileSidebarOpen(false);
      }
    };

    document.body.style.overflow = 'hidden';
    window.addEventListener('keydown', closeOnEscape);
    return () => {
      document.body.style.overflow = previousOverflow;
      window.removeEventListener('keydown', closeOnEscape);
    };
  }, [isMobileSidebarOpen]);

  const handleSelectPrompt = (prompt: string) => {
    setSelectedPromptText(prompt);
    // Focus chat workspace composer
    const inputElement = document.getElementById('chat-workspace-textarea');
    if (inputElement) {
      inputElement.focus();
    }
  };

  const handleSelectTopic = (topic: HealthTopicItem) => {
    const prompt =
      language === 'ta'
        ? `${topic.taTitle} பற்றிய பொது சுகாதார வழிகாட்டுதல்கள் மற்றும் தடுப்பு முறைகளை விளக்குங்கள்.`
        : `Provide verified public health guidelines, symptoms, and prevention protocols for ${topic.enTitle}.`;
    handleSelectPrompt(prompt);
  };

  const handleNewChat = () => {
    setSelectedPromptText('');
    setChatResetKey((prev) => prev + 1);
    const inputElement = document.getElementById('chat-workspace-textarea');
    if (inputElement) {
      inputElement.focus();
    }
  };

  const handleScrollToSection = (sectionId: string) => {
    if (sectionId === 'nalam-hero-section' || sectionId === 'top') {
      const discoveryArea = document.getElementById('nalam-discovery-area');
      if (discoveryArea) {
        discoveryArea.scrollTo({ top: 0, behavior: 'smooth' });
      }
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }
    const el = document.getElementById(sectionId);
    if (el) {
      el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };

  return (
    <div
      onClick={handleInternalNavigation}
      className="relative flex min-h-dvh flex-col overflow-x-hidden bg-[#F8FAFC] text-[#172554] md:h-dvh md:overflow-hidden"
    >
      <BackgroundAtmosphere />
      <Header
        isSidebarOpen={isDesktopViewport ? isSidebarOpen : isMobileSidebarOpen}
        onToggleSidebar={() => {
          if (isDesktopViewport) {
            setIsSidebarOpen((prev) => !prev);
          } else {
            setIsMobileSidebarOpen((prev) => !prev);
          }
        }}
      />

      {serviceBanner && (
        <div className="mx-auto w-full max-w-[1720px] px-2 pt-2 sm:px-3 lg:px-4">
          {serviceBanner}
        </div>
      )}

      {isMobileSidebarOpen && !isDesktopViewport && (
        <div className="fixed inset-0 z-50 md:hidden">
          <button
            type="button"
            className="absolute inset-0 bg-slate-950/35"
            aria-label="Close navigation"
            onClick={() => setIsMobileSidebarOpen(false)}
          />
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="mobile-navigation-title"
            className="absolute inset-y-0 left-0 flex w-[88vw] max-w-xs flex-col bg-white shadow-xl"
          >
            <div className="flex min-h-16 items-center justify-between gap-3 border-b border-[#E2E8F0] px-4">
              <h2 id="mobile-navigation-title" className="min-w-0 text-sm font-bold text-[#172554]">
                {t.sidebar.mainSidebarAriaLabel}
              </h2>
              <button
                type="button"
                autoFocus
                aria-label="Close navigation"
                onClick={() => setIsMobileSidebarOpen(false)}
                className="flex min-h-11 min-w-11 items-center justify-center rounded-xl text-[#475569] hover:bg-[#F1F5F9] focus-visible:outline-2 focus-visible:outline-[#0F9D8A]"
              >
                <span aria-hidden="true" className="text-2xl leading-none">×</span>
              </button>
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto">
              <Sidebar
                activeItem={activeNav}
                onSelectNav={(item) => {
                  setActiveNav(item);
                  setIsMobileSidebarOpen(false);
                }}
                onNewChat={() => {
                  handleNewChat();
                  setIsMobileSidebarOpen(false);
                }}
                onScrollToSection={(sectionId) => {
                  handleScrollToSection(sectionId);
                  setIsMobileSidebarOpen(false);
                }}
              />
            </div>
          </div>
        </div>
      )}

      {/* Main 3-Area Simultaneous Dashboard Workspace */}
      <div className="mx-auto flex w-full max-w-[1720px] flex-1 flex-col gap-3 overflow-x-hidden p-2 sm:p-3 md:flex-row md:overflow-hidden lg:gap-4 lg:p-4">
        {/* AREA 1 (LEFT): Persistent Navigation Sidebar (open by default on first visit, collapsible via Header toggle) */}
        {isSidebarOpen && (
          <div className="hidden h-full shrink-0 md:flex">
            <Sidebar
              activeItem={activeNav}
              onSelectNav={setActiveNav}
              onNewChat={handleNewChat}
              onScrollToSection={handleScrollToSection}
            />
          </div>
        )}

        {/* AREA 2 (CENTER): Discovery / Health Content Area (Hero, Quick Questions, Health Topics, Saved, About, Disclaimer) */}
        <main
          id="nalam-discovery-area"
          aria-label={t.accessibility.discoveryAreaAriaLabel}
          className="flex h-auto w-full shrink-0 flex-col space-y-4 overflow-y-visible pr-0 scrollbar-thin scrollbar-thumb-slate-200 md:h-full md:w-[36vw] md:max-w-[280px] md:overflow-y-auto md:pr-2 lg:w-[420px] lg:max-w-none xl:w-[520px] 2xl:w-[560px]"
        >
          {/* Conversational Hero Dashboard Card */}
          <Hero />

          {/* Quick Health Questions */}
          <QuickQuestions onSelectQuestion={handleSelectPrompt} />

          {/* Public Health Topics with Contextual Animation Slots */}
          <HealthTopics onSelectTopic={handleSelectTopic} />

          {/* Saved Questions Section */}
          <SavedQuestions
            onSelectQuestion={handleSelectPrompt}
            currentPrompt={selectedPromptText}
          />

          {/* About Nalam AI Section */}
          <AboutSection />

          {/* Medical Notice & Disclaimer Card */}
          <MedicalDisclaimer />
        </main>

        {/* AREA 3 (RIGHT): Persistent AI Chat Workspace (Header, Messages, Composer) */}
        <section
          id="nalam-chat-area-container"
          aria-label={t.accessibility.chatWorkspaceAriaLabel}
          className="flex h-[70dvh] max-h-[720px] min-h-[480px] w-full min-w-0 flex-col md:h-full md:min-h-0 md:flex-1 md:max-h-none"
        >
          <ChatWorkspace
            key={chatResetKey}
            initialPrompt={selectedPromptText}
            onClearPrompt={() => setSelectedPromptText('')}
            onSubmitMessage={() => {}}
          />
        </section>
      </div>

      {/* Subtle Healthcare Micro-Footer */}
      <footer
        id="nalam-footer"
        className="w-full shrink-0 border-t border-[#E2E8F0] bg-white/90 px-3 py-2 text-[11px] text-[#64748B] backdrop-blur-xs sm:px-4"
      >
        <div className="mx-auto flex max-w-[1720px] flex-wrap items-center justify-center gap-x-4 gap-y-1 sm:justify-between">
          <div className="flex min-h-11 items-center gap-2">
            <NalamLogo size="sm" />
            <span aria-hidden="true">—</span>
            <AnimatedText as="span">{t.app.tagline}</AnimatedText>
          </div>

          <nav aria-label={language === 'ta' ? 'தகவல் மற்றும் சட்டப் பக்கங்கள்' : 'Information and legal pages'} className="flex flex-wrap justify-center gap-x-3 gap-y-1">
            {[
              { href: '/about', en: 'About', ta: 'பற்றி' },
              { href: '/disclaimer', en: 'Disclaimer', ta: 'மறுப்புரை' },
              { href: '/privacy', en: 'Privacy', ta: 'தனியுரிமை' },
              { href: '/terms', en: 'Terms', ta: 'விதிமுறைகள்' },
              { href: '/credits', en: 'Sources', ta: 'ஆதாரங்கள்' },
              { href: '/limits', en: 'Limits', ta: 'வரம்புகள்' },
              { href: '/contact', en: 'Contact', ta: 'தொடர்பு' },
            ].map((link) => (
              <a key={link.href} href={link.href} className="inline-flex min-h-11 items-center font-medium text-[#475569] underline-offset-4 hover:text-[#0F9D8A] hover:underline">
                {language === 'ta' ? link.ta : link.en}
              </a>
            ))}
          </nav>

          <div className="flex min-h-11 items-center gap-3">
            <a
              href="tel:108"
              id="footer-emergency-helpline-link"
              className="inline-flex items-center gap-1 font-medium text-[#991B1B] transition-colors hover:text-[#DC2626]"
            >
              <PhoneCall className="w-3 h-3" aria-hidden="true" />
              <span>{language === 'ta' ? 'அவசரம்: 108' : 'Emergency: 108'}</span>
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default function App() {
  return (
    <LanguageProvider>
      <AppContent />
    </LanguageProvider>
  );
}




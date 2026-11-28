import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import {
  ArrowUp,
  Sparkles,
  RotateCcw,
  Info,
  ShieldCheck,
  Activity,
  AlertOctagon,
  AlertTriangle,
  ExternalLink,
  BookOpen,
  MoreVertical,
  RefreshCw,
  Copy,
  Check,
  AlertCircle,
} from 'lucide-react';
import { useLanguage } from '../../i18n/useTranslation';
import { AnimatedText } from '../common/AnimatedText';
import { NalamLogo } from '../common/NalamLogo';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { sendChatMessage, sendChatMessageStream } from '../../api/chat';
import { CHAT_VALIDATION_RULES } from '../../api/types';
import { usePrefersReducedMotion } from '../../hooks/usePrefersReducedMotion';
import type { StructuredAiResponse, Source } from '../../types';
import { FloatingTelegramButton } from './FloatingTelegramButton';

export interface ChatMessage {
  id: string;
  sender: 'user' | 'ai';
  text: string;
  structuredData?: StructuredAiResponse;
  sources?: Source[];
  timestamp: string;
  isError?: boolean;
  userQuery?: string;
  isStreaming?: boolean;
}

interface ChatWorkspaceProps {
  initialPrompt?: string;
  onClearPrompt?: () => void;
  onSubmitMessage?: (message: string) => void;
}

export const ChatWorkspace: React.FC<ChatWorkspaceProps> = ({
  initialPrompt,
  onClearPrompt,
  onSubmitMessage,
}) => {
  const { t, language } = useLanguage();
  const prefersReducedMotion = usePrefersReducedMotion();

  const [inputQuery, setInputQuery] = useState('');
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [copiedToast, setCopiedToast] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const menuRef = useRef<HTMLDivElement>(null);
  // Close dropdown on click outside or Escape
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(e.target as Node)) {
        setIsMenuOpen(false);
      }
    };
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setIsMenuOpen(false);
      }
    };
    if (isMenuOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      document.addEventListener('keydown', handleKeyDown);
    }
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
      document.removeEventListener('keydown', handleKeyDown);
    };
  }, [isMenuOpen]);

  // When initialPrompt changes (e.g., user clicked a Quick Question, Topic, or Pill)
  useEffect(() => {
    if (initialPrompt !== undefined && initialPrompt !== '') {
      setInputQuery(initialPrompt);
      if (inputRef.current) {
        inputRef.current.focus();
      }
    }
  }, [initialPrompt]);

  // Auto-scroll on new message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const charCount = inputQuery.length;
  const isOverLimit = charCount > CHAT_VALIDATION_RULES.MAX_MESSAGE_LENGTH;
  const isSubmittable = inputQuery.trim().length > 0 && !isOverLimit;

  const triggerAiResponse = async (queryText: string) => {
    setIsLoading(true);
    
    const messageId = `ai-${Date.now()}`;
    const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    
    // Create an initial empty message
    setMessages((prev) => [
      ...prev,
      {
        id: messageId,
        sender: 'ai',
        userQuery: queryText,
        text: '',
        timestamp,
        isStreaming: true,
      },
    ]);

    try {
      await sendChatMessageStream(
        {
          message: queryText,
          lang: language,
        },
        (chunk) => {
          setIsLoading(false); // Stop loading indicator once first chunk arrives
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === messageId ? { ...msg, text: msg.text + chunk } : msg
            )
          );
        },
        (sources) => {
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === messageId
                ? { ...msg, sources: sources && sources.length > 0 ? sources : undefined }
                : msg
            )
          );
        },
        () => {
          // On done, mark streaming as complete
          setMessages((prev) =>
            prev.map((msg) =>
              msg.id === messageId ? { ...msg, isStreaming: false } : msg
            )
          );
        }
      );
    } catch (error: unknown) {
      const errorText = error instanceof Error && error.message.trim()
        ? error.message
        : language === 'ta'
          ? 'சேவையை அணுக முடியவில்லை. உங்கள் இணைப்பைச் சரிபார்த்து மீண்டும் முயற்சிக்கவும்.'
          : t.chatWorkspace.errorMessage;
      setMessages((prev) => {
        const existingMsg = prev.find((message) => message.id === messageId);
        const retainedMessages = existingMsg?.text
          ? prev.map((message) =>
              message.id === messageId ? { ...message, isStreaming: false } : message
            )
          : prev.filter((message) => message.id !== messageId);

        return [
          ...retainedMessages,
          {
            id: `error-${Date.now()}`,
            sender: 'ai',
            isError: true,
            userQuery: queryText,
            text: errorText,
            timestamp,
          },
        ];
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleSendMessage = () => {
    if (!isSubmittable || isLoading) return;

    const trimmed = inputQuery.trim();
    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      sender: 'user',
      text: trimmed,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputQuery('');
    onClearPrompt?.();
    onSubmitMessage?.(trimmed);

    triggerAiResponse(trimmed);
  };

  const handleRetry = (msgId: string, query?: string) => {
    if (isLoading) return;
    // Remove error message and retry
    setMessages((prev) => prev.filter((m) => m.id !== msgId));
    triggerAiResponse(query || 'Health query');
  };

  const handleClearChat = () => {
    setMessages([]);
    setInputQuery('');
    setIsMenuOpen(false);
    onClearPrompt?.();
    if (inputRef.current) {
      inputRef.current.focus();
    }
  };

  const handleCopyConversation = async () => {
    setIsMenuOpen(false);
    try {
      const transcript = [
        `[${t.chatWorkspace.aiBadge}]: ${t.chatWorkspace.welcomeMessage}`,
        ...messages.map((m) =>
          m.sender === 'user'
            ? `[${t.chatWorkspace.userBadge} (${m.timestamp})]: ${m.text}`
            : `[${t.chatWorkspace.aiBadge} (${m.timestamp})]: ${m.text}`
        ),
      ].join('\n\n');

      await navigator.clipboard.writeText(transcript);
      setCopiedToast(true);
      setTimeout(() => setCopiedToast(false), 2500);
    } catch {
      // ignore clipboard error
    }
  };

  const handleScrollToDisclaimer = () => {
    setIsMenuOpen(false);
    const disclaimerEl = document.getElementById('nalam-disclaimer-section');
    if (disclaimerEl) {
      disclaimerEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  };


  const quickPills = [
    {
      label: t.chatWorkspace.pillDengue,
      query: t.chatWorkspace.pillDengueQuery,
    },
    {
      label: t.chatWorkspace.pillFever,
      query: t.chatWorkspace.pillFeverQuery,
    },
    {
      label: t.chatWorkspace.pillDoctor,
      query: t.chatWorkspace.pillDoctorQuery,
    },
  ];

  return (
    <section
      id="nalam-chat-workspace-panel"
      aria-label={t.accessibility.chatWorkspaceAriaLabel}
      className="bg-white rounded-3xl border border-[#E2E8F0] shadow-xs flex flex-col h-full overflow-hidden"
    >
      {/* 1. Chat Workspace Header */}
      <div
        id="chat-workspace-header"
        className="px-4 sm:px-5 py-3.5 border-b border-[#F1F5F9] bg-white flex items-center justify-between shrink-0"
      >
        <div className="flex items-center gap-3">
          <div>
            <h2 className="font-bold text-sm text-[#0F172A] tracking-tight">
              <AnimatedText as="span">{t.chatWorkspace.title}</AnimatedText>
            </h2>
            <p className="text-xs text-[#64748B]">
              <AnimatedText as="span">{t.chatWorkspace.subtitle}</AnimatedText>
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-50 text-[11px] font-semibold text-emerald-700 border border-emerald-200">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
            <AnimatedText as="span">{t.chatWorkspace.onlineStatus}</AnimatedText>
          </span>

          {messages.length > 0 && (
            <button
              type="button"
              id="clear-chat-history-btn"
              onClick={handleClearChat}
              className="p-1.5 text-[#64748B] hover:text-[#DC2626] hover:bg-[#FEF2F2] rounded-lg transition-colors cursor-pointer"
              title={t.chatWorkspace.clearChat}
              aria-label={t.accessibility.clearChatAriaLabel}
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          )}

          {/* Three-dots menu container */}
          <div className="relative" ref={menuRef}>
            <button
              type="button"
              id="chat-workspace-more-options-btn"
              onClick={() => setIsMenuOpen((prev) => !prev)}
              aria-expanded={isMenuOpen}
              aria-haspopup="true"
              aria-label={t.accessibility.moreOptionsAriaLabel}
              className="p-1.5 text-[#64748B] hover:text-[#0F172A] hover:bg-[#F1F5F9] rounded-lg transition-colors cursor-pointer"
            >
              <MoreVertical className="w-4 h-4" />
            </button>

            {/* Dropdown menu */}
            {isMenuOpen && (
              <div
                id="chat-workspace-options-dropdown"
                role="menu"
                className="absolute right-0 top-full mt-1.5 w-56 bg-white border border-[#E2E8F0] rounded-2xl shadow-lg py-1.5 z-30 divide-y divide-[#F1F5F9]"
              >
                <div className="py-1">
                  <button
                    type="button"
                    role="menuitem"
                    id="chat-menu-copy-transcript"
                    onClick={handleCopyConversation}
                    className="w-full flex items-center gap-2.5 px-3.5 py-2 text-xs font-medium text-[#334155] hover:bg-[#F8FAFC] hover:text-[#0F9D8A] text-left transition-colors cursor-pointer"
                  >
                    <Copy className="w-4 h-4 text-[#64748B]" />
                    <AnimatedText as="span">{t.chatWorkspace.menuCopyChat}</AnimatedText>
                  </button>

                  <button
                    type="button"
                    role="menuitem"
                    id="chat-menu-view-disclaimer"
                    onClick={handleScrollToDisclaimer}
                    className="w-full flex items-center gap-2.5 px-3.5 py-2 text-xs font-medium text-[#334155] hover:bg-[#F8FAFC] hover:text-[#0F9D8A] text-left transition-colors cursor-pointer"
                  >
                    <AlertCircle className="w-4 h-4 text-[#64748B]" />
                    <AnimatedText as="span">{t.chatWorkspace.menuScrollDisclaimer}</AnimatedText>
                  </button>
                </div>

                {messages.length > 0 && (
                  <div className="py-1">
                    <button
                      type="button"
                      role="menuitem"
                      id="chat-menu-clear-chat"
                      onClick={handleClearChat}
                      className="w-full flex items-center gap-2.5 px-3.5 py-2 text-xs font-medium text-[#DC2626] hover:bg-[#FEF2F2] text-left transition-colors cursor-pointer"
                    >
                      <RotateCcw className="w-4 h-4 text-[#DC2626]" />
                      <AnimatedText as="span">{t.chatWorkspace.menuClearChat}</AnimatedText>
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Floating Copied Toast */}
      {copiedToast && (
        <div
          id="chat-copied-toast"
          role="status"
          className="absolute top-16 left-1/2 -translate-x-1/2 bg-[#0F172A] text-white px-3.5 py-1.5 rounded-full text-xs shadow-md z-40 flex items-center gap-2"
        >
          <Check className="w-3.5 h-3.5 text-emerald-400" />
          <AnimatedText as="span">{t.chatWorkspace.menuCopiedNotice}</AnimatedText>
        </div>
      )}

      {/* 2. Chat Messages Area (Independently Scrollable) + Floating Telegram Button */}
      <div className="relative flex-1 min-h-0 flex flex-col">
        <div className="absolute bottom-3 right-3 z-20">
          <FloatingTelegramButton />
        </div>
        <div
          id="chat-messages-scroll-container"
          className="flex-1 overflow-y-auto p-4 sm:p-5 pb-16 space-y-4 bg-[#F8FAFC]/40"
        >
        {/* Initial Approved Welcome Message Bubble */}
        <div className="flex items-start gap-3">
          <NalamLogo size="sm" variant="subtle" className="mt-0.5" />

          <div className="space-y-1 max-w-[85%]">
            <div className="p-4 rounded-2xl rounded-tl-xs bg-white text-[#0F172A] border border-[#E2E8F0] shadow-2xs text-xs sm:text-sm leading-relaxed">
              <AnimatedText as="p">{t.chatWorkspace.welcomeMessage}</AnimatedText>
            </div>
            <span className="text-[10px] text-[#94A3B8] px-1 font-medium">10:30 AM</span>
          </div>
        </div>

        {/* Empty state guidance when no user messages yet */}
        {messages.length === 0 && (
          <div className="p-4 rounded-2xl bg-white/70 border border-[#E2E8F0]/80 text-center space-y-2 max-w-[92%] mx-auto my-2">
            <div className="w-8 h-8 rounded-full bg-[#E8F7F3] text-[#0F9D8A] flex items-center justify-center mx-auto">
              <Sparkles className="w-4 h-4" />
            </div>
            <h4 className="text-xs font-bold text-[#0F172A]">
              <AnimatedText as="span">{t.chatWorkspace.emptyStateTitle}</AnimatedText>
            </h4>
            <p className="text-[11px] text-[#64748B] leading-relaxed max-w-sm mx-auto">
              <AnimatedText as="span">{t.chatWorkspace.emptyStateSubtitle}</AnimatedText>
            </p>
          </div>
        )}

        {/* Active Messages */}
        <AnimatePresence initial={false}>
          {messages.map((msg) => {
            // Do not render AI messages that have no text/data yet (during initial stream delay)
            const isVisuallyEmpty = msg.sender === 'ai' && !msg.isError && !msg.text && !msg.structuredData && (msg.isStreaming || !msg.sources?.length);
            if (isVisuallyEmpty) return null;

            return (
              <motion.div
                key={msg.id}
                initial={{ opacity: 0, y: prefersReducedMotion ? 0 : 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.25 }}
                className={`flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}`}
              >
                {msg.sender === 'user' ? (
                <div className="space-y-1 max-w-[85%] text-right">
                  <div className="p-3.5 rounded-2xl rounded-tr-xs bg-[#0F9D8A] text-white shadow-2xs text-xs sm:text-sm leading-relaxed font-medium break-words overflow-hidden">
                    <p className="whitespace-pre-wrap">{msg.text}</p>
                  </div>
                  <span className="text-[10px] text-[#94A3B8] px-1 font-medium">{msg.timestamp}</span>
                </div>
              ) : msg.isError ? (
                <div className="flex items-start gap-3 max-w-[95%]">
                  <div className="w-8 h-8 rounded-full bg-[#FEF2F2] border border-[#FECACA] flex items-center justify-center text-[#DC2626] shrink-0 mt-0.5 shadow-2xs">
                    <AlertTriangle className="w-4 h-4" aria-hidden="true" />
                  </div>
                  <div className="space-y-2 flex-1">
                    <div role="alert" className="p-4 rounded-2xl rounded-tl-xs bg-[#FEF2F2] border border-[#FECACA] text-[#991B1B] text-xs sm:text-sm space-y-2">
                      <p className="font-medium">{msg.text || t.chatWorkspace.errorMessage}</p>
                      <button
                        type="button"
                        onClick={() => handleRetry(msg.id, msg.userQuery)}
                        aria-label={t.accessibility.retryAriaLabel}
                        className="inline-flex items-center gap-1.5 px-3 py-1 bg-white border border-[#FECACA] hover:border-[#DC2626] text-[#DC2626] rounded-lg text-xs font-semibold shadow-2xs transition-colors cursor-pointer"
                      >
                        <RefreshCw className="w-3 h-3" />
                        <AnimatedText as="span">{t.chatWorkspace.retryAction}</AnimatedText>
                      </button>
                    </div>
                    <span className="text-[10px] text-[#94A3B8] px-1 font-medium">{msg.timestamp}</span>
                  </div>
                </div>
              ) : (
                <div className="flex items-start gap-3 max-w-[95%]">
                  <NalamLogo size="sm" variant="subtle" className="mt-0.5" />

                  <div className="space-y-1 flex-1 min-w-0">
                    <div className="p-4 rounded-2xl rounded-tl-xs bg-white text-[#0F172A] border border-[#E2E8F0] shadow-2xs space-y-3">
                      {msg.text && (
                        <div className="prose prose-sm max-w-none text-[#334155] prose-p:leading-relaxed prose-a:text-[#0F9D8A] prose-strong:text-[#0F172A] break-words">
                          <ReactMarkdown remarkPlugins={[remarkGfm]}>
                            {msg.text}
                          </ReactMarkdown>
                        </div>
                      )}

                      {/* Direct Sources from API (Show only when streaming is done) */}
                      {!msg.isStreaming && msg.sources && msg.sources.length > 0 && !msg.structuredData?.sources && (
                        <div className="pt-2 border-t border-[#F1F5F9] flex flex-wrap items-center gap-2 text-[11px] text-[#64748B]">
                          <span className="font-semibold inline-flex items-center gap-1">
                            <BookOpen className="w-3 h-3 text-[#0F9D8A]" />
                            <span>{t.chatWorkspace.sourcesLabel}:</span>
                          </span>
                          {msg.sources.map((src, i) => (
                            <a
                              key={i}
                              href={src.url}
                              target="_blank"
                              rel="noreferrer"
                              className="inline-flex items-center gap-1 bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#0F9D8A] text-[#334155] px-2 py-0.5 rounded-md transition-colors"
                            >
                              <span>{src.title}</span>
                              <ExternalLink className="w-2.5 h-2.5 text-[#94A3B8]" />
                            </a>
                          ))}
                        </div>
                      )}

                      {/* Structured Health Response */}
                      {msg.structuredData && (
                        <div className="space-y-3 pt-1">
                          {msg.structuredData.overview && (
                            <div className="p-3 bg-[#F8FAFC] border-l-3 border-[#0F9D8A] rounded-r-xl text-xs sm:text-sm text-[#172554] space-y-1">
                              <div className="flex items-center gap-1.5 font-bold text-[#0F9D8A] text-xs">
                                <Info className="w-3.5 h-3.5" />
                                <AnimatedText as="span">{t.chatWorkspace.overviewHeader}</AnimatedText>
                              </div>
                              <p className="font-medium leading-relaxed break-words">{msg.structuredData.overview}</p>
                            </div>
                          )}

                          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                            {msg.structuredData.symptoms && (
                              <div className="p-3 bg-[#FFFBEB]/70 border border-[#FDE68A] rounded-xl text-xs">
                                <div className="flex items-center gap-1.5 font-bold text-[#B45309] mb-1.5">
                                  <Activity className="w-3.5 h-3.5" />
                                  <AnimatedText as="span">{t.chatWorkspace.symptomsHeader}</AnimatedText>
                                </div>
                                <ul className="space-y-1 text-[#172554]">
                                  {msg.structuredData.symptoms.map((sym, i) => (
                                    <li key={i} className="flex items-start gap-1.5">
                                      <span className="text-[#B45309] font-bold">•</span>
                                      <span className="break-words leading-relaxed">{sym}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}

                            {msg.structuredData.prevention && (
                              <div className="p-3 bg-[#E8F7F3]/70 border border-[#A7F3D0] rounded-xl text-xs">
                                <div className="flex items-center gap-1.5 font-bold text-[#047857] mb-1.5">
                                  <ShieldCheck className="w-3.5 h-3.5" />
                                  <AnimatedText as="span">{t.chatWorkspace.preventionHeader}</AnimatedText>
                                </div>
                                <ul className="space-y-1 text-[#172554]">
                                  {msg.structuredData.prevention.map((prev, i) => (
                                    <li key={i} className="flex items-start gap-1.5">
                                      <span className="text-[#047857] font-bold">✓</span>
                                      <span className="break-words leading-relaxed">{prev}</span>
                                    </li>
                                  ))}
                                </ul>
                              </div>
                            )}
                          </div>

                          {msg.structuredData.whenToSeekHelp && (
                            <div className="p-3 bg-[#FEF2F2] border border-[#FECACA] rounded-xl text-xs">
                              <div className="flex items-center gap-1.5 font-bold text-[#991B1B] mb-1.5">
                                <AlertOctagon className="w-3.5 h-3.5 text-[#DC2626]" />
                                <AnimatedText as="span">{t.chatWorkspace.whenToSeekHelpHeader}</AnimatedText>
                              </div>
                              <ul className="space-y-1 text-[#7F1D1D]">
                                {msg.structuredData.whenToSeekHelp.map((warn, i) => (
                                  <li key={i} className="flex items-start gap-1.5">
                                    <span className="text-[#DC2626] font-bold">!</span>
                                    <span className="break-words leading-relaxed">{warn}</span>
                                  </li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {msg.structuredData.sources && (
                            <div className="pt-2 border-t border-[#F1F5F9] flex flex-wrap items-center gap-2 text-[11px] text-[#64748B]">
                              <span className="font-semibold inline-flex items-center gap-1">
                                <BookOpen className="w-3 h-3 text-[#0F9D8A]" />
                                <span>{t.chatWorkspace.sourcesLabel}:</span>
                              </span>
                              {msg.structuredData.sources.map((src, i) => (
                                <a
                                  key={i}
                                  href={src.url}
                                  target="_blank"
                                  rel="noreferrer"
                                  className="inline-flex items-center gap-1 bg-[#F8FAFC] border border-[#E2E8F0] hover:border-[#0F9D8A] text-[#334155] px-2 py-0.5 rounded-md transition-colors"
                                >
                                  <span>{src.title}</span>
                                  <ExternalLink className="w-2.5 h-2.5 text-[#94A3B8]" />
                                </a>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                    <span className="text-[10px] text-[#94A3B8] px-1 font-medium">{msg.timestamp}</span>
                  </div>
                </div>
              )}
            </motion.div>
            );
          })}
        </AnimatePresence>

        {/* AI Typing Indicator */}
        {isLoading && (
          <motion.div
            initial={{ opacity: 0, y: 5 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex items-center gap-3"
          >
            <NalamLogo size="sm" variant="subtle" />
            <div className="flex items-center gap-1.5 p-3.5 bg-white border border-[#E2E8F0] rounded-2xl rounded-tl-xs shadow-2xs">
              <span className="text-xs text-[#64748B]">{t.chatWorkspace.typingStatus}</span>
              <span className="inline-flex gap-1">
                <span className="w-1.5 h-1.5 bg-[#0F9D8A] rounded-full animate-bounce" />
                <span className="w-1.5 h-1.5 bg-[#0F9D8A] rounded-full animate-bounce [animation-delay:0.15s]" />
                <span className="w-1.5 h-1.5 bg-[#0F9D8A] rounded-full animate-bounce [animation-delay:0.3s]" />
              </span>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
        </div>
      </div>

      {/* 3. Quick Suggestion Pills & Persistent Chat Composer (Anchored to Bottom) */}
      <div
        id="chat-composer-anchor"
        className="p-3 sm:p-4 bg-white border-t border-[#F1F5F9] shrink-0 space-y-2.5"
      >
        {/* Suggestion Pills */}
        <div className="flex items-center gap-2 overflow-x-auto pb-0.5 scrollbar-none">
          {quickPills.map((pill, idx) => {
            return (
              <button
                key={idx}
                type="button"
                onClick={() => {
                  setInputQuery(pill.query);
                  inputRef.current?.focus();
                }}
                className="shrink-0 text-[11px] font-medium text-[#64748B] hover:text-[#0F9D8A] bg-[#F8FAFC] hover:bg-[#E8F7F3] border border-[#E2E8F0] hover:border-[#0F9D8A]/40 px-3 py-1.5 rounded-full transition-all cursor-pointer whitespace-nowrap"
              >
                <AnimatedText as="span">{pill.label}</AnimatedText>
              </button>
            );
          })}
        </div>

        {/* Input Bar Form with Character Counter & Language Indicator */}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSendMessage();
          }}
          className="relative flex items-center bg-[#F8FAFC] rounded-full border border-[#CBD5E1] focus-within:border-[#94A3B8] focus-within:bg-white focus-within:ring-2 focus-within:ring-[#172554]/10 pl-3.5 pr-1.5 py-1.5 transition-all duration-150"
        >
          {/* Active Language Badge */}
          <span className="shrink-0 text-[10px] font-bold px-1.5 py-0.5 rounded-md bg-[#E2E8F0]/70 text-[#475569] uppercase select-none mr-1.5">
            {language === 'ta' ? 'தமிழ்' : 'EN'}
          </span>

          <input
            ref={inputRef}
            id="chat-workspace-textarea"
            type="text"
            value={inputQuery}
            onChange={(e) => setInputQuery(e.target.value)}
            placeholder={t.input.placeholder}
            className={`flex-1 min-w-0 bg-transparent border-0 text-xs sm:text-sm text-[#0F172A] placeholder:text-[#94A3B8] focus:ring-0 focus:outline-hidden ${
              language === 'ta' ? 'font-tamil' : ''
            }`}
            maxLength={CHAT_VALIDATION_RULES.MAX_MESSAGE_LENGTH}
          />

          <div className="flex items-center gap-1.5 shrink-0">
            {charCount > 100 && (
              <span
                className={`text-[10px] font-mono select-none px-1 ${
                  isOverLimit
                    ? 'text-red-500 font-bold'
                    : charCount > 1800
                    ? 'text-amber-500 font-semibold'
                    : 'text-[#94A3B8]'
                }`}
              >
                {charCount}/{CHAT_VALIDATION_RULES.MAX_MESSAGE_LENGTH}
              </span>
            )}

            <button
              type="submit"
              id="workspace-send-message-btn"
              disabled={!isSubmittable || isLoading}
              aria-label={t.accessibility.sendAriaLabel}
              className="w-8 h-8 rounded-full bg-[#0F9D8A] hover:bg-[#0D8A79] disabled:bg-[#E2E8F0] text-white disabled:text-[#94A3B8] flex items-center justify-center shadow-2xs transition-colors cursor-pointer disabled:cursor-not-allowed shrink-0"
            >
              <ArrowUp className="w-4 h-4" aria-hidden="true" />
            </button>
          </div>
        </form>
      </div>
    </section>
  );
};

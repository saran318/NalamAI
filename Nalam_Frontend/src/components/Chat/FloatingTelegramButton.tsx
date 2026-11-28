import React, { useEffect, useState } from 'react';
import { getTelegramInfo } from '../../api/telegram';

const TelegramIcon: React.FC<{ className?: string }> = ({ className = 'w-5 h-5' }) => (
  <svg
    viewBox="0 0 24 24"
    fill="currentColor"
    className={className}
    aria-hidden="true"
  >
    <path d="M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z" />
  </svg>
);

export const FloatingTelegramButton: React.FC = () => {
  const [configured, setConfigured] = useState<boolean>(false);
  const [url, setUrl] = useState<string | null>(null);
  const [showUnconfiguredNote, setShowUnconfiguredNote] = useState<boolean>(false);

  useEffect(() => {
    let mounted = true;
    getTelegramInfo()
      .then((info) => {
        if (!mounted) return;
        setConfigured(Boolean(info.configured && info.url));
        setUrl(info.url || null);
      })
      .catch(() => {
        if (!mounted) return;
        setConfigured(false);
        setUrl(null);
      });
    return () => {
      mounted = false;
    };
  }, []);

  const handleClick = () => {
    if (configured && url) {
      window.open(url, '_blank', 'noopener,noreferrer');
    } else {
      setShowUnconfiguredNote((prev) => !prev);
    }
  };

  return (
    <div className="relative group shrink-0 flex flex-col items-end gap-1">
      <button
        type="button"
        onClick={handleClick}
        className="text-[10px] font-semibold text-[#172554] bg-[#E8F7F3] hover:bg-[#CCFBF1] border border-[#99F6E4] px-2 py-0.5 rounded-full shadow-2xs whitespace-nowrap transition-colors cursor-pointer"
      >
        Chat us on Telegram
      </button>

      <button
        id="floating-telegram-btn"
        type="button"
        onClick={handleClick}
        title={
          configured
            ? 'Chat with NalamAI on Telegram'
            : 'Telegram bot link not configured yet'
        }
        aria-label="Chat with NalamAI on Telegram"
        className={`w-10 h-10 rounded-full flex items-center justify-center shadow-sm transition-all duration-150 cursor-pointer border ${
          configured
            ? 'bg-[#172554] hover:bg-[#0F9D8A] text-white border-[#172554] hover:border-[#0F9D8A] hover:scale-105'
            : 'bg-[#E8F7F3] hover:bg-[#CCFBF1] text-[#0F9D8A] border-[#99F6E4]'
        }`}
      >
        <TelegramIcon className="w-5 h-5" />
      </button>

      {/* Desktop hover tooltip */}
      <span
        role="tooltip"
        className="pointer-events-none opacity-0 group-hover:opacity-100 transition-opacity duration-150 hidden sm:block absolute right-0 bottom-16 z-30 whitespace-nowrap rounded-lg bg-[#172554] text-white text-[11px] font-medium px-2.5 py-1 shadow-md"
      >
        {configured ? 'Chat with NalamAI on Telegram' : 'Telegram bot link not configured'}
      </span>

      {/* Click popover when unconfigured */}
      {!configured && showUnconfiguredNote && (
        <div className="absolute right-0 bottom-16 z-30 w-56 rounded-xl bg-white border border-[#E2E8F0] shadow-lg p-2.5 text-[11px] text-[#475569]">
          Telegram bot username is not configured yet. Set <code className="font-mono text-[#172554]">TELEGRAM_BOT_USERNAME</code> or <code className="font-mono text-[#172554]">VITE_TELEGRAM_BOT_URL</code>.
        </div>
      )}
    </div>
  );
};

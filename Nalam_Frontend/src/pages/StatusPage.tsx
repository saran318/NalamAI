import React from 'react';
import { AlertTriangle, Home, RefreshCw, Wrench } from 'lucide-react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

interface StatusPageProps {
  statusCode: 500 | 503;
  isRetrying?: boolean;
  onRetry: () => void;
}

export const StatusPage: React.FC<StatusPageProps> = ({ statusCode, isRetrying = false, onRetry }) => {
  const { language } = useLanguage();
  const isMaintenance = statusCode === 503;
  const Icon = isMaintenance ? Wrench : AlertTriangle;

  return (
    <article className="mx-auto flex w-full max-w-2xl flex-1 flex-col items-center justify-center py-12 text-center">
      <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-[#E8F7F3] text-[#0F9D8A]">
        <Icon className="h-8 w-8" aria-hidden="true" />
      </div>
      <p className="text-sm font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{statusCode}</p>
      <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554]">
        {isMaintenance
          ? pageText(language, 'Service unavailable', 'சேவை தற்போது கிடைக்கவில்லை')
          : pageText(language, 'Something went wrong', 'ஏதோ தவறு ஏற்பட்டது')}
      </h1>
      <p className="mt-3 max-w-lg text-sm leading-6 text-[#475569]">
        {isMaintenance
          ? pageText(language, 'The service may be temporarily unavailable or undergoing maintenance. Please try again shortly.', 'சேவை தற்காலிகமாகக் கிடைக்காமல் இருக்கலாம் அல்லது பராமரிப்பில் இருக்கலாம். சிறிது நேரம் கழித்து மீண்டும் முயற்சிக்கவும்.')
          : pageText(language, 'The request could not be completed. Please retry, or return to the NalamAI home page.', 'கோரிக்கையை நிறைவேற்ற முடியவில்லை. மீண்டும் முயற்சிக்கவும் அல்லது நலம் AI முகப்புக்குச் செல்லவும்.')}
      </p>
      <div className="mt-6 flex flex-wrap justify-center gap-3">
        <button type="button" onClick={onRetry} disabled={isRetrying} className="inline-flex min-h-11 items-center gap-2 rounded-xl bg-[#0F9D8A] px-4 py-2 font-semibold text-white hover:bg-[#0C8575] disabled:cursor-wait disabled:opacity-70">
          <RefreshCw className={`h-4 w-4 ${isRetrying ? 'animate-spin' : ''}`} aria-hidden="true" />
          {isRetrying ? pageText(language, 'Checking…', 'சரிபார்க்கிறது…') : pageText(language, 'Retry', 'மீண்டும் முயற்சிக்கவும்')}
        </button>
        <a href="/" className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-[#CBD5E1] bg-white px-4 py-2 font-semibold text-[#172554] hover:bg-[#F8FAFC]">
          <Home className="h-4 w-4" aria-hidden="true" />
          {pageText(language, 'Back to Home', 'முகப்புக்குத் திரும்பு')}
        </a>
      </div>
    </article>
  );
};

import React from 'react';
import { Home, SearchX } from 'lucide-react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

export const NotFoundPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto flex w-full max-w-2xl flex-1 flex-col items-center justify-center py-12 text-center">
      <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-[#E8F7F3] text-[#0F9D8A]">
        <SearchX className="h-8 w-8" aria-hidden="true" />
      </div>
      <p className="text-sm font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">404</p>
      <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554]">{pageText(language, 'Page not found', 'பக்கம் கிடைக்கவில்லை')}</h1>
      <p className="mt-3 text-sm leading-6 text-[#475569]">{pageText(language, 'This address does not match a NalamAI page.', 'இந்த முகவரி நலம் AI பக்கத்துடன் பொருந்தவில்லை.')}</p>
      <a href="/" className="mt-6 inline-flex min-h-11 items-center gap-2 rounded-xl bg-[#0F9D8A] px-4 py-2 font-semibold text-white hover:bg-[#0C8575]">
        <Home className="h-4 w-4" aria-hidden="true" />
        {pageText(language, 'Back to Home', 'முகப்புக்குத் திரும்பு')}
      </a>
    </article>
  );
};

import React from 'react';
import { ExternalLink } from 'lucide-react';
import { VERIFIED_SOURCES } from '../data/verifiedSources';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

export const CreditsPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto w-full max-w-4xl space-y-5">
      <header>
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{pageText(language, 'Evidence and attribution', 'ஆதாரங்கள் மற்றும் அங்கீகாரம்')}</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">{pageText(language, 'Credits & Sources', 'நன்றிகள் மற்றும் தகவல் மூலங்கள்')}</h1>
        <p className="mt-3 max-w-2xl text-sm leading-7 text-[#475569]">{pageText(language, 'These are the WHO and NHS references included in the NalamAI knowledge base. Open the source publisher’s page for its current guidance.', 'நலம் AI அறிவுத் தளத்தில் உள்ள WHO மற்றும் NHS ஆதாரங்கள் இவை. புதுப்பிக்கப்பட்ட வழிகாட்டுதல்களுக்கு மூல நிறுவனத்தின் பக்கத்தைத் திறக்கவும்.')}</p>
      </header>
      <ul className="grid gap-3 sm:grid-cols-2">
        {VERIFIED_SOURCES.map((source) => (
          <li key={source.url} className="rounded-2xl border border-[#E2E8F0] bg-white p-4">
            <p className="text-xs font-bold uppercase tracking-wide text-[#0F9D8A]">{source.publisher}</p>
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-1 inline-flex min-h-11 items-center gap-2 font-semibold leading-5 text-[#172554] underline decoration-[#CBD5E1] underline-offset-4 hover:text-[#0F9D8A]"
            >
              <span className="break-words">{source.title}</span>
              <ExternalLink className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="sr-only">{pageText(language, '(opens in a new tab)', '(புதிய தாவலில் திறக்கும்)')}</span>
            </a>
          </li>
        ))}
      </ul>
    </article>
  );
};

import React from 'react';
import { Gauge, HardDrive, MessageSquareText, Timer, Waves } from 'lucide-react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

const LIMITS = [
  {
    icon: Gauge,
    value: '30',
    unitEn: 'chat requests per minute per IP',
    unitTa: 'ஒரு IP-க்கு நிமிடத்திற்கு உரையாடல் கோரிக்கைகள்',
  },
  {
    icon: MessageSquareText,
    value: '2,000',
    unitEn: 'characters maximum per message',
    unitTa: 'ஒரு செய்திக்கு அதிகபட்ச எழுத்துகள்',
  },
  {
    icon: HardDrive,
    value: '65,536 bytes',
    unitEn: 'maximum request payload (64 KB)',
    unitTa: 'கோரிக்கைத் தரவின் அதிகபட்ச அளவு (64 KB)',
  },
  {
    icon: Timer,
    value: '120 seconds',
    unitEn: 'configured Gunicorn timeout; Nginx stream proxy timeout when used',
    unitTa: 'அமைக்கப்பட்ட Gunicorn நேர வரம்பு; Nginx ஸ்ட்ரீம் ப்ராக்ஸி பயன்படுத்தினால் அதன் நேர வரம்பு',
  },
  {
    icon: Waves,
    value: '5',
    unitEn: 'RAG context chunks (top_k)',
    unitTa: 'RAG சூழல் தகவல் துண்டுகள் (top_k)',
  },
];

export const LimitsPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto w-full max-w-4xl space-y-5">
      <header>
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">{pageText(language, 'Current configuration', 'தற்போதைய அமைப்பு')}</p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">{pageText(language, 'Usage Limits', 'பயன்பாட்டு வரம்புகள்')}</h1>
        <p className="mt-3 text-sm leading-7 text-[#475569]">{pageText(language, 'These values reflect the project’s current backend and deployment configuration. They may change when operators update configuration.', 'தற்போதைய பின்தள மற்றும் deployment அமைப்பில் உள்ள மதிப்புகள் இவை. நிர்வாகிகள் அமைப்பை மாற்றும்போது இவை மாறலாம்.')}</p>
      </header>
      <dl className="grid gap-3 sm:grid-cols-2">
        {LIMITS.map(({ icon: Icon, value, unitEn, unitTa }) => (
          <div key={value} className="rounded-2xl border border-[#E2E8F0] bg-white p-5">
            <Icon className="mb-3 h-5 w-5 text-[#0F9D8A]" aria-hidden="true" />
            <dt className="text-2xl font-extrabold tracking-tight text-[#172554]">{value}</dt>
            <dd className="mt-1 text-sm leading-6 text-[#475569]">{pageText(language, unitEn, unitTa)}</dd>
          </div>
        ))}
      </dl>
      <p className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-xs leading-5 text-amber-900">
        {pageText(language, 'The request-rate limiter is in-memory and keyed by client IP on the backend process. Effective limits may depend on the deployment and proxy configuration.', 'கோரிக்கை வரம்பு பின்தள செயல்முறையில் நினைவகத்தில் IP அடிப்படையில் கணக்கிடப்படுகிறது. நடைமுறை வரம்புகள் deployment மற்றும் proxy அமைப்பைப் பொறுத்திருக்கலாம்.')}
      </p>
    </article>
  );
};

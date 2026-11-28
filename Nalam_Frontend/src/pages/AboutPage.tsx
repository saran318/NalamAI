import React from 'react';
import { BookOpen, Languages, MessageCircle, ShieldCheck } from 'lucide-react';
import { useLanguage } from '../i18n/useTranslation';
import { pageText } from './pageText';

const FEATURES = [
  {
    icon: Languages,
    title: ['English and Tamil', 'ஆங்கிலம் மற்றும் தமிழ்'],
    body: [
      'Ask questions and explore public-health guidance in either language.',
      'ஆங்கிலம் அல்லது தமிழில் கேள்விகள் கேட்டு பொது சுகாதார வழிகாட்டுதல்களைப் பெறலாம்.',
    ],
  },
  {
    icon: BookOpen,
    title: ['Retrieval-augmented answers', 'தகவல் மீட்பு அடிப்படையிலான பதில்கள்'],
    body: [
      'The backend retrieves relevant entries from a ChromaDB knowledge base to ground responses.',
      'பதில்களுக்கு ஆதாரமாக ChromaDB அறிவுத் தளத்திலிருந்து தொடர்புடைய தகவல்களைப் பின்தளம் மீட்டெடுக்கிறது.',
    ],
  },
  {
    icon: ShieldCheck,
    title: ['Model fallback', 'மாற்று AI மாதிரி'],
    body: [
      'Gemini is tried first; the configured provider flow can fall back to Groq if Gemini attempts fail.',
      'முதலில் Gemini முயற்சிக்கப்படுகிறது; அது தோல்வியுற்றால் அமைக்கப்பட்ட நடைமுறை Groq-ஐ மாற்றாகப் பயன்படுத்தலாம்.',
    ],
  },
  {
    icon: MessageCircle,
    title: ['Telegram bot', 'டெலிகிராம் பாட்'],
    body: [
      'A Telegram bot is available when configured. The website can show its public link.',
      'அமைக்கப்பட்டிருந்தால் டெலிகிராம் பாட் கிடைக்கும்; இணையதளம் அதன் பொது இணைப்பைக் காட்டலாம்.',
    ],
  },
];

export const AboutPage: React.FC = () => {
  const { language } = useLanguage();
  return (
    <article className="mx-auto w-full max-w-3xl space-y-6">
      <header className="space-y-2">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#0F9D8A]">
          {pageText(language, 'About NalamAI', 'நலம் AI பற்றி')}
        </p>
        <h1 className="text-3xl font-extrabold tracking-tight text-[#172554] sm:text-4xl">
          {pageText(language, 'Public health guidance in two languages', 'இரண்டு மொழிகளில் பொது சுகாதார வழிகாட்டுதல்')}
        </h1>
        <p className="max-w-2xl text-sm leading-7 text-[#475569] sm:text-base">
          {pageText(
            language,
            'NalamAI is a bilingual English and Tamil public-health RAG assistant. It retrieves relevant information from its knowledge base and uses an AI model to form a response; it is an information tool, not a clinical service.',
            'நலம் AI என்பது ஆங்கிலம் மற்றும் தமிழில் செயல்படும் பொது சுகாதார RAG உதவியாளர். அறிவுத் தளத்திலிருந்து தொடர்புடைய தகவல்களை மீட்டு AI மாதிரியின் மூலம் பதிலை உருவாக்குகிறது; இது தகவல் கருவி மட்டுமே, மருத்துவச் சேவை அல்ல.',
          )}
        </p>
      </header>
      <section aria-label={pageText(language, 'How NalamAI works', 'நலம் AI செயல்படும் முறை')} className="grid gap-3 sm:grid-cols-2">
        {FEATURES.map(({ icon: Icon, title, body }) => (
          <div key={title[0]} className="rounded-2xl border border-[#E2E8F0] bg-white p-5">
            <Icon className="mb-3 h-5 w-5 text-[#0F9D8A]" aria-hidden="true" />
            <h2 className="font-bold text-[#172554]">{pageText(language, title[0], title[1])}</h2>
            <p className="mt-2 text-sm leading-6 text-[#475569]">{pageText(language, body[0], body[1])}</p>
          </div>
        ))}
      </section>
      <aside className="rounded-2xl border border-[#CCFBF1] bg-[#E8F7F3] p-4 text-sm leading-6 text-[#134E4A]">
        {pageText(
          language,
          'Use NalamAI for general awareness. For personal medical decisions, contact a qualified healthcare professional; in an emergency in India, call 108.',
          'பொது விழிப்புணர்வுக்காக நலம் AI-ஐப் பயன்படுத்துங்கள். தனிப்பட்ட மருத்துவ முடிவுகளுக்கு தகுதியான சுகாதார நிபுணரை அணுகவும்; இந்தியாவில் அவசரநிலைக்கு 108-ஐ அழைக்கவும்.',
        )}
      </aside>
    </article>
  );
};

import type { Language } from '../types';

export function pageText(language: Language, english: string, tamil: string): string {
  return language === 'ta' ? tamil : english;
}

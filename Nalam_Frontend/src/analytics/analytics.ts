export type AnalyticsConsent = 'missing' | 'granted' | 'revoked';

export type AnalyticsEventName =
  | 'page_viewed'
  | 'language_changed'
  | 'feature_used'
  | 'health_interest_category_selected'
  | 'chat_started'
  | 'chat_response_received'
  | 'chat_error'
  | 'navigation_selected';

export interface PageViewedPayload {
  page: 'home' | 'chat' | 'disclaimer' | 'settings';
}

export interface LanguageChangedPayload {
  language: 'en' | 'ta';
}

export interface FeatureUsedPayload {
  feature: 'chat' | 'quick_action' | 'saved_content' | 'language' | 'navigation';
}

export interface HealthInterestCategoryPayload {
  category: 'general' | 'prevention' | 'symptoms' | 'treatment' | 'other';
}

export interface ChatStartedPayload {
  surface: 'chat';
}

export interface ChatResponseReceivedPayload {
  status: 'success' | 'fallback' | 'timeout';
  source_count: '0' | '1-3' | '4_plus';
}

export interface ChatErrorPayload {
  error_code: 'network' | 'validation' | 'provider' | 'unknown';
}

export interface NavigationSelectedPayload {
  destination: 'home' | 'chat' | 'topics' | 'saved' | 'disclaimer' | 'about';
}

export type AnalyticsPayload =
  | PageViewedPayload
  | LanguageChangedPayload
  | FeatureUsedPayload
  | HealthInterestCategoryPayload
  | ChatStartedPayload
  | ChatResponseReceivedPayload
  | ChatErrorPayload
  | NavigationSelectedPayload;

export type AnalyticsCaptureResult =
  | { accepted: false; reason: 'unknown_event' | 'unexpected_property' | 'invalid_property' | 'missing_consent' | 'consent_revoked' | 'transmission_disabled' }
  | { accepted: false; reason: 'sensitive_data'; property: string }
  | { accepted: true; eventName: AnalyticsEventName };

const CONSENT_STORAGE_KEY = 'nalam.analytics.consent';
const CONSENT_GRANTED_VALUE = 'granted';
const CONSENT_REVOKED_VALUE = 'revoked';

// Deliberately constant. There is intentionally no PostHog adapter or network path.
export const ANALYTICS_TRANSMISSION_ENABLED = false;

const SENSITIVE_PROPERTY_NAMES = [
  'message',
  'messages',
  'question',
  'query',
  'prompt',
  'text',
  'chat',
  'disease',
  'disease_name',
  'topic',
  'topic_id',
  'medicine',
  'medicine_name',
  'dosage',
  'prescription',
  'image',
  'file',
  'filename',
  'ocr',
  'extracted',
  'symptom',
  'diagnosis',
  'health_data',
  'personal',
  'email',
  'phone',
  'address',
  'name',
] as const;

const ALLOWED_PROPERTIES: Readonly<Record<AnalyticsEventName, readonly string[]>> = {
  page_viewed: ['page'],
  language_changed: ['language'],
  feature_used: ['feature'],
  health_interest_category_selected: ['category'],
  chat_started: ['surface'],
  chat_response_received: ['status', 'source_count'],
  chat_error: ['error_code'],
  navigation_selected: ['destination'],
};

export const ANALYTICS_EVENT_ALLOWLIST: Readonly<
  Record<AnalyticsEventName, readonly string[]>
> = Object.freeze({
  page_viewed: Object.freeze([...ALLOWED_PROPERTIES.page_viewed]),
  language_changed: Object.freeze([...ALLOWED_PROPERTIES.language_changed]),
  feature_used: Object.freeze([...ALLOWED_PROPERTIES.feature_used]),
  health_interest_category_selected: Object.freeze([
    ...ALLOWED_PROPERTIES.health_interest_category_selected,
  ]),
  chat_started: Object.freeze([...ALLOWED_PROPERTIES.chat_started]),
  chat_response_received: Object.freeze([
    ...ALLOWED_PROPERTIES.chat_response_received,
  ]),
  chat_error: Object.freeze([...ALLOWED_PROPERTIES.chat_error]),
  navigation_selected: Object.freeze([...ALLOWED_PROPERTIES.navigation_selected]),
});

const ALLOWED_VALUES: Readonly<
  Record<AnalyticsEventName, Readonly<Record<string, readonly string[]>>>
> = {
  page_viewed: { page: ['home', 'chat', 'disclaimer', 'settings'] },
  language_changed: { language: ['en', 'ta'] },
  feature_used: { feature: ['chat', 'quick_action', 'saved_content', 'language', 'navigation'] },
  health_interest_category_selected: {
    category: ['general', 'prevention', 'symptoms', 'treatment', 'other'],
  },
  chat_started: { surface: ['chat'] },
  chat_response_received: {
    status: ['success', 'fallback', 'timeout'],
    source_count: ['0', '1-3', '4_plus'],
  },
  chat_error: { error_code: ['network', 'validation', 'provider', 'unknown'] },
  navigation_selected: {
    destination: ['home', 'chat', 'topics', 'saved', 'disclaimer', 'about'],
  },
};

export function getAnalyticsConsent(): AnalyticsConsent {
  try {
    const value = window.localStorage.getItem(CONSENT_STORAGE_KEY);
    if (value === CONSENT_GRANTED_VALUE) return 'granted';
    if (value === null) return 'missing';
    if (value === CONSENT_REVOKED_VALUE) return 'revoked';
    return 'missing';
  } catch {
    return 'missing';
  }
}

export function setAnalyticsConsent(consent: 'granted' | 'revoked'): void {
  try {
    if (consent === 'granted') {
      window.localStorage.setItem(CONSENT_STORAGE_KEY, CONSENT_GRANTED_VALUE);
    } else {
      window.localStorage.setItem(CONSENT_STORAGE_KEY, CONSENT_REVOKED_VALUE);
    }
  } catch {
    // Consent remains unavailable. All capture is fail-safe.
  }
}

export function revokeAnalyticsConsent(): void {
  setAnalyticsConsent('revoked');
}

function isSensitivePropertyName(propertyName: string): boolean {
  const normalized = propertyName.toLowerCase().replace(/[\s-]+/g, '_');
  return SENSITIVE_PROPERTY_NAMES.some(
    (name) => normalized === name || normalized.includes(name),
  );
}

export function hasSensitiveAnalyticsPayload(payload: object): boolean {
  return Reflect.ownKeys(payload).some((key) => {
    if (typeof key !== 'string') return true;
    const propertyName = key;
    const descriptor = Object.getOwnPropertyDescriptor(payload, propertyName);
    if (!descriptor || !('value' in descriptor)) return true;
    const value = descriptor.value;
    if (isSensitivePropertyName(propertyName)) return true;
    if (typeof value === 'string') {
      const normalized = value.trim().toLowerCase();
      if (normalized.length > 100) return true;
      if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(normalized)) return true;
      if (/(?:https?:\/\/|www\.)/.test(normalized)) return true;
      if (/\b(?:\+?\d[\d\s().-]{7,}\d)\b/.test(normalized)) return true;
    }
    return false;
  });
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function validatePayload(
  eventName: AnalyticsEventName,
  payload: AnalyticsPayload,
): AnalyticsCaptureResult | null {
  if (!isRecord(payload)) {
    return { accepted: false, reason: 'invalid_property' };
  }

  const keys = Reflect.ownKeys(payload);
  const allowedProperties = ALLOWED_PROPERTIES[eventName];

  const entries: Array<[string, unknown]> = [];
  for (const key of keys) {
    if (typeof key !== 'string') {
      return { accepted: false, reason: 'unexpected_property' };
    }

    const descriptor = Object.getOwnPropertyDescriptor(payload, key);
    if (!descriptor || !('value' in descriptor)) {
      return { accepted: false, reason: 'invalid_property' };
    }

    const propertyName = key;
    const value = descriptor.value;
    if (isSensitivePropertyName(propertyName)) {
      return { accepted: false, reason: 'sensitive_data', property: propertyName };
    }
    if (!allowedProperties.includes(propertyName)) {
      return { accepted: false, reason: 'unexpected_property' };
    }
    entries.push([propertyName, value]);
  }

  if (entries.length !== allowedProperties.length) {
    return { accepted: false, reason: 'invalid_property' };
  }

  if (hasSensitiveAnalyticsPayload(payload)) {
    const propertyName = entries.find(([name]) => isSensitivePropertyName(name))?.[0] ?? 'unknown';
    return { accepted: false, reason: 'sensitive_data', property: propertyName };
  }

  for (const [propertyName, value] of entries) {
    const allowedValues = ALLOWED_VALUES[eventName][propertyName];
    if (
      typeof value !== 'string'
      || allowedValues === undefined
      || !allowedValues.includes(value)
    ) {
      return { accepted: false, reason: 'invalid_property' };
    }
  }

  return null;
}

export function trackAnalyticsEvent(
  eventName: string,
  payload: AnalyticsPayload,
): AnalyticsCaptureResult {
  if (!Object.prototype.hasOwnProperty.call(ALLOWED_PROPERTIES, eventName)) {
    return { accepted: false, reason: 'unknown_event' };
  }

  const typedEventName = eventName as AnalyticsEventName;
  const validationError = validatePayload(typedEventName, payload);
  if (validationError) return validationError;

  const consent = getAnalyticsConsent();
  if (consent === 'missing') {
    return { accepted: false, reason: 'missing_consent' };
  }
  if (consent === 'revoked') {
    return { accepted: false, reason: 'consent_revoked' };
  }

  // This module has no network sink and must remain non-transmitting.
  return { accepted: false, reason: 'transmission_disabled' };
}

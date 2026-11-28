import React from 'react';

export interface NalamLogoProps {
  /**
   * Size presets for different UI contexts while preserving image.png aspect ratio
   */
  size?: 'xs' | 'sm' | 'md' | 'lg';
  /**
   * Kept for backward-compatible prop calls; official logo renders unmodified /image.png
   */
  variant?: 'brand' | 'subtle' | 'iconOnly';
  className?: string;
  iconClassName?: string;
  id?: string;
  alt?: string;
}

const SIZE_MAP: Record<NonNullable<NalamLogoProps['size']>, string> = {
  xs: 'h-5 w-auto max-w-[90px]',
  sm: 'h-7 w-auto max-w-[120px]',
  md: 'h-9 w-auto max-w-[160px] sm:h-10',
  lg: 'h-12 w-auto max-w-[210px]',
};

/**
 * NalamLogo - Official NalamAI Brand Mark (/image.png)
 * Preserves the exact original aspect ratio and transparency without distortion.
 */
export const NalamLogo: React.FC<NalamLogoProps> = ({
  size = 'md',
  className = '',
  iconClassName = '',
  id,
  alt = 'NalamAI Logo',
}) => {
  const sizeClass = SIZE_MAP[size] || SIZE_MAP.md;

  return (
    <span id={id} className={`inline-flex shrink-0 items-center justify-center ${className}`}>
      <img
        src="/image.png"
        alt={alt}
        className={`${sizeClass} object-contain select-none ${iconClassName}`}
        draggable={false}
      />
    </span>
  );
};

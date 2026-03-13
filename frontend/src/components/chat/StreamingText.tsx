/**
 * Streaming Text Component
 * Displays text with animated streaming effect
 */

'use client';

import React, { useState, useEffect, useRef } from 'react';

interface StreamingTextProps {
  text: string;
  speed?: number; // Characters per frame
  className?: string;
  onComplete?: () => void;
}

export function StreamingText({
  text,
  speed = 2,
  className = '',
  onComplete,
}: StreamingTextProps) {
  const [displayedText, setDisplayedText] = useState('');
  const indexRef = useRef(0);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    // Reset if text changes
    if (text !== displayedText && !text.startsWith(displayedText)) {
      indexRef.current = 0;
      setDisplayedText('');
    }

    // Clear existing interval
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
    }

    // If text is complete, show it all
    if (text === displayedText) {
      return;
    }

    // Stream the text
    intervalRef.current = setInterval(() => {
      if (indexRef.current < text.length) {
        const nextIndex = Math.min(indexRef.current + speed, text.length);
        setDisplayedText(text.slice(0, nextIndex));
        indexRef.current = nextIndex;
      } else {
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
        }
        if (onComplete) {
          onComplete();
        }
      }
    }, 16); // ~60 FPS

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [text, speed, onComplete, displayedText]);

  return (
    <span className={className}>
      {displayedText}
      {displayedText !== text && (
        <span className="inline-block w-1 h-4 ml-0.5 bg-current animate-pulse" />
      )}
    </span>
  );
}

/**
 * Static Text Component (for completed messages)
 */
export function StaticText({
  text,
  className = '',
}: {
  text: string;
  className?: string;
}) {
  return <span className={className}>{text}</span>;
}

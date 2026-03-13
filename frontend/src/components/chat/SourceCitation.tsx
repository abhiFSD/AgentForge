/**
 * Source Citation Component
 * Displays RAG sources with expand/collapse functionality
 */

'use client';

import React, { useState } from 'react';
import { Source } from '@/types/api';
import { FileText, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react';

interface SourceCitationProps {
  sources: Source[];
  onSourceClick?: (source: Source) => void;
  className?: string;
}

export function SourceCitation({
  sources,
  onSourceClick,
  className = '',
}: SourceCitationProps) {
  const [expanded, setExpanded] = useState(false);

  if (!sources || sources.length === 0) {
    return null;
  }

  // Deduplicate sources by file
  const uniqueSources = sources.reduce((acc, source) => {
    const existing = acc.find((s) => s.fileId === source.fileId);
    if (!existing || (source.score && source.score > (existing.score || 0))) {
      return [...acc.filter((s) => s.fileId !== source.fileId), source];
    }
    return acc;
  }, [] as Source[]);

  const displayedSources = expanded ? uniqueSources : uniqueSources.slice(0, 3);
  const hasMore = uniqueSources.length > 3;

  return (
    <div className={`mt-3 ${className}`}>
      <div className="flex items-center gap-2 mb-2">
        <FileText className="w-4 h-4 text-gray-500" />
        <span className="text-sm font-medium text-gray-700">
          Sources ({uniqueSources.length})
        </span>
      </div>

      <div className="space-y-2">
        {displayedSources.map((source, index) => (
          <SourceItem
            key={source.id || index}
            source={source}
            onClick={onSourceClick}
          />
        ))}
      </div>

      {hasMore && (
        <button
          onClick={() => setExpanded(!expanded)}
          className="mt-2 flex items-center gap-1 text-sm text-blue-600 hover:text-blue-700 transition-colors"
        >
          {expanded ? (
            <>
              <ChevronUp className="w-4 h-4" />
              Show less
            </>
          ) : (
            <>
              <ChevronDown className="w-4 h-4" />
              Show {uniqueSources.length - 3} more
            </>
          )}
        </button>
      )}
    </div>
  );
}

interface SourceItemProps {
  source: Source;
  onClick?: (source: Source) => void;
}

function SourceItem({ source, onClick }: SourceItemProps) {
  const [showSnippet, setShowSnippet] = useState(false);

  const handleClick = () => {
    if (onClick) {
      onClick(source);
    } else {
      setShowSnippet(!showSnippet);
    }
  };

  return (
    <div
      className="group px-3 py-2 bg-gray-50 hover:bg-gray-100 border border-gray-200 rounded-lg transition-all cursor-pointer"
      onClick={handleClick}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 min-w-0 flex-1">
          <FileText className="w-4 h-4 text-gray-500 flex-shrink-0" />
          <div className="min-w-0 flex-1">
            <div className="flex items-center gap-2">
              <span className="text-sm font-medium text-gray-900 truncate">
                {source.fileName}
              </span>
              {source.page && (
                <span className="text-xs text-gray-500 flex-shrink-0">
                  p. {source.page}
                </span>
              )}
            </div>
            {source.score && (
              <div className="mt-0.5">
                <div className="w-16 h-1 bg-gray-200 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-blue-500 rounded-full transition-all"
                    style={{ width: `${source.score * 100}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="flex items-center gap-1 flex-shrink-0">
          {source.url && (
            <ExternalLink className="w-4 h-4 text-gray-400 group-hover:text-gray-600 transition-colors" />
          )}
          <ChevronDown
            className={`w-4 h-4 text-gray-400 transition-transform ${
              showSnippet ? 'rotate-180' : ''
            }`}
          />
        </div>
      </div>

      {showSnippet && source.snippet && (
        <div className="mt-2 pt-2 border-t border-gray-200">
          <p className="text-xs text-gray-600 leading-relaxed">
            {source.snippet}
          </p>
        </div>
      )}
    </div>
  );
}

/**
 * Compact Source Badge (for inline display)
 */
export function SourceBadge({ source }: { source: Source }) {
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 bg-blue-100 text-blue-700 rounded-full text-xs font-medium">
      <FileText className="w-3 h-3" />
      {source.fileName}
      {source.page && <span className="text-blue-600">p.{source.page}</span>}
    </span>
  );
}

/**
 * Chat Input Component
 * Message input with file attachment support
 */

'use client';

import React, { useState, useRef, useCallback, KeyboardEvent } from 'react';
import { Send, Paperclip, X, Loader2, File } from 'lucide-react';
import { FileAttachment } from '@/types/api';

interface ChatInputProps {
  onSend: (message: string, attachments?: FileAttachment[]) => void;
  disabled?: boolean;
  loading?: boolean;
  placeholder?: string;
  allowFileUpload?: boolean;
  maxFiles?: number;
  maxFileSize?: number; // in bytes
  acceptedFileTypes?: string[];
  className?: string;
}

export function ChatInput({
  onSend,
  disabled = false,
  loading = false,
  placeholder = 'Type a message...',
  allowFileUpload = true,
  maxFiles = 5,
  maxFileSize = 10 * 1024 * 1024, // 10MB default
  acceptedFileTypes = ['.pdf', '.txt', '.doc', '.docx', '.csv', '.xlsx', '.md'],
  className = '',
}: ChatInputProps) {
  const [message, setMessage] = useState('');
  const [attachments, setAttachments] = useState<FileAttachment[]>([]);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  /**
   * Auto-resize textarea
   */
  const adjustTextareaHeight = useCallback(() => {
    const textarea = textareaRef.current;
    if (!textarea) return;

    textarea.style.height = 'auto';
    textarea.style.height = `${Math.min(textarea.scrollHeight, 200)}px`;
  }, []);

  /**
   * Handle message change
   */
  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value);
    adjustTextareaHeight();
    setError(null);
  };

  /**
   * Handle send
   */
  const handleSend = useCallback(() => {
    const trimmedMessage = message.trim();
    
    if (!trimmedMessage && attachments.length === 0) {
      return;
    }

    if (disabled || loading || uploading) {
      return;
    }

    onSend(trimmedMessage, attachments.length > 0 ? attachments : undefined);
    setMessage('');
    setAttachments([]);
    setError(null);
    
    // Reset textarea height
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  }, [message, attachments, disabled, loading, uploading, onSend]);

  /**
   * Handle keyboard shortcuts
   */
  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  /**
   * Handle file selection
   */
  const handleFileSelect = useCallback(
    async (e: React.ChangeEvent<HTMLInputElement>) => {
      const files = Array.from(e.target.files || []);
      
      if (files.length === 0) return;

      // Validate file count
      if (attachments.length + files.length > maxFiles) {
        setError(`Maximum ${maxFiles} files allowed`);
        return;
      }

      setError(null);
      setUploading(true);

      try {
        const newAttachments: FileAttachment[] = [];

        for (const file of files) {
          // Validate file size
          if (file.size > maxFileSize) {
            setError(`File "${file.name}" is too large. Maximum size: ${formatFileSize(maxFileSize)}`);
            continue;
          }

          // Create attachment object
          const attachment: FileAttachment = {
            id: `temp-${Date.now()}-${Math.random()}`,
            name: file.name,
            size: file.size,
            type: file.type,
            uploadProgress: 0,
          };

          newAttachments.push(attachment);

          // Simulate upload progress (in real app, upload to S3 here)
          // This would be replaced with actual file upload logic
          await simulateUpload(attachment);
        }

        setAttachments([...attachments, ...newAttachments]);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'File upload failed');
      } finally {
        setUploading(false);
        // Reset file input
        if (fileInputRef.current) {
          fileInputRef.current.value = '';
        }
      }
    },
    [attachments, maxFiles, maxFileSize]
  );

  /**
   * Remove attachment
   */
  const removeAttachment = (id: string) => {
    setAttachments(attachments.filter((a) => a.id !== id));
    setError(null);
  };

  /**
   * Trigger file input
   */
  const handleAttachClick = () => {
    fileInputRef.current?.click();
  };

  const canSend = (message.trim() || attachments.length > 0) && !disabled && !loading && !uploading;

  return (
    <div className={`bg-white border-t border-gray-200 ${className}`}>
      {/* Attachments Preview */}
      {attachments.length > 0 && (
        <div className="px-4 py-2 border-b border-gray-200">
          <div className="flex flex-wrap gap-2">
            {attachments.map((attachment) => (
              <AttachmentChip
                key={attachment.id}
                attachment={attachment}
                onRemove={() => removeAttachment(attachment.id)}
              />
            ))}
          </div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="px-4 py-2 bg-red-50 border-b border-red-200 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Input Area */}
      <div className="px-4 py-3 flex items-end gap-2">
        {/* File Upload Button */}
        {allowFileUpload && (
          <>
            <button
              onClick={handleAttachClick}
              disabled={disabled || loading || uploading}
              className="flex-shrink-0 p-2 hover:bg-gray-100 rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              title="Attach file"
            >
              {uploading ? (
                <Loader2 className="w-5 h-5 text-gray-500 animate-spin" />
              ) : (
                <Paperclip className="w-5 h-5 text-gray-500" />
              )}
            </button>
            <input
              ref={fileInputRef}
              type="file"
              multiple
              accept={acceptedFileTypes.join(',')}
              onChange={handleFileSelect}
              className="hidden"
            />
          </>
        )}

        {/* Textarea */}
        <textarea
          ref={textareaRef}
          value={message}
          onChange={handleChange}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          disabled={disabled || loading}
          rows={1}
          className="flex-1 resize-none bg-transparent border-none outline-none text-gray-900 placeholder-gray-400 disabled:opacity-50 min-h-[40px] max-h-[200px]"
          style={{ overflowY: 'auto' }}
        />

        {/* Send Button */}
        <button
          onClick={handleSend}
          disabled={!canSend}
          className={`flex-shrink-0 p-2 rounded-lg transition-all ${
            canSend
              ? 'bg-blue-500 hover:bg-blue-600 text-white'
              : 'bg-gray-200 text-gray-400 cursor-not-allowed'
          }`}
          title="Send message (Enter)"
        >
          {loading ? (
            <Loader2 className="w-5 h-5 animate-spin" />
          ) : (
            <Send className="w-5 h-5" />
          )}
        </button>
      </div>

      {/* Helper Text */}
      <div className="px-4 pb-2 text-xs text-gray-500">
        Press Enter to send, Shift+Enter for new line
      </div>
    </div>
  );
}

/**
 * Attachment Chip Component
 */
function AttachmentChip({
  attachment,
  onRemove,
}: {
  attachment: FileAttachment;
  onRemove: () => void;
}) {
  return (
    <div className="flex items-center gap-2 px-3 py-1.5 bg-gray-100 rounded-lg border border-gray-200">
      <File className="w-4 h-4 text-gray-500 flex-shrink-0" />
      <div className="flex-1 min-w-0">
        <div className="text-sm text-gray-900 truncate max-w-[200px]">
          {attachment.name}
        </div>
        <div className="text-xs text-gray-500">
          {formatFileSize(attachment.size)}
        </div>
      </div>
      <button
        onClick={onRemove}
        className="flex-shrink-0 p-0.5 hover:bg-gray-200 rounded transition-colors"
      >
        <X className="w-4 h-4 text-gray-500" />
      </button>
    </div>
  );
}

/**
 * Format file size
 */
function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/**
 * Simulate file upload (replace with real S3 upload)
 */
async function simulateUpload(attachment: FileAttachment): Promise<void> {
  return new Promise((resolve) => {
    setTimeout(resolve, 500);
  });
}

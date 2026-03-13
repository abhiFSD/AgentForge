'use client';

import { useState } from 'react';
import { ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';

const faqs = [
  {
    question: 'What makes AgentForge different from ChatGPT?',
    answer:
      'Unlike ChatGPT, AgentForge connects to YOUR data. Upload documents, connect databases, or link APIs. Each agent you create has access to specific knowledge and tools. ChatGPT has general knowledge; AgentForge knows YOUR stuff.',
  },
  {
    question: 'Can I use AgentForge in Hindi?',
    answer:
      'Yes! You can chat in Hindi, English, or mix both languages. We support Hindi natively and are adding more regional Indian languages soon.',
  },
  {
    question: 'How does the RAG (Retrieval Augmented Generation) work?',
    answer:
      'When you upload documents, we create vector embeddings for semantic search. When you ask a question, the AI finds relevant chunks from your documents and includes them as context. All answers include source citations.',
  },
  {
    question: 'Is my data secure?',
    answer:
      'Yes. Your data is encrypted at rest and in transit. Each workspace is isolated. You can revoke access anytime. We never use your data to train AI models.',
  },
  {
    question: 'What integrations do you support?',
    answer:
      'Google Calendar, Google Drive, Gmail, Notion, databases (PostgreSQL, MySQL), custom APIs, SSH servers, and more. Each integration can be connected to specific agents.',
  },
  {
    question: 'Can I try before buying?',
    answer:
      'Yes! The Free plan includes 20 messages per day forever. No credit card required. Upgrade anytime when you need more.',
  },
  {
    question: 'How do agents differ from each other?',
    answer:
      'Each agent can have different system prompts, access to different folders/documents, different tools, and different integrations. You can create a finance agent with access to expense reports, and a research agent with web search.',
  },
  {
    question: 'Do you have an API?',
    answer:
      'Yes! API access is available on Pro and Team plans. Use our API to integrate AgentForge agents into your own applications.',
  },
];

export function FAQ() {
  const [openIndex, setOpenIndex] = useState<number | null>(0);

  const toggleFAQ = (index: number) => {
    setOpenIndex(openIndex === index ? null : index);
  };

  return (
    <section className="bg-white py-16 md:py-24">
      <div className="container mx-auto px-4">
        {/* Section header */}
        <div className="mb-12 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl md:text-5xl">
            Frequently Asked Questions
          </h2>
          <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
            Everything you need to know about AgentForge
          </p>
        </div>

        {/* FAQ List */}
        <div className="mx-auto max-w-3xl divide-y divide-gray-200">
          {faqs.map((faq, index) => (
            <div key={index} className="py-5">
              <button
                onClick={() => toggleFAQ(index)}
                className="flex w-full items-start justify-between text-left"
              >
                <span className="text-lg font-semibold text-gray-900 pr-4">
                  {faq.question}
                </span>
                <ChevronDown
                  className={cn(
                    'h-6 w-6 flex-shrink-0 text-gray-500 transition-transform',
                    openIndex === index && 'rotate-180'
                  )}
                />
              </button>
              <div
                className={cn(
                  'overflow-hidden transition-all duration-300',
                  openIndex === index ? 'mt-4 max-h-96' : 'max-h-0'
                )}
              >
                <p className="text-gray-600 leading-relaxed">{faq.answer}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

import { Header } from '@/components/landing/Header';
import { Footer } from '@/components/landing/Footer';
import { PricingTable } from '@/components/pricing/PricingTable';
import { FeatureComparison } from '@/components/pricing/FeatureComparison';
import { Card } from '@/components/ui/card';
import { Check, HelpCircle } from 'lucide-react';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'Pricing - AgentForge',
  description:
    'Simple, transparent pricing for AgentForge. Start free with 20 messages/day. Upgrade to unlock unlimited agents, integrations, and more.',
  openGraph: {
    title: 'Pricing - AgentForge',
    description:
      'Simple, transparent pricing. Start free with 20 messages/day.',
    type: 'website',
    url: 'https://agentforge.com/pricing',
  },
};

const faqs = [
  {
    question: 'Can I change plans later?',
    answer:
      'Yes! You can upgrade or downgrade your plan at any time. Changes take effect immediately, and we\'ll prorate the charges.',
  },
  {
    question: 'What payment methods do you accept?',
    answer:
      'We accept all major credit cards (Visa, Mastercard, Amex), debit cards, and UPI payments. International cards are also supported.',
  },
  {
    question: 'Is there a free trial for paid plans?',
    answer:
      'Yes! All paid plans come with a 7-day free trial. No credit card required to start the trial.',
  },
  {
    question: 'What happens when I exceed my message limit?',
    answer:
      'On the Free plan, you\'ll need to wait until the next day or upgrade. On paid plans, you\'ll receive a notification when you\'re close to your limit.',
  },
  {
    question: 'Can I cancel anytime?',
    answer:
      'Absolutely! You can cancel your subscription at any time. You\'ll continue to have access until the end of your billing period.',
  },
  {
    question: 'Do you offer discounts for annual billing?',
    answer:
      'Yes! Save 20% by choosing annual billing instead of monthly. Contact us for custom enterprise pricing.',
  },
  {
    question: 'What\'s included in "integrations"?',
    answer:
      'Basic integrations include Google Calendar and Google Drive. Advanced integrations include Notion, Slack, WhatsApp. Pro plans get database connections (PostgreSQL, MySQL) and SSH access.',
  },
  {
    question: 'Is my data secure?',
    answer:
      'Yes. All data is encrypted at rest and in transit. We never use your data to train AI models. You can delete your data anytime.',
  },
];

export default function PricingPage() {
  return (
    <div className="flex min-h-screen flex-col">
      {/* Navigation */}
      <Header />

      {/* Hero Section */}
      <section className="bg-gradient-to-b from-primary-50 to-white py-16 md:py-24">
        <div className="container mx-auto px-4 text-center">
          <h1 className="mb-4 text-4xl font-bold tracking-tight text-gray-900 sm:text-5xl md:text-6xl">
            Simple, Transparent Pricing
          </h1>
          <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
            Start free with 20 messages per day. Upgrade as you grow. No hidden fees.
          </p>

          {/* Billing toggle - placeholder for now */}
          <div className="mt-8 inline-flex items-center gap-4 rounded-full bg-white p-1 shadow-sm border border-gray-200">
            <button className="rounded-full bg-primary-500 px-6 py-2 text-sm font-medium text-white">
              Monthly
            </button>
            <button className="rounded-full px-6 py-2 text-sm font-medium text-gray-600 hover:text-gray-900">
              Yearly <span className="ml-1 text-green-600">(Save 20%)</span>
            </button>
          </div>
        </div>
      </section>

      {/* Pricing Table */}
      <section className="py-16 bg-white">
        <div className="container mx-auto px-4">
          <PricingTable />
        </div>
      </section>

      {/* Feature Comparison */}
      <section className="bg-gray-50 py-16 md:py-24">
        <div className="container mx-auto px-4">
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl">
              Compare Plans
            </h2>
            <p className="mx-auto max-w-2xl text-lg text-gray-600">
              Detailed feature comparison across all plans
            </p>
          </div>

          <Card className="overflow-hidden">
            <FeatureComparison />
          </Card>
        </div>
      </section>

      {/* FAQ Section */}
      <section className="bg-white py-16 md:py-24">
        <div className="container mx-auto px-4">
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl">
              Frequently Asked Questions
            </h2>
            <p className="mx-auto max-w-2xl text-lg text-gray-600">
              Everything you need to know about pricing
            </p>
          </div>

          <div className="mx-auto max-w-3xl">
            <div className="space-y-6">
              {faqs.map((faq, index) => (
                <Card key={index} className="p-6">
                  <div className="flex items-start gap-4">
                    <div className="flex-shrink-0 rounded-lg bg-primary-50 p-2">
                      <HelpCircle className="h-5 w-5 text-primary-600" />
                    </div>
                    <div>
                      <h3 className="mb-2 text-lg font-semibold text-gray-900">
                        {faq.question}
                      </h3>
                      <p className="text-gray-600 leading-relaxed">{faq.answer}</p>
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          </div>

          {/* Still have questions? */}
          <div className="mt-12 text-center">
            <p className="mb-4 text-gray-600">Still have questions?</p>
            <Link href="/contact">
              <Button variant="outline">Contact Sales</Button>
            </Link>
          </div>
        </div>
      </section>

      {/* Trust Section */}
      <section className="border-t bg-gray-50 py-12">
        <div className="container mx-auto px-4">
          <div className="grid gap-8 md:grid-cols-3">
            <div className="text-center">
              <div className="mb-3 inline-flex items-center justify-center rounded-full bg-green-100 p-3">
                <Check className="h-6 w-6 text-green-600" />
              </div>
              <h3 className="mb-2 font-semibold text-gray-900">
                7-Day Free Trial
              </h3>
              <p className="text-sm text-gray-600">
                Try any paid plan risk-free for 7 days
              </p>
            </div>
            <div className="text-center">
              <div className="mb-3 inline-flex items-center justify-center rounded-full bg-blue-100 p-3">
                <Check className="h-6 w-6 text-blue-600" />
              </div>
              <h3 className="mb-2 font-semibold text-gray-900">
                Cancel Anytime
              </h3>
              <p className="text-sm text-gray-600">
                No long-term contracts or commitments
              </p>
            </div>
            <div className="text-center">
              <div className="mb-3 inline-flex items-center justify-center rounded-full bg-purple-100 p-3">
                <Check className="h-6 w-6 text-purple-600" />
              </div>
              <h3 className="mb-2 font-semibold text-gray-900">
                Secure Payments
              </h3>
              <p className="text-sm text-gray-600">
                All payments are encrypted and secure
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section className="bg-gradient-to-br from-primary-500 via-blue-500 to-purple-600 py-16 text-white">
        <div className="container mx-auto px-4 text-center">
          <h2 className="mb-4 text-3xl font-bold sm:text-4xl">
            Ready to get started?
          </h2>
          <p className="mx-auto mb-8 max-w-2xl text-lg text-primary-100">
            Join 1,000+ users building AI agents. Start free today.
          </p>
          <Link href="/signup">
            <Button size="lg" variant="secondary">
              Start Free Trial
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <Footer />
    </div>
  );
}

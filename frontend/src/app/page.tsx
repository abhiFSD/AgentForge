import { Header } from '@/components/landing/Header';
import { Hero } from '@/components/landing/Hero';
import { Features } from '@/components/landing/Features';
import { HowItWorks } from '@/components/landing/HowItWorks';
import { AgentShowcase } from '@/components/landing/AgentShowcase';
import { Testimonials } from '@/components/landing/Testimonials';
import { FAQ } from '@/components/landing/FAQ';
import { Footer } from '@/components/landing/Footer';
import { PricingTable } from '@/components/pricing/PricingTable';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'AgentForge - Your AI Team That Knows YOUR Stuff',
  description:
    'Create personalized AI agents with access to your documents, databases, and services. No coding required. Start free with 20 messages/day.',
  keywords: [
    'AI agents',
    'personalized AI',
    'RAG',
    'document AI',
    'Hindi AI',
    'AI for India',
    'custom chatbot',
    'AI assistant',
  ],
  openGraph: {
    title: 'AgentForge - Your AI Team That Knows YOUR Stuff',
    description:
      'Create personalized AI agents with access to your documents, databases, and services.',
    type: 'website',
    url: 'https://agentforge.com',
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: 'AgentForge',
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'AgentForge - Your AI Team That Knows YOUR Stuff',
    description:
      'Create personalized AI agents with access to your documents, databases, and services.',
    images: ['/og-image.png'],
  },
};

export default function LandingPage() {
  return (
    <div className="flex min-h-screen flex-col">
      {/* Navigation */}
      <Header />

      {/* Hero Section */}
      <Hero />

      {/* Features Section */}
      <Features />

      {/* How It Works Section */}
      <HowItWorks />

      {/* Agent Showcase Section */}
      <AgentShowcase />

      {/* Testimonials Section */}
      <Testimonials />

      {/* Pricing Preview Section */}
      <section className="bg-gray-50 py-16 md:py-24">
        <div className="container mx-auto px-4">
          <div className="mb-12 text-center">
            <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl md:text-5xl">
              Simple, Transparent Pricing
            </h2>
            <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
              Start free, upgrade as you grow
            </p>
          </div>

          <PricingTable />

          <div className="mt-12 text-center">
            <Link href="/pricing">
              <Button variant="outline" size="lg">
                View Detailed Comparison
              </Button>
            </Link>
          </div>
        </div>
      </section>

      {/* FAQ Section */}
      <FAQ />

      {/* Final CTA Section */}
      <section className="bg-gradient-to-br from-primary-500 via-blue-500 to-purple-600 py-16 text-white md:py-24">
        <div className="container mx-auto px-4 text-center">
          <h2 className="mb-4 text-3xl font-bold sm:text-4xl md:text-5xl">
            Ready to build your AI team?
          </h2>
          <p className="mx-auto mb-8 max-w-2xl text-lg text-primary-100 md:text-xl">
            Join 1,000+ users creating personalized AI agents. Start free, no credit card required.
          </p>
          <div className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
            <Link href="/signup">
              <Button size="lg" variant="secondary" className="w-full sm:w-auto">
                Get Started for Free
              </Button>
            </Link>
            <Link href="/pricing">
              <Button
                size="lg"
                variant="outline"
                className="w-full border-white text-white hover:bg-white/10 sm:w-auto"
              >
                View Pricing
              </Button>
            </Link>
          </div>
          <p className="mt-6 text-sm text-primary-100">
            20 free messages per day • No credit card required • Cancel anytime
          </p>
        </div>
      </section>

      {/* Footer */}
      <Footer />
    </div>
  );
}

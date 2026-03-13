'use client';

import { PlanCard } from './PlanCard';
import { Check } from 'lucide-react';

export interface PricingPlan {
  id: string;
  name: string;
  price: number;
  currency: string;
  interval: 'month' | 'year';
  description: string;
  features: string[];
  popular?: boolean;
  cta: string;
  current?: boolean;
}

const plans: PricingPlan[] = [
  {
    id: 'free',
    name: 'Free',
    price: 0,
    currency: '₹',
    interval: 'month',
    description: 'Perfect for trying out AgentForge',
    cta: 'Get Started',
    features: [
      '20 messages per day',
      '2 custom agents',
      '50 MB storage',
      '3 pre-built agents',
      'Basic integrations',
      'Community support',
    ],
  },
  {
    id: 'starter',
    name: 'Starter',
    price: 499,
    currency: '₹',
    interval: 'month',
    description: 'For individuals getting serious',
    cta: 'Start Free Trial',
    popular: true,
    features: [
      '500 messages per day',
      '10 custom agents',
      '5 GB storage',
      'All pre-built agents',
      'Standard integrations',
      'Email support',
      'Chat history',
    ],
  },
  {
    id: 'pro',
    name: 'Pro',
    price: 1499,
    currency: '₹',
    interval: 'month',
    description: 'For power users and professionals',
    cta: 'Start Free Trial',
    features: [
      'Unlimited messages',
      'Unlimited agents',
      '50 GB storage',
      'All pre-built agents',
      'Advanced integrations',
      'Database & SSH access',
      'API access',
      'Priority support',
      'Custom branding',
    ],
  },
  {
    id: 'team',
    name: 'Team',
    price: 3999,
    currency: '₹',
    interval: 'month',
    description: 'For teams and organizations',
    cta: 'Contact Sales',
    features: [
      'Everything in Pro',
      'Up to 10 team members',
      '200 GB shared storage',
      'Team workspace',
      'Role-based access',
      'Usage analytics',
      'SSO (coming soon)',
      'Dedicated support',
      'Custom contracts',
    ],
  },
];

interface PricingTableProps {
  currentPlan?: string;
  onSelectPlan?: (planId: string) => void;
}

export function PricingTable({ currentPlan, onSelectPlan }: PricingTableProps) {
  return (
    <div className="grid gap-8 lg:grid-cols-4 md:grid-cols-2">
      {plans.map((plan) => (
        <PlanCard
          key={plan.id}
          plan={plan}
          current={plan.id === currentPlan}
          onSelect={() => onSelectPlan?.(plan.id)}
        />
      ))}
    </div>
  );
}

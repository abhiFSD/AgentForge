'use client';

import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Check, Sparkles } from 'lucide-react';
import { cn } from '@/lib/utils';
import type { PricingPlan } from './PricingTable';

interface PlanCardProps {
  plan: PricingPlan;
  current?: boolean;
  onSelect?: () => void;
}

export function PlanCard({ plan, current, onSelect }: PlanCardProps) {
  return (
    <Card
      className={cn(
        'relative flex flex-col p-8 transition-all',
        plan.popular
          ? 'border-2 border-primary-500 shadow-xl scale-105'
          : 'border-gray-200 hover:border-primary-300 hover:shadow-lg',
        current && 'border-green-500'
      )}
    >
      {/* Popular badge */}
      {plan.popular && (
        <div className="absolute -top-4 left-1/2 -translate-x-1/2">
          <div className="flex items-center gap-1 rounded-full bg-gradient-to-r from-primary-500 to-blue-500 px-4 py-1 text-sm font-semibold text-white">
            <Sparkles className="h-4 w-4" />
            <span>Most Popular</span>
          </div>
        </div>
      )}

      {/* Current plan badge */}
      {current && (
        <div className="absolute -top-4 left-1/2 -translate-x-1/2">
          <div className="rounded-full bg-green-500 px-4 py-1 text-sm font-semibold text-white">
            Current Plan
          </div>
        </div>
      )}

      {/* Plan header */}
      <div className="mb-6">
        <h3 className="mb-2 text-2xl font-bold text-gray-900">{plan.name}</h3>
        <p className="text-sm text-gray-600">{plan.description}</p>
      </div>

      {/* Price */}
      <div className="mb-6">
        <div className="flex items-baseline gap-1">
          <span className="text-4xl font-bold text-gray-900">
            {plan.currency}
            {plan.price.toLocaleString('en-IN')}
          </span>
          <span className="text-gray-600">/{plan.interval}</span>
        </div>
        {plan.price === 0 && (
          <p className="mt-1 text-sm text-gray-500">Forever free</p>
        )}
      </div>

      {/* CTA Button */}
      <Button
        onClick={onSelect}
        variant={plan.popular ? 'default' : 'outline'}
        size="lg"
        className={cn('mb-8 w-full', current && 'opacity-50 cursor-not-allowed')}
        disabled={current}
      >
        {current ? 'Current Plan' : plan.cta}
      </Button>

      {/* Features list */}
      <ul className="space-y-3 flex-1">
        {plan.features.map((feature, index) => (
          <li key={index} className="flex items-start gap-3">
            <Check className="h-5 w-5 flex-shrink-0 text-green-600 mt-0.5" />
            <span className="text-sm text-gray-700">{feature}</span>
          </li>
        ))}
      </ul>
    </Card>
  );
}

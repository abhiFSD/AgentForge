import { Check, X } from 'lucide-react';
import { cn } from '@/lib/utils';

interface Feature {
  name: string;
  free: boolean | string;
  starter: boolean | string;
  pro: boolean | string;
  team: boolean | string;
}

const features: Feature[] = [
  {
    name: 'Messages per day',
    free: '20',
    starter: '500',
    pro: 'Unlimited',
    team: 'Unlimited',
  },
  {
    name: 'Custom agents',
    free: '2',
    starter: '10',
    pro: 'Unlimited',
    team: 'Unlimited',
  },
  {
    name: 'Storage',
    free: '50 MB',
    starter: '5 GB',
    pro: '50 GB',
    team: '200 GB',
  },
  {
    name: 'Pre-built agent templates',
    free: '3',
    starter: 'All',
    pro: 'All',
    team: 'All',
  },
  {
    name: 'Chat history',
    free: false,
    starter: true,
    pro: true,
    team: true,
  },
  {
    name: 'Basic integrations (Calendar, Drive)',
    free: true,
    starter: true,
    pro: true,
    team: true,
  },
  {
    name: 'Advanced integrations (Notion, Slack)',
    free: false,
    starter: true,
    pro: true,
    team: true,
  },
  {
    name: 'Database connections',
    free: false,
    starter: false,
    pro: true,
    team: true,
  },
  {
    name: 'SSH server access',
    free: false,
    starter: false,
    pro: true,
    team: true,
  },
  {
    name: 'API access',
    free: false,
    starter: false,
    pro: true,
    team: true,
  },
  {
    name: 'Team members',
    free: '1',
    starter: '1',
    pro: '1',
    team: 'Up to 10',
  },
  {
    name: 'Team workspace',
    free: false,
    starter: false,
    pro: false,
    team: true,
  },
  {
    name: 'Role-based access control',
    free: false,
    starter: false,
    pro: false,
    team: true,
  },
  {
    name: 'Usage analytics',
    free: false,
    starter: false,
    pro: true,
    team: true,
  },
  {
    name: 'Custom branding',
    free: false,
    starter: false,
    pro: true,
    team: true,
  },
  {
    name: 'Support',
    free: 'Community',
    starter: 'Email',
    pro: 'Priority',
    team: 'Dedicated',
  },
];

function FeatureCell({ value }: { value: boolean | string }) {
  if (typeof value === 'boolean') {
    return value ? (
      <Check className="h-5 w-5 text-green-600 mx-auto" />
    ) : (
      <X className="h-5 w-5 text-gray-300 mx-auto" />
    );
  }
  return <span className="text-sm text-gray-900 font-medium">{value}</span>;
}

export function FeatureComparison() {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse">
        <thead>
          <tr className="border-b-2 border-gray-200">
            <th className="px-6 py-4 text-left text-sm font-semibold text-gray-900">
              Feature
            </th>
            <th className="px-6 py-4 text-center text-sm font-semibold text-gray-900">
              Free
            </th>
            <th className="px-6 py-4 text-center text-sm font-semibold text-gray-900 bg-primary-50">
              Starter
            </th>
            <th className="px-6 py-4 text-center text-sm font-semibold text-gray-900">
              Pro
            </th>
            <th className="px-6 py-4 text-center text-sm font-semibold text-gray-900">
              Team
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200">
          {features.map((feature, index) => (
            <tr
              key={feature.name}
              className={cn(
                'transition-colors hover:bg-gray-50',
                index % 2 === 0 && 'bg-white'
              )}
            >
              <td className="px-6 py-4 text-sm text-gray-900">
                {feature.name}
              </td>
              <td className="px-6 py-4 text-center">
                <FeatureCell value={feature.free} />
              </td>
              <td className="px-6 py-4 text-center bg-primary-50/50">
                <FeatureCell value={feature.starter} />
              </td>
              <td className="px-6 py-4 text-center">
                <FeatureCell value={feature.pro} />
              </td>
              <td className="px-6 py-4 text-center">
                <FeatureCell value={feature.team} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

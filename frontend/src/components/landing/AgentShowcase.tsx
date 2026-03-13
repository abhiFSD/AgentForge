import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { 
  FileText, 
  Calculator, 
  Calendar, 
  Globe, 
  Database, 
  Mail,
  ArrowRight 
} from 'lucide-react';

const prebuiltAgents = [
  {
    emoji: '📄',
    icon: FileText,
    name: 'PDF Analyzer',
    description: 'Extract data, summarize, and answer questions from PDF documents',
    category: 'Documents',
    gradient: 'from-blue-500 to-cyan-500',
  },
  {
    emoji: '💰',
    icon: Calculator,
    name: 'Finance Assistant',
    description: 'Track expenses, analyze budgets, and generate financial reports',
    category: 'Productivity',
    gradient: 'from-green-500 to-emerald-500',
  },
  {
    emoji: '📅',
    icon: Calendar,
    name: 'Calendar Manager',
    description: 'Schedule meetings, check availability, and manage events automatically',
    category: 'Productivity',
    gradient: 'from-purple-500 to-pink-500',
  },
  {
    emoji: '🌐',
    icon: Globe,
    name: 'Research Assistant',
    description: 'Search the web, summarize articles, and compile research',
    category: 'Research',
    gradient: 'from-orange-500 to-red-500',
  },
  {
    emoji: '🗄️',
    icon: Database,
    name: 'Database Query',
    description: 'Query databases in plain English, generate reports and visualizations',
    category: 'Data',
    gradient: 'from-indigo-500 to-purple-500',
  },
  {
    emoji: '✉️',
    icon: Mail,
    name: 'Email Assistant',
    description: 'Draft emails, summarize threads, and manage your inbox intelligently',
    category: 'Productivity',
    gradient: 'from-yellow-500 to-orange-500',
  },
];

export function AgentShowcase() {
  return (
    <section className="bg-white py-16 md:py-24">
      <div className="container mx-auto px-4">
        {/* Section header */}
        <div className="mb-12 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl md:text-5xl">
            Pre-built Agents
          </h2>
          <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
            Start instantly with ready-made agents for common tasks
          </p>
        </div>

        {/* Agents grid */}
        <div className="mx-auto grid max-w-6xl gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {prebuiltAgents.map((agent) => (
            <Card
              key={agent.name}
              className="group relative overflow-hidden border-gray-200 p-6 transition-all hover:border-primary-300 hover:shadow-lg cursor-pointer"
            >
              {/* Category badge */}
              <div className="absolute right-4 top-4 rounded-full bg-gray-100 px-2.5 py-1 text-xs font-medium text-gray-600">
                {agent.category}
              </div>

              {/* Emoji avatar */}
              <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-xl bg-gradient-to-br from-gray-50 to-gray-100 text-3xl">
                {agent.emoji}
              </div>

              {/* Content */}
              <h3 className="mb-2 text-lg font-semibold text-gray-900">
                {agent.name}
              </h3>
              <p className="mb-4 text-sm text-gray-600 leading-relaxed">
                {agent.description}
              </p>

              {/* Action hint */}
              <div className="flex items-center text-sm font-medium text-primary-600 opacity-0 transition-opacity group-hover:opacity-100">
                <span>Try this agent</span>
                <ArrowRight className="ml-1 h-4 w-4" />
              </div>

              {/* Hover gradient border */}
              <div className={`absolute inset-x-0 bottom-0 h-1 bg-gradient-to-r opacity-0 transition-opacity group-hover:opacity-100 ${agent.gradient}`} />
            </Card>
          ))}
        </div>

        {/* View all button */}
        <div className="mt-12 text-center">
          <Link href="/signup">
            <Button size="lg" variant="outline">
              View All Templates
              <ArrowRight className="ml-2 h-4 w-4" />
            </Button>
          </Link>
        </div>
      </div>
    </section>
  );
}

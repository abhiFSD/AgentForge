import { Card } from '@/components/ui/card';
import { 
  Bot, 
  FileText, 
  Globe, 
  Zap, 
  Database, 
  Shield,
  Search,
  Layers
} from 'lucide-react';

const features = [
  {
    icon: FileText,
    title: 'Your Documents, Your Data',
    description:
      'Upload PDFs, connect Google Drive, or link databases. Your AI agents search and understand YOUR content with accurate citations.',
    gradient: 'from-blue-500 to-cyan-500',
  },
  {
    icon: Bot,
    title: 'Custom AI Agents',
    description:
      'Create specialized agents for different tasks - PDF analysis, finance, scheduling. Each agent has unique knowledge and capabilities.',
    gradient: 'from-purple-500 to-pink-500',
  },
  {
    icon: Globe,
    title: 'Hindi & Regional Languages',
    description:
      'Chat in Hindi, English, or mix both. Built for India with full support for regional languages.',
    gradient: 'from-orange-500 to-red-500',
  },
  {
    icon: Zap,
    title: 'Powerful Integrations',
    description:
      'Connect Google Calendar, Gmail, databases, SSH servers, and custom APIs. Your agents can read and write data.',
    gradient: 'from-yellow-500 to-orange-500',
  },
  {
    icon: Search,
    title: 'RAG-Powered Search',
    description:
      'Vector search finds relevant information from your documents instantly. Every answer includes source citations.',
    gradient: 'from-green-500 to-emerald-500',
  },
  {
    icon: Shield,
    title: 'Secure & Private',
    description:
      'Your data is encrypted and isolated. You control access completely. Revoke permissions anytime.',
    gradient: 'from-indigo-500 to-blue-500',
  },
];

export function Features() {
  return (
    <section id="features" className="py-16 md:py-24 bg-white">
      <div className="container mx-auto px-4">
        {/* Section header */}
        <div className="mb-16 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl md:text-5xl">
            Everything you need
          </h2>
          <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
            From simple chatbots to complex automated workflows
          </p>
        </div>

        {/* Features grid */}
        <div className="mx-auto grid max-w-6xl gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((feature) => (
            <Card
              key={feature.title}
              className="group relative overflow-hidden border-gray-200 p-6 transition-all hover:border-primary-300 hover:shadow-lg"
            >
              {/* Icon with gradient background */}
              <div className="mb-4 inline-flex rounded-lg bg-gradient-to-br p-3 from-primary-50 to-blue-50">
                <feature.icon className="h-6 w-6 text-primary-600" />
              </div>

              {/* Content */}
              <h3 className="mb-2 text-xl font-semibold text-gray-900">
                {feature.title}
              </h3>
              <p className="text-gray-600 leading-relaxed">
                {feature.description}
              </p>

              {/* Hover effect */}
              <div className="absolute inset-x-0 bottom-0 h-1 bg-gradient-to-r opacity-0 transition-opacity group-hover:opacity-100 from-primary-500 to-blue-500" />
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}

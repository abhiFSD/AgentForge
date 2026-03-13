import { Upload, Wrench, Sparkles } from 'lucide-react';

const steps = [
  {
    number: '01',
    icon: Upload,
    title: 'Upload Your Knowledge',
    description:
      'Add documents, connect databases, or link APIs. Your data stays secure and private.',
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
  },
  {
    number: '02',
    icon: Wrench,
    title: 'Create an Agent',
    description:
      'Define personality, give access to data and tools. Or start with pre-built templates.',
    color: 'text-purple-600',
    bgColor: 'bg-purple-50',
  },
  {
    number: '03',
    icon: Sparkles,
    title: 'Chat & Automate',
    description:
      'Ask questions, get insights with citations, automate workflows. Your AI knows your context.',
    color: 'text-green-600',
    bgColor: 'bg-green-50',
  },
];

export function HowItWorks() {
  return (
    <section className="bg-gray-50 py-16 md:py-24">
      <div className="container mx-auto px-4">
        {/* Section header */}
        <div className="mb-16 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl md:text-5xl">
            How It Works
          </h2>
          <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
            Get started in 3 simple steps
          </p>
        </div>

        {/* Steps */}
        <div className="mx-auto max-w-5xl">
          <div className="grid gap-8 md:grid-cols-3">
            {steps.map((step, index) => (
              <div key={step.number} className="relative">
                {/* Connector line (desktop only) */}
                {index < steps.length - 1 && (
                  <div className="absolute left-1/2 top-16 hidden h-0.5 w-full bg-gradient-to-r from-gray-300 to-gray-200 md:block" />
                )}

                {/* Step card */}
                <div className="relative bg-white rounded-2xl border border-gray-200 p-8 shadow-sm transition-shadow hover:shadow-md">
                  {/* Step number */}
                  <div className="absolute -top-4 left-8 rounded-full bg-primary-500 px-3 py-1 text-sm font-bold text-white">
                    {step.number}
                  </div>

                  {/* Icon */}
                  <div className={`mb-4 inline-flex rounded-xl ${step.bgColor} p-3`}>
                    <step.icon className={`h-8 w-8 ${step.color}`} />
                  </div>

                  {/* Content */}
                  <h3 className="mb-3 text-xl font-semibold text-gray-900">
                    {step.title}
                  </h3>
                  <p className="text-gray-600 leading-relaxed">
                    {step.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

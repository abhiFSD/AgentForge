import { Card } from '@/components/ui/card';
import { Star } from 'lucide-react';

const testimonials = [
  {
    name: 'Priya Sharma',
    role: 'Freelance Consultant',
    avatar: '👩‍💼',
    rating: 5,
    text: 'AgentForge transformed how I manage client documents. I can instantly find answers from hundreds of PDFs. It\'s like having a research assistant 24/7.',
  },
  {
    name: 'Rahul Mehta',
    role: 'Small Business Owner',
    avatar: '👨‍💼',
    rating: 5,
    text: 'The database integration is a game-changer. I can query my sales data in plain Hindi and get instant reports. No more waiting for the tech team!',
  },
  {
    name: 'Anjali Desai',
    role: 'Content Creator',
    avatar: '✍️',
    rating: 5,
    text: 'I love the language support! I can chat in Hindi and English mixed together, just like I normally talk. The AI understands context perfectly.',
  },
];

export function Testimonials() {
  return (
    <section className="bg-gradient-to-b from-gray-50 to-white py-16 md:py-24">
      <div className="container mx-auto px-4">
        {/* Section header */}
        <div className="mb-12 text-center">
          <h2 className="mb-4 text-3xl font-bold tracking-tight text-gray-900 sm:text-4xl md:text-5xl">
            What Our Users Say
          </h2>
          <p className="mx-auto max-w-2xl text-lg text-gray-600 md:text-xl">
            Join 1,000+ users building AI agents
          </p>
        </div>

        {/* Testimonials grid */}
        <div className="mx-auto grid max-w-6xl gap-6 md:grid-cols-3">
          {testimonials.map((testimonial) => (
            <Card
              key={testimonial.name}
              className="border-gray-200 p-6 transition-shadow hover:shadow-lg"
            >
              {/* Rating */}
              <div className="mb-4 flex gap-0.5">
                {[...Array(testimonial.rating)].map((_, i) => (
                  <Star
                    key={i}
                    className="h-5 w-5 fill-yellow-400 text-yellow-400"
                  />
                ))}
              </div>

              {/* Testimonial text */}
              <p className="mb-6 text-gray-700 leading-relaxed">
                "{testimonial.text}"
              </p>

              {/* Author */}
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gradient-to-br from-primary-100 to-blue-100 text-2xl">
                  {testimonial.avatar}
                </div>
                <div>
                  <div className="font-semibold text-gray-900">
                    {testimonial.name}
                  </div>
                  <div className="text-sm text-gray-600">
                    {testimonial.role}
                  </div>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </section>
  );
}

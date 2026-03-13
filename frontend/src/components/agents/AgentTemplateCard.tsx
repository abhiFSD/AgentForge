/**
 * Agent Template Card Component
 * Display card for pre-built agent templates
 */

import { AgentTemplate } from '@/lib/agents-api';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Check, Sparkles, Lock } from 'lucide-react';
import { cn } from '@/lib/utils';

interface AgentTemplateCardProps {
  template: AgentTemplate;
  onActivate: (templateId: string) => void;
  activated?: boolean;
  isActivating?: boolean;
  className?: string;
}

export function AgentTemplateCard({
  template,
  onActivate,
  activated,
  isActivating,
  className,
}: AgentTemplateCardProps) {
  return (
    <Card
      className={cn(
        'relative flex flex-col p-6 hover:shadow-lg transition-all',
        activated && 'ring-2 ring-green-500',
        className
      )}
    >
      {/* Pro Badge */}
      {template.is_pro && (
        <div className="absolute top-4 right-4">
          <Badge className="bg-gradient-to-r from-yellow-500 to-orange-500 text-white">
            <Sparkles className="h-3 w-3 mr-1" />
            Pro
          </Badge>
        </div>
      )}

      {/* Avatar & Name */}
      <div className="flex items-center gap-4 mb-4">
        <div className="w-16 h-16 rounded-full bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center text-3xl">
          {template.avatar}
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="text-xl font-semibold text-gray-900">{template.name}</h3>
          <Badge variant="secondary" className="mt-1 text-xs">
            {template.category}
          </Badge>
        </div>
      </div>

      {/* Description */}
      <p className="text-sm text-gray-600 mb-4 line-clamp-3 flex-1">
        {template.description}
      </p>

      {/* Tools */}
      {template.tools.length > 0 && (
        <div className="mb-4">
          <p className="text-xs font-medium text-gray-700 mb-2">
            Included tools:
          </p>
          <div className="flex flex-wrap gap-2">
            {template.tools.slice(0, 4).map((tool) => (
              <Badge key={tool} variant="outline" className="text-xs">
                {tool}
              </Badge>
            ))}
            {template.tools.length > 4 && (
              <Badge variant="outline" className="text-xs">
                +{template.tools.length - 4} more
              </Badge>
            )}
          </div>
        </div>
      )}

      {/* Stats */}
      <div className="flex items-center justify-between text-xs text-gray-500 mb-4">
        <span>{template.use_count.toLocaleString()} users</span>
        <span>{template.language === 'hi' ? 'हिंदी' : 'English'}</span>
      </div>

      {/* Action Button */}
      <Button
        onClick={() => onActivate(template.id)}
        disabled={activated || isActivating || (template.is_pro && false)} // Check user plan
        className={cn(
          'w-full',
          activated && 'bg-green-600 hover:bg-green-700'
        )}
      >
        {isActivating ? (
          <>
            <span className="animate-pulse">Activating...</span>
          </>
        ) : activated ? (
          <>
            <Check className="h-4 w-4 mr-2" />
            Activated
          </>
        ) : template.is_pro ? (
          <>
            <Lock className="h-4 w-4 mr-2" />
            Upgrade to Use
          </>
        ) : (
          'Use Template'
        )}
      </Button>
    </Card>
  );
}

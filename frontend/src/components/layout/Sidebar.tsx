'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { cn } from '@/lib/utils';
import { useUIStore } from '@/lib/store';
import { Button } from '@/components/ui/button';
import { UserButton } from '@/components/layout/UserButton';
import { useAuth } from '@/lib/auth-context';
import {
  Home,
  MessageSquare,
  Bot,
  FileText,
  Plug,
  Settings,
  CreditCard,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: Home, section: 'Main' },
  { name: 'Chat', href: '/chat', icon: MessageSquare, section: 'Main' },
  { name: 'Agents', href: '/agents', icon: Bot, section: 'Workspace' },
  { name: 'Files', href: '/files', icon: FileText, section: 'Workspace' },
  { name: 'Integrations', href: '/integrations', icon: Plug, section: 'Workspace' },
  { name: 'Settings', href: '/settings', icon: Settings, section: 'Account' },
  { name: 'Billing', href: '/settings/billing', icon: CreditCard, section: 'Account' },
];

export default function Sidebar() {
  const pathname = usePathname();
  const { sidebarCollapsed, toggleSidebar } = useUIStore();
  const { user } = useAuth();

  const sections = Array.from(new Set(navigation.map((item) => item.section)));

  return (
    <div
      className={cn(
        'flex flex-col border-r bg-white transition-all duration-300',
        sidebarCollapsed ? 'w-20' : 'w-64'
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center justify-between border-b px-4">
        {!sidebarCollapsed && (
          <div className="flex items-center gap-2">
            <Bot className="h-6 w-6 text-primary-500" />
            <span className="font-bold">AgentForge</span>
          </div>
        )}
        <Button
          variant="ghost"
          size="icon"
          onClick={toggleSidebar}
          className={cn('h-8 w-8', sidebarCollapsed && 'mx-auto')}
        >
          {sidebarCollapsed ? (
            <ChevronRight className="h-4 w-4" />
          ) : (
            <ChevronLeft className="h-4 w-4" />
          )}
        </Button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-2 py-4">
        {sections.map((section) => (
          <div key={section}>
            {!sidebarCollapsed && (
              <div className="mb-2 px-3 text-xs font-semibold text-gray-500 uppercase tracking-wider">
                {section}
              </div>
            )}
            {navigation
              .filter((item) => item.section === section)
              .map((item) => {
                const isActive = pathname === item.href || pathname.startsWith(item.href + '/');
                return (
                  <Link
                    key={item.name}
                    href={item.href}
                    className={cn(
                      'flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors',
                      isActive
                        ? 'bg-primary-50 text-primary-600'
                        : 'text-gray-700 hover:bg-gray-100 hover:text-gray-900',
                      sidebarCollapsed && 'justify-center'
                    )}
                    title={sidebarCollapsed ? item.name : undefined}
                  >
                    <item.icon className="h-5 w-5 flex-shrink-0" />
                    {!sidebarCollapsed && <span>{item.name}</span>}
                  </Link>
                );
              })}
          </div>
        ))}
      </nav>

      {/* User */}
      <div className="border-t p-4">
        <div className={cn('flex items-center gap-3', sidebarCollapsed && 'justify-center')}>
          <UserButton />
          {!sidebarCollapsed && user && (
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium truncate">{user.name || 'User'}</div>
              <div className="text-xs text-gray-500">Free Plan</div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

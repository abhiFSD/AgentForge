'use client';

import { useQuery } from '@tanstack/react-query';
import { agentApi, chatApi, userApi } from '@/lib/api';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Bot, MessageSquare, FileText, Plus, TrendingUp } from 'lucide-react';
import Link from 'next/link';

export default function DashboardPage() {
  const { data: user } = useQuery({
    queryKey: ['user'],
    queryFn: () => userApi.me().then((res) => res.data),
  });

  const { data: agents } = useQuery({
    queryKey: ['agents'],
    queryFn: () => agentApi.list().then((res) => res.data),
  });

  const { data: sessions } = useQuery({
    queryKey: ['chat-sessions'],
    queryFn: () => chatApi.listSessions().then((res) => res.data),
  });

  const { data: usage } = useQuery({
    queryKey: ['usage'],
    queryFn: () => userApi.usage().then((res) => res.data),
  });

  const recentSessions = sessions?.slice(0, 5) || [];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold mb-2">Welcome back!</h1>
        <p className="text-gray-600">Here's what's happening with your AI agents</p>
      </div>

      {/* Quick Stats */}
      <div className="grid md:grid-cols-4 gap-4">
        <Card className="p-6">
          <div className="flex items-center justify-between mb-2">
            <Bot className="h-5 w-5 text-primary-500" />
            <TrendingUp className="h-4 w-4 text-green-500" />
          </div>
          <div className="text-2xl font-bold">{agents?.length || 0}</div>
          <div className="text-sm text-gray-600">Active Agents</div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between mb-2">
            <MessageSquare className="h-5 w-5 text-primary-500" />
          </div>
          <div className="text-2xl font-bold">{usage?.messages_today || 0} / {usage?.message_limit || 20}</div>
          <div className="text-sm text-gray-600">Messages Today</div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between mb-2">
            <FileText className="h-5 w-5 text-primary-500" />
          </div>
          <div className="text-2xl font-bold">{usage?.files_count || 0}</div>
          <div className="text-sm text-gray-600">Files Uploaded</div>
        </Card>

        <Card className="p-6">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-primary-500">{user?.plan?.toUpperCase() || 'FREE'}</span>
          </div>
          <div className="text-lg font-bold">Current Plan</div>
          <Link href="/settings/billing">
            <Button variant="link" className="p-0 h-auto text-sm">
              Upgrade
            </Button>
          </Link>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card className="p-6">
        <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
        <div className="grid md:grid-cols-3 gap-4">
          <Link href="/chat">
            <Button variant="outline" className="w-full justify-start">
              <MessageSquare className="mr-2 h-4 w-4" />
              Start Chat
            </Button>
          </Link>
          <Link href="/agents/new">
            <Button variant="outline" className="w-full justify-start">
              <Plus className="mr-2 h-4 w-4" />
              Create Agent
            </Button>
          </Link>
          <Link href="/files">
            <Button variant="outline" className="w-full justify-start">
              <FileText className="mr-2 h-4 w-4" />
              Upload Files
            </Button>
          </Link>
        </div>
      </Card>

      {/* Recent Chats */}
      <Card className="p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">Recent Chats</h2>
          <Link href="/chat">
            <Button variant="link">View All</Button>
          </Link>
        </div>
        {recentSessions.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <MessageSquare className="h-12 w-12 mx-auto mb-2 text-gray-400" />
            <p>No chats yet. Start a conversation!</p>
          </div>
        ) : (
          <div className="space-y-2">
            {recentSessions.map((session: any) => (
              <Link key={session.id} href={`/chat/sessions/${session.id}`}>
                <div className="p-3 rounded-lg hover:bg-gray-50 cursor-pointer border">
                  <div className="font-medium">{session.title || 'Untitled Chat'}</div>
                  <div className="text-sm text-gray-600">
                    {new Date(session.last_message_at || session.created_at).toLocaleDateString()}
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
}

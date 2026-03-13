/**
 * Agent Details Page
 * View and manage individual agent
 */

'use client';

import { useParams, useRouter } from 'next/navigation';
import { useAgent, useAgentStats } from '@/hooks/useAgents';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  MessageSquare,
  Edit,
  Trash2,
  Copy,
  Loader2,
  TrendingUp,
  Clock,
  Folder,
  Wrench,
} from 'lucide-react';
import { formatDate } from '@/lib/utils';

export default function AgentDetailsPage() {
  const params = useParams();
  const router = useRouter();
  const agentId = params.agentId as string;

  const { agent, isLoading: agentLoading } = useAgent(agentId);
  const { stats, isLoading: statsLoading } = useAgentStats(agentId);

  if (agentLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
      </div>
    );
  }

  if (!agent) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-500">
        <p className="text-lg font-medium">Agent not found</p>
        <Button variant="outline" onClick={() => router.push('/agents')} className="mt-4">
          Back to Agents
        </Button>
      </div>
    );
  }

  return (
    <div className="h-full overflow-auto">
      <div className="max-w-5xl mx-auto p-6 space-y-6">
        {/* Header */}
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-4">
            <div
              className="w-20 h-20 rounded-full flex items-center justify-center text-4xl"
              style={{
                backgroundColor: agent.color ? `${agent.color}20` : '#f3f4f6',
              }}
            >
              {agent.avatar}
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">{agent.name}</h1>
              {agent.description && (
                <p className="text-gray-600 mt-1">{agent.description}</p>
              )}
              <div className="flex gap-2 mt-2">
                <Badge variant="secondary">
                  {agent.language === 'en'
                    ? 'English'
                    : agent.language === 'hi'
                    ? 'हिंदी'
                    : 'Auto'}
                </Badge>
                {agent.is_template && <Badge>Template</Badge>}
              </div>
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => router.push(`/agents/${agentId}/chat`)}
            >
              <MessageSquare className="h-4 w-4 mr-2" />
              Chat
            </Button>
            <Button
              variant="outline"
              onClick={() => router.push(`/agents/${agentId}/edit`)}
            >
              <Edit className="h-4 w-4 mr-2" />
              Edit
            </Button>
            <Button
              variant="outline"
              onClick={() => {
                const name = prompt('Enter name for cloned agent:');
                if (name) {
                  // Clone agent
                }
              }}
            >
              <Copy className="h-4 w-4 mr-2" />
              Clone
            </Button>
            <Button
              variant="destructive"
              onClick={() => {
                if (confirm(`Delete agent "${agent.name}"?`)) {
                  // Delete agent
                  router.push('/agents');
                }
              }}
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <Card className="p-4">
            <div className="flex items-center gap-3">
              <MessageSquare className="h-8 w-8 text-blue-500" />
              <div>
                <p className="text-2xl font-bold">
                  {statsLoading ? '...' : stats?.total_messages || 0}
                </p>
                <p className="text-sm text-gray-500">Total Messages</p>
              </div>
            </div>
          </Card>

          <Card className="p-4">
            <div className="flex items-center gap-3">
              <TrendingUp className="h-8 w-8 text-green-500" />
              <div>
                <p className="text-2xl font-bold">
                  {statsLoading ? '...' : stats?.total_chats || 0}
                </p>
                <p className="text-sm text-gray-500">Total Chats</p>
              </div>
            </div>
          </Card>

          <Card className="p-4">
            <div className="flex items-center gap-3">
              <Clock className="h-8 w-8 text-purple-500" />
              <div>
                <p className="text-2xl font-bold">
                  {statsLoading
                    ? '...'
                    : `${stats?.avg_response_time || 0}s`}
                </p>
                <p className="text-sm text-gray-500">Avg Response</p>
              </div>
            </div>
          </Card>

          <Card className="p-4">
            <div className="flex items-center gap-3">
              <Folder className="h-8 w-8 text-orange-500" />
              <div>
                <p className="text-2xl font-bold">{agent.folders.length}</p>
                <p className="text-sm text-gray-500">Folders</p>
              </div>
            </div>
          </Card>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="overview">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="configuration">Configuration</TabsTrigger>
            <TabsTrigger value="tools">Tools</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">System Prompt</h3>
              <pre className="text-sm text-gray-700 whitespace-pre-wrap bg-gray-50 p-4 rounded-lg">
                {agent.system_prompt}
              </pre>
            </Card>

            {stats?.last_used && (
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Activity</h3>
                <p className="text-sm text-gray-600">
                  Last used: {formatDate(stats.last_used)}
                </p>
              </Card>
            )}
          </TabsContent>

          <TabsContent value="configuration" className="space-y-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Connected Folders</h3>
              {agent.folders.length === 0 ? (
                <p className="text-sm text-gray-500">No folders connected</p>
              ) : (
                <div className="space-y-2">
                  {agent.folders.map((folderId) => (
                    <div
                      key={folderId}
                      className="flex items-center gap-2 p-2 bg-gray-50 rounded"
                    >
                      <Folder className="h-4 w-4 text-blue-500" />
                      <span className="text-sm">{folderId}</span>
                    </div>
                  ))}
                </div>
              )}
            </Card>

            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Integrations</h3>
              {agent.integrations.length === 0 ? (
                <p className="text-sm text-gray-500">No integrations connected</p>
              ) : (
                <div className="space-y-2">
                  {agent.integrations.map((integrationId) => (
                    <Badge key={integrationId} variant="outline">
                      {integrationId}
                    </Badge>
                  ))}
                </div>
              )}
            </Card>
          </TabsContent>

          <TabsContent value="tools" className="space-y-4">
            <Card className="p-6">
              <h3 className="text-lg font-semibold mb-4">Enabled Tools</h3>
              {agent.tools.length === 0 ? (
                <p className="text-sm text-gray-500">No tools enabled</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {agent.tools.map((tool) => (
                    <div
                      key={tool}
                      className="flex items-center gap-2 p-3 border rounded-lg"
                    >
                      <Wrench className="h-5 w-5 text-gray-600" />
                      <span className="text-sm font-medium">{tool}</span>
                    </div>
                  ))}
                </div>
              )}
            </Card>

            {stats?.top_tools && stats.top_tools.length > 0 && (
              <Card className="p-6">
                <h3 className="text-lg font-semibold mb-4">Most Used Tools</h3>
                <div className="space-y-2">
                  {stats.top_tools.map((tool) => (
                    <div
                      key={tool.name}
                      className="flex items-center justify-between p-2 bg-gray-50 rounded"
                    >
                      <span className="text-sm font-medium">{tool.name}</span>
                      <Badge variant="secondary">{tool.count} uses</Badge>
                    </div>
                  ))}
                </div>
              </Card>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}

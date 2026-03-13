/**
 * Agent Chat Page
 * Chat with a specific agent with RAG context
 */

'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ChatContainer, ChatSkeleton } from '@/components/chat/ChatContainer';
import { agentApi } from '@/lib/chat-api';
import { Agent } from '@/types/api';
import { ArrowLeft, Settings, Info, Folder, Wrench, Globe } from 'lucide-react';

export default function AgentChatPage() {
  const params = useParams();
  const router = useRouter();
  const agentId = params.agentId as string;

  const [agent, setAgent] = useState<Agent | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showInfo, setShowInfo] = useState(false);

  /**
   * Load agent data
   */
  useEffect(() => {
    async function loadAgent() {
      try {
        setLoading(true);
        setError(null);
        const agentData = await agentApi.getAgent(agentId);
        setAgent(agentData);
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : 'Failed to load agent';
        setError(errorMsg);
      } finally {
        setLoading(false);
      }
    }

    loadAgent();
  }, [agentId]);

  const handleBack = () => {
    router.push('/agents');
  };

  const handleSettingsClick = () => {
    router.push(`/agents/${agentId}/edit`);
  };

  const handleToggleInfo = () => {
    setShowInfo(!showInfo);
  };

  if (loading) {
    return <ChatSkeleton />;
  }

  if (error || !agent) {
    return (
      <div className="flex flex-col items-center justify-center h-screen">
        <div className="text-center max-w-md">
          <div className="w-16 h-16 mx-auto mb-4 bg-red-100 rounded-full flex items-center justify-center">
            <span className="text-3xl">❌</span>
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Agent Not Found
          </h2>
          <p className="text-gray-500 mb-6">
            {error || 'The agent you\'re looking for doesn\'t exist or has been deleted.'}
          </p>
          <button
            onClick={handleBack}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
          >
            Back to Agents
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen">
      {/* Page Header */}
      <div className="flex items-center gap-3 px-6 py-4 border-b border-gray-200 bg-white">
        <button
          onClick={handleBack}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          title="Back to agents"
        >
          <ArrowLeft className="w-5 h-5 text-gray-600" />
        </button>

        <div className="text-3xl">{agent.avatar}</div>
        
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-semibold text-gray-900">
            {agent.name}
          </h1>
          {agent.description && (
            <p className="text-sm text-gray-500 line-clamp-1">
              {agent.description}
            </p>
          )}
        </div>

        <button
          onClick={handleToggleInfo}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          title="Agent info"
        >
          <Info className="w-5 h-5 text-gray-600" />
        </button>
      </div>

      {/* Agent Info Panel */}
      {showInfo && (
        <div className="px-6 py-4 bg-blue-50 border-b border-blue-200">
          <AgentInfoPanel agent={agent} onClose={() => setShowInfo(false)} />
        </div>
      )}

      {/* Chat Container */}
      <div className="flex-1 overflow-hidden">
        <ChatContainer
          agentId={agentId}
          agent={agent}
          onSettingsClick={handleSettingsClick}
        />
      </div>
    </div>
  );
}

/**
 * Agent Info Panel
 */
function AgentInfoPanel({ agent, onClose }: { agent: Agent; onClose: () => void }) {
  return (
    <div className="space-y-4">
      <div className="flex items-start justify-between">
        <div>
          <h3 className="font-semibold text-gray-900 mb-1">About this agent</h3>
          <p className="text-sm text-gray-600 leading-relaxed">
            {agent.description || 'No description available'}
          </p>
        </div>
        <button
          onClick={onClose}
          className="text-gray-500 hover:text-gray-700"
        >
          <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Folders */}
        <div className="flex items-start gap-2">
          <Folder className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <div className="text-sm font-medium text-gray-900">Knowledge</div>
            <div className="text-sm text-gray-600">
              {agent.folderIds.length} {agent.folderIds.length === 1 ? 'folder' : 'folders'}
            </div>
          </div>
        </div>

        {/* Tools */}
        <div className="flex items-start gap-2">
          <Wrench className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <div className="text-sm font-medium text-gray-900">Tools</div>
            <div className="text-sm text-gray-600">
              {agent.toolIds.length} {agent.toolIds.length === 1 ? 'tool' : 'tools'} enabled
            </div>
          </div>
        </div>

        {/* Language */}
        <div className="flex items-start gap-2">
          <Globe className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
          <div>
            <div className="text-sm font-medium text-gray-900">Language</div>
            <div className="text-sm text-gray-600">
              {agent.language === 'en' ? 'English' : agent.language === 'hi' ? 'Hindi' : agent.language}
            </div>
          </div>
        </div>
      </div>

      {/* System Prompt Preview */}
      {agent.systemPrompt && (
        <div className="pt-4 border-t border-blue-200">
          <div className="text-sm font-medium text-gray-900 mb-2">System Instructions</div>
          <div className="text-sm text-gray-600 bg-white rounded-lg p-3 border border-blue-200 font-mono max-h-32 overflow-y-auto">
            {agent.systemPrompt}
          </div>
        </div>
      )}
    </div>
  );
}

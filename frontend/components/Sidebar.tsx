'use client'

import { useState, useEffect } from 'react'
import { apiClient } from '@/lib/api'
import { useChatStore } from '@/store/chatStore'
import { format } from 'date-fns'
import { useAuth } from '@/contexts/AuthContext'

interface Conversation {
  id: string
  title: string
  created_at: string
  updated_at: string
  message_count: number
}

export default function Sidebar() {
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isOpen, setIsOpen] = useState(true)
  const { currentConversationId, setCurrentConversationId, clearMessages } = useChatStore()
  const { user, isLoading: authLoading, token } = useAuth()

  useEffect(() => {
    // Only load conversations for authenticated (non-anonymous) users
    if (!authLoading && user && token && !user.is_anonymous) {
      loadConversations()
    } else if (!authLoading) {
      // Anonymous user or no user - clear conversations
      setConversations([])
      setIsLoading(false)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user, authLoading, token])

  const loadConversations = async () => {
    // Don't try to load if not authenticated or is anonymous
    if (!user || !token || user.is_anonymous) {
      setIsLoading(false)
      setConversations([])
      return
    }

    try {
      setIsLoading(true)
      const data = await apiClient.getConversations()
      setConversations(data)
    } catch (error: any) {
      console.error('Failed to load conversations:', error)
      // If unauthorized, don't keep retrying
      if (error?.response?.status === 401 || error?.response?.status === 403) {
        setConversations([])
      }
    } finally {
      setIsLoading(false)
    }
  }

  const handleNewChat = () => {
    setCurrentConversationId(null)
    clearMessages()
  }

  const handleSelectConversation = (conversationId: string) => {
    setCurrentConversationId(conversationId)
  }

  const handleDeleteConversation = async (e: React.MouseEvent, conversationId: string) => {
    e.stopPropagation()
    try {
      await apiClient.deleteConversation(conversationId)
      await loadConversations()
      if (currentConversationId === conversationId) {
        handleNewChat()
      }
    } catch (error) {
      console.error('Failed to delete conversation:', error)
    }
  }

  return (
    <div className={`${isOpen ? 'w-64' : 'w-0'} transition-all duration-300 border-r border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 flex flex-col overflow-hidden`}>
      {/* Sidebar Header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 flex items-center justify-between">
        <button
          onClick={handleNewChat}
          className="px-4 py-2 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors text-sm font-semibold"
        >
          + New Chat
        </button>
        <button
          onClick={() => setIsOpen(!isOpen)}
          className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors text-gray-700 dark:text-gray-300"
        >
          {isOpen ? '←' : '→'}
        </button>
      </div>

      {/* User Info */}
      {user && (
        <div className="p-3 border-b border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800">
          <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">
            {user.is_anonymous ? 'Anonymous User' : user.username || user.email}
          </p>
          {user.is_anonymous && (
            <p className="text-xs text-gray-400 dark:text-gray-500">
              Sign up to save your chats permanently
            </p>
          )}
        </div>
      )}

      {/* Conversations List */}
      <div className="flex-1 overflow-y-auto">
        {user && user.is_anonymous ? (
          <div className="p-4 text-center text-gray-500 dark:text-gray-400 text-sm">
            <p className="mb-2">Chats are not saved for guest users.</p>
            <p className="text-xs italic">Sign up to save your conversations!</p>
          </div>
        ) : isLoading ? (
          <div className="p-4 text-center text-gray-500 dark:text-gray-400">Loading...</div>
        ) : conversations.length === 0 ? (
          <div className="p-4 text-center text-gray-500 dark:text-gray-400 text-sm">
            No conversations yet. Start a new chat!
          </div>
        ) : (
          <div className="py-2">
            {conversations.map((conversation) => (
              <div
                key={conversation.id}
                onClick={() => handleSelectConversation(conversation.id)}
                className={`px-3 py-2 mx-2 mb-1 rounded-lg cursor-pointer transition-colors group ${
                  currentConversationId === conversation.id
                    ? 'bg-primary-100 dark:bg-primary-900 text-primary-900 dark:text-primary-100'
                    : 'hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-700 dark:text-gray-300'
                }`}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">
                      {conversation.title || 'Untitled Conversation'}
                    </p>
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                      {format(new Date(conversation.updated_at), 'MMM d, HH:mm')}
                    </p>
                  </div>
                  <button
                    onClick={(e) => handleDeleteConversation(e, conversation.id)}
                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-100 dark:hover:bg-red-900 rounded transition-all"
                  >
                    <span className="text-red-500 dark:text-red-400 text-xs">×</span>
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}




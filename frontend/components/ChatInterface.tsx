'use client'

import { useState, useEffect, useRef } from 'react'
import { apiClient } from '@/lib/api'
import MessageBubble from './MessageBubble'
import ChatInput from './ChatInput'
import Header from './Header'
import { useAuth } from '@/contexts/AuthContext'
import { useChatStore } from '@/store/chatStore'
import { format } from 'date-fns'

interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp?: string
}

export default function ChatInterface() {
  const {
    currentConversationId,
    messages,
    setCurrentConversationId,
    setMessages,
    addMessage,
    clearMessages,
  } = useChatStore()

  const { user, initializeAnonymousUser } = useAuth()
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  // Load conversation if conversationId exists (only for authenticated users)
  useEffect(() => {
    // Don't load conversations for anonymous users
    if (currentConversationId && user && !user.is_anonymous) {
      loadConversation(currentConversationId)
    } else if (user && user.is_anonymous && currentConversationId) {
      // Clear conversation ID for anonymous users - they can't load saved conversations
      setCurrentConversationId(null)
      clearMessages()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentConversationId, user])

  const loadConversation = async (conversationId: string) => {
    // Don't load conversations for anonymous users
    if (!user || user.is_anonymous) {
      return
    }
    
    try {
      const conversation = await apiClient.getConversation(conversationId)
      setMessages(conversation.messages)
    } catch (error: any) {
      console.error('Failed to load conversation:', error)
      // If it's a 403 (forbidden) for anonymous users, just clear
      if (error?.response?.status === 403) {
        setCurrentConversationId(null)
        clearMessages()
      }
    }
  }

  const handleSendMessage = async (message: string) => {
    if (!message.trim() || isLoading) return

    // Add user message to UI immediately
    const userMessage: Message = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString(),
    }
    addMessage(userMessage)

    setIsLoading(true)

    try {
      // Check if we have a token (user is authenticated or anonymous)
      let token = localStorage.getItem('auth_token')
      
      // If no token, automatically initialize anonymous user to enable chat
      if (!token) {
        try {
          await initializeAnonymousUser()
          token = localStorage.getItem('auth_token')
          if (!token) {
            throw new Error('Unable to start chat session. Please try again.')
          }
        } catch (authError: any) {
          const errorMsg = authError?.response?.data?.detail || authError?.message || 'Unable to connect to the server'
          throw new Error(`Failed to start chat: ${errorMsg}. You can try signing in, or check if the backend is running.`)
        }
      }

      // Send message to backend
      const response = await apiClient.sendMessage(message, currentConversationId || undefined)

      // Update conversation ID if new conversation was created
      if (response.conversation_id !== currentConversationId) {
        setCurrentConversationId(response.conversation_id)
      }

      // Add assistant response
      const assistantMessage: Message = {
        role: 'assistant',
        content: response.message,
        timestamp: new Date().toISOString(),
      }
      addMessage(assistantMessage)
    } catch (error: any) {
      console.error('Failed to send message:', error)
      // Show error message with more details for debugging
      const errorDetails = error?.response?.data?.detail || error?.message || 'Unknown error'
      const errorMessage: Message = {
        role: 'assistant',
        content: `Sorry, I encountered an error: ${errorDetails}. Please try again.`,
        timestamp: new Date().toISOString(),
      }
      addMessage(errorMessage)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="flex flex-col h-full w-full bg-white dark:bg-gray-900">
      {/* Header */}
      <Header />

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6 space-y-4">
        {messages.length === 0 && (
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <h2 className="text-2xl font-semibold text-gray-700 dark:text-gray-200 mb-2">
                Welcome to Eloquent AI Chatbot
              </h2>
              <p className="text-gray-500 dark:text-gray-400 mb-4">
                Ask me anything about account registration, payments, security, regulations, or technical support.
              </p>
              {!user || user.is_anonymous ? (
                <p className="text-sm text-gray-400 dark:text-gray-500 mb-6 italic">
                  Start chatting immediately - no sign-in required!<br />
                  Note: Chats are not saved for guest users. Sign up to save your conversations permanently.
                </p>
              ) : (
                <p className="mb-6"></p>
              )}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-w-2xl">
                {[
                  'How do I register for an account?',
                  'What payment methods do you accept?',
                  'How secure is my data?',
                  'What are your compliance standards?',
                ].map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => handleSendMessage(suggestion)}
                    className="p-3 text-left border border-gray-200 dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors text-sm text-gray-700 dark:text-gray-300"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {messages.map((message, index) => (
          <MessageBubble
            key={index}
            role={message.role}
            content={message.content}
            timestamp={message.timestamp}
          />
        ))}

        {isLoading && (
          <div className="flex items-start space-x-3">
            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-primary-500 flex items-center justify-center text-white font-semibold">
              AI
            </div>
            <div className="flex-1">
              <div className="bg-gray-100 dark:bg-gray-800 rounded-lg p-4">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-gray-400 dark:bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                  <div className="w-2 h-2 bg-gray-400 dark:bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                  <div className="w-2 h-2 bg-gray-400 dark:bg-gray-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
                </div>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-800 p-4">
        <ChatInput onSendMessage={handleSendMessage} disabled={isLoading} />
      </div>
    </div>
  )
}




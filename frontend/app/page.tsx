'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import ChatInterface from '@/components/ChatInterface'
import Sidebar from '@/components/Sidebar'

export default function Home() {
  const { user, isLoading, initializeAnonymousUser } = useAuth()
  const router = useRouter()

  useEffect(() => {
    // Automatically initialize anonymous user if not authenticated
    // This allows users to chat immediately without signing in
    if (!isLoading && !user) {
      initializeAnonymousUser().catch((error) => {
        // Silently fail - user can still try to send messages which will retry
        console.log('Anonymous user initialization will happen on first message')
      })
    }
  }, [isLoading, user, initializeAnonymousUser])

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50 dark:bg-gray-900">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <main className="flex h-screen bg-gray-50 dark:bg-gray-900">
      <Sidebar />
      <ChatInterface />
    </main>
  )
}




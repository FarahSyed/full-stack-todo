'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import { TaskList } from '@/components/TaskList';

export default function DashboardPage() {
  const router = useRouter();
  const { user, isAuthenticated, isPending } = useAuth();

  useEffect(() => {
    // Only redirect if we're done loading and there's no user
    if (!isPending && !isAuthenticated) {
      router.push('/login');
    }
  }, [isPending, isAuthenticated, router]);

  if (isPending) {
    return (
      <div className="flex justify-center items-center h-screen">
        <p>Loading...</p>
      </div>
    );
  }

  if (!isAuthenticated || !user) {
    return null; // Will redirect in useEffect
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <h1 className="text-3xl font-bold mb-6">Dashboard</h1>

      <div className="mb-6">
        <h2 className="text-xl font-semibold mb-2">Welcome, {user.email}!</h2>
        <p className="text-gray-600">Manage your tasks below.</p>
      </div>

      <div className="bg-white rounded-lg shadow-md p-6">
        <TaskList userId={user.id} />
      </div>
    </div>
  );
}
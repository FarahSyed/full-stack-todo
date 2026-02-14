'use client';

import { useState, useEffect } from 'react';
import { taskApi } from '@/lib/api';
import { Task } from '@/types/task';
import { TaskItem } from './TaskItem';
import { TaskForm } from './TaskForm';

interface TaskListProps {
  userId: string;
}

export const TaskList = ({ userId }: TaskListProps) => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    sort: 'created_at',
    order: 'desc',
    page: 1,
    limit: 10
  });
  const [pagination, setPagination] = useState({
    total: 0,
    totalPages: 0,
    currentPage: 1
  });

  // Fetch tasks
  const fetchTasks = async () => {
    try {
      setLoading(true);
      const response = await taskApi.getTasks(userId, filters);
      // Handle new response format with pagination
      if (response.data.tasks) {
        setTasks(response.data.tasks);
        if (response.data.pagination) {
          setPagination({
            total: response.data.pagination.total,
            totalPages: response.data.pagination.total_pages,
            currentPage: response.data.pagination.page
          });
        }
      } else {
        setTasks(response.data); // Fallback for backward compatibility
      }
    } catch (err) {
      setError('Failed to load tasks');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  // Load tasks on component mount and when filters change
  useEffect(() => {
    fetchTasks();
  }, [filters]);

  // Handle task creation
  const handleCreateTask = async (taskData: Partial<Task>) => {
    try {
      const response = await taskApi.createTask(userId, taskData as any);
      setTasks([response.data, ...tasks]);
      setShowForm(false);
    } catch (err) {
      setError('Failed to create task');
      console.error(err);
    }
  };

  // Handle task update
  const handleUpdateTask = async (taskId: string, taskData: Partial<Task>) => {
    try {
      const response = await taskApi.updateTask(userId, taskId, taskData);
      setTasks(tasks.map(t => t.id === taskId ? response.data : t));
      setEditingTask(null);
    } catch (err) {
      setError('Failed to update task');
      console.error(err);
    }
  };

  // Handle task status update
  const handleUpdateTaskStatus = async (taskId: string, status: string) => {
    try {
      const response = await taskApi.updateTaskStatus(userId, taskId, status);
      setTasks(tasks.map(t => t.id === taskId ? response.data : t));
    } catch (err) {
      setError('Failed to update task status');
      console.error(err);
    }
  };

  // Handle task completion toggle
  const handleToggleComplete = async (taskId: string) => {
    try {
      const response = await taskApi.toggleTaskComplete(userId, taskId);
      setTasks(tasks.map(t => t.id === taskId ? response.data : t));
    } catch (err) {
      setError('Failed to toggle task completion');
      console.error(err);
    }
  };

  // Handle task deletion (hard delete)
  const handleDeleteTask = async (taskId: string) => {
    if (!window.confirm('Are you sure you want to delete this task? This action cannot be undone.')) {
      return;
    }

    try {
      await taskApi.deleteTask(userId, taskId);
      setTasks(tasks.filter(t => t.id !== taskId));
    } catch (err) {
      setError('Failed to delete task');
      console.error(err);
    }
  };

  // Handle filter changes
  const handleFilterChange = (key: keyof typeof filters, value: string) => {
    setFilters(prev => ({
      ...prev,
      [key]: value,
      page: 1  // Reset to first page when filters change
    }));
  };

  // Reset filters
  const handleResetFilters = () => {
    setFilters({
      status: '',
      priority: '',
      sort: 'created_at',
      order: 'desc'
    });
  };

  if (loading) {
    return (
      <div className="task-list-loading">
        {[...Array(5)].map((_, index) => (
          <div key={index} className="animate-pulse bg-white rounded-lg shadow-md p-4 mb-3">
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <div className="h-6 bg-gray-200 rounded w-1/2 mb-2"></div>
                <div className="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                <div className="flex flex-wrap gap-2 mt-2">
                  <div className="h-6 bg-gray-200 rounded-full w-16"></div>
                  <div className="h-6 bg-gray-200 rounded-full w-16"></div>
                </div>
              </div>
              <div className="flex space-x-2">
                <div className="h-10 w-20 bg-gray-200 rounded"></div>
                <div className="h-10 w-16 bg-gray-200 rounded"></div>
                <div className="h-10 w-16 bg-gray-200 rounded"></div>
              </div>
            </div>
          </div>
        ))}
      </div>
    );
  }
  if (error) return <div className="text-red-600 p-4">Error: {error}</div>;

  return (
    <div className="task-list-container">
      <div className="task-controls mb-4">
        <button
          onClick={() => setShowForm(!showForm)}
          className="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded mr-2"
        >
          {showForm ? 'Cancel' : 'Add Task'}
        </button>

        {/* Filters */}
        <div className="flex space-x-2 mt-2">
          <select
            value={filters.status}
            onChange={(e) => handleFilterChange('status', e.target.value)}
            className="border rounded px-2 py-1"
          >
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="in-progress">In Progress</option>
            <option value="completed">Completed</option>
          </select>

          <select
            value={filters.priority}
            onChange={(e) => handleFilterChange('priority', e.target.value)}
            className="border rounded px-2 py-1"
          >
            <option value="">All Priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
          </select>

          <select
            value={`${filters.sort}-${filters.order}`}
            onChange={(e) => {
              const [sort, order] = e.target.value.split('-');
              setFilters(prev => ({
                ...prev,
                sort,
                order
              }));
            }}
            className="border rounded px-2 py-1"
          >
            <option value="created_at-desc">Newest First</option>
            <option value="created_at-asc">Oldest First</option>
            <option value="due_date-asc">Due Date (Soon)</option>
            <option value="due_date-desc">Due Date (Later)</option>
            <option value="priority-asc">Priority (Low)</option>
            <option value="priority-desc">Priority (High)</option>
          </select>

          <button
            onClick={handleResetFilters}
            className="bg-gray-500 hover:bg-gray-700 text-white font-bold py-1 px-2 rounded"
          >
            Reset
          </button>
        </div>
      </div>

      {/* Task Form */}
      {showForm && (
        <TaskForm
          onSubmit={handleCreateTask}
          onCancel={() => setShowForm(false)}
          submitLabel="Create Task"
        />
      )}

      {/* Editing Task Form */}
      {editingTask && (
        <TaskForm
          task={editingTask}
          onSubmit={(data) => handleUpdateTask(editingTask.id, data)}
          onCancel={() => setEditingTask(null)}
          submitLabel="Update Task"
        />
      )}

      {/* Task List */}
      <div className="task-list">
        {tasks.length === 0 ? (
          <p>No tasks found.</p>
        ) : (
          tasks.map(task => (
            <TaskItem
              key={task.id}
              task={task}
              onStatusChange={handleUpdateTaskStatus}
              onToggleComplete={handleToggleComplete}
              onEdit={setEditingTask}
              onDelete={handleDeleteTask}
            />
          ))
        )}
      </div>

      {/* Pagination Controls */}
      {pagination.totalPages > 1 && (
        <div className="pagination-controls mt-4 flex justify-center items-center space-x-2">
          <button
            onClick={() => setFilters(prev => ({ ...prev, page: Math.max(1, prev.page - 1) }))}
            disabled={pagination.currentPage <= 1}
            className={`px-3 py-1 rounded ${pagination.currentPage <= 1 ? 'bg-gray-300 cursor-not-allowed' : 'bg-blue-500 hover:bg-blue-600 text-white'}`}
          >
            Previous
          </button>

          <span className="text-sm">
            Page {pagination.currentPage} of {pagination.totalPages} ({pagination.total} total tasks)
          </span>

          <button
            onClick={() => setFilters(prev => ({ ...prev, page: Math.min(pagination.totalPages, prev.page + 1) }))}
            disabled={pagination.currentPage >= pagination.totalPages}
            className={`px-3 py-1 rounded ${pagination.currentPage >= pagination.totalPages ? 'bg-gray-300 cursor-not-allowed' : 'bg-blue-500 hover:bg-blue-600 text-white'}`}
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
};
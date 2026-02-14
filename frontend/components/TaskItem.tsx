'use client';

import { Task } from '@/types/task';

interface TaskItemProps {
  task: Task;
  onStatusChange: (taskId: string, status: string) => void;
  onToggleComplete: (taskId: string) => void;
  onEdit: (task: Task) => void;
  onDelete: (taskId: string) => void;
}

export const TaskItem = ({ task, onStatusChange, onToggleComplete, onEdit, onDelete }: TaskItemProps) => {
  const statusColors = {
    'pending': 'bg-yellow-100 text-yellow-800',
    'in-progress': 'bg-blue-100 text-blue-800',
    'completed': 'bg-green-100 text-green-800',
  };

  const priorityColors = {
    'low': 'bg-gray-100 text-gray-800',
    'medium': 'bg-yellow-100 text-yellow-800',
    'high': 'bg-red-100 text-red-800',
  };

  const handleStatusChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    onStatusChange(task.id, e.target.value);
  };

  const isCompleted = task.status === 'completed';

  return (
    <div
      className={`task-item bg-white rounded-lg shadow-md p-4 mb-3 border-l-4 ${
        isCompleted ? 'border-green-500 opacity-75' : 'border-blue-500'
      }`}
      role="region"
      aria-labelledby={`task-title-${task.id}`}
    >
      <div className="flex justify-between items-start">
        <div className="flex items-start gap-3 flex-1">
          {/* Completion Checkbox */}
          <button
            onClick={() => onToggleComplete(task.id)}
            className={`mt-1 w-6 h-6 rounded border-2 flex items-center justify-center transition-colors ${
              isCompleted
                ? 'bg-green-500 border-green-500'
                : 'bg-white border-gray-300 hover:border-green-500'
            }`}
            aria-label={isCompleted ? `Mark ${task.title} as incomplete` : `Mark ${task.title} as complete`}
          >
            {isCompleted && (
              <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
              </svg>
            )}
          </button>

          <div className="flex-1">
            <h3
              id={`task-title-${task.id}`}
              className={`font-bold text-lg ${isCompleted ? 'line-through text-gray-500' : ''}`}
            >
              {task.title}
            </h3>
            {task.description && (
              <p className={`mt-1 ${isCompleted ? 'text-gray-400' : 'text-gray-600'}`}>
                {task.description}
              </p>
            )}

            <div className="flex flex-wrap gap-2 mt-2" role="group" aria-label="Task metadata">
              <span
                className={`px-2 py-1 rounded-full text-xs font-medium ${statusColors[task.status as keyof typeof statusColors]}`}
                aria-label={`Status: ${task.status.replace('-', ' ')}`}
              >
                {task.status.replace('-', ' ')}
              </span>
              <span
                className={`px-2 py-1 rounded-full text-xs font-medium ${priorityColors[task.priority as keyof typeof priorityColors]}`}
                aria-label={`Priority: ${task.priority}`}
              >
                {task.priority}
              </span>

              {task.due_date && (
                <span
                  className="px-2 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-800"
                  aria-label={`Due date: ${new Date(task.due_date).toLocaleDateString()}`}
                >
                  Due: {new Date(task.due_date).toLocaleDateString()}
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="flex space-x-2" role="group" aria-label="Task actions">
          <label htmlFor={`status-select-${task.id}`} className="sr-only">Change status for {task.title}</label>
          <select
            id={`status-select-${task.id}`}
            value={task.status}
            onChange={handleStatusChange}
            className={`px-2 py-1 rounded text-sm ${
              task.status === 'completed' ? 'bg-green-100' :
              task.status === 'in-progress' ? 'bg-blue-100' : 'bg-yellow-100'
            }`}
            aria-label={`Change status for ${task.title}`}
          >
            <option value="pending">Pending</option>
            <option value="in-progress">In Progress</option>
            <option value="completed">Completed</option>
          </select>

          <button
            onClick={() => onEdit(task)}
            className="text-blue-500 hover:text-blue-700 text-sm font-medium"
            aria-label={`Edit task ${task.title}`}
          >
            Edit
          </button>

          <button
            onClick={() => onDelete(task.id)}
            className="text-red-500 hover:text-red-700 text-sm font-medium"
            aria-label={`Delete task ${task.title}`}
          >
            Delete
          </button>
        </div>
      </div>

      {task.completed_at && (
        <div className="mt-2 text-xs text-green-600" aria-label={`Completed on: ${new Date(task.completed_at).toLocaleString()}`}>
          Completed on: {new Date(task.completed_at).toLocaleString()}
        </div>
      )}

      {task.created_at && (
        <div className="mt-2 text-xs text-gray-500" aria-label={`Created on: ${new Date(task.created_at).toLocaleString()}`}>
          Created: {new Date(task.created_at).toLocaleString()}
        </div>
      )}
    </div>
  );
};
import React from 'react';
import { Edit3, Trash2 } from 'lucide-react';

function HighlightText({ text, query }) {
  if (!text) return null;
  if (!query || !query.trim()) return <>{text}</>;

  const trimmedQuery = query.trim();
  const escapedQuery = trimmedQuery.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const regex = new RegExp(`(${escapedQuery})`, 'gi');
  const parts = text.split(regex);

  return (
    <>
      {parts.map((part, index) =>
        regex.test(part) ? (
          <mark key={index} className="text-highlight">
            {part}
          </mark>
        ) : (
          part
        )
      )}
    </>
  );
}

export function TaskCard({ task, onEdit, onDelete, searchQuery = '' }) {
  // Format date cleanly
  const formattedDate = new Date(task.created_at).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
  });

  const getPriorityClass = (priority) => {
    switch (priority) {
      case 'High':
        return 'priority-high';
      case 'Medium':
        return 'priority-medium';
      case 'Low':
        return 'priority-low';
      default:
        return 'priority-medium';
    }
  };

  return (
    <div className="task-card">
      <div className="task-card-header">
        <h3 className="task-title">
          <HighlightText text={task.title} query={searchQuery} />
        </h3>
        <div className="card-btn-group">
          <button
            type="button"
            className="btn btn-ghost btn-icon btn-sm"
            onClick={() => onEdit(task)}
            title="Edit full task details"
            aria-label="Edit full task details"
          >
            <Edit3 size={13} />
          </button>
          <button
            type="button"
            className="btn btn-ghost btn-icon btn-sm"
            onClick={() => onDelete(task)}
            title="Delete task"
            aria-label="Delete task"
          >
            <Trash2 size={13} />
          </button>
        </div>
      </div>

      {task.description && (
        <p className="task-desc">
          <HighlightText text={task.description} query={searchQuery} />
        </p>
      )}

      <div className="task-meta">
        <span className={`priority-pill ${getPriorityClass(task.priority)}`}>
          <span className="priority-dot" />
          {task.priority}
        </span>
        <span>{formattedDate}</span>
      </div>
    </div>
  );
}

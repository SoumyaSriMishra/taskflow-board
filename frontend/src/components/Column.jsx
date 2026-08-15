import React from 'react';
import { TaskCard } from './TaskCard';

export function Column({
  column,
  tasks,
  taskCount,
  onEditTask,
  onDeleteTask,
  hasFilterActive,
  searchQuery = '',
}) {
  return (
    <div className="board-column">
      <div className="column-header">
        <div className="column-title-group">
          <h2 className="column-title">{column.name}</h2>
          <span className="column-badge" title="Total tasks in column">
            {taskCount}
          </span>
        </div>
      </div>

      <div className="task-list">
        {tasks.length > 0 ? (
          tasks.map((task) => (
            <TaskCard
              key={task.id}
              task={task}
              onEdit={onEditTask}
              onDelete={onDeleteTask}
              searchQuery={searchQuery}
            />
          ))
        ) : (
          <div className="empty-column-message">
            {hasFilterActive
              ? 'No tasks match current filter'
              : 'No tasks in this column'}
          </div>
        )}
      </div>
    </div>
  );
}

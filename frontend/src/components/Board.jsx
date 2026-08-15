import React from 'react';
import { Column } from './Column';

export function Board({
  columns = [],
  tasksByColumn = {},
  stats = [],
  loading = false,
  onEditTask,
  onDeleteTask,
  hasFilterActive = false,
  searchQuery = '',
}) {
  if (loading) {
    return (
      <div className="board-grid">
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className="board-column"
            style={{ padding: '1.25rem', gap: '1rem' }}
          >
            <div className="skeleton-box" style={{ height: '24px', width: '60%' }} />
            <div className="skeleton-box" style={{ height: '100px', width: '100%' }} />
            <div className="skeleton-box" style={{ height: '100px', width: '100%' }} />
          </div>
        ))}
      </div>
    );
  }

  // Create lookup map for stats from Query A
  const statsMap = stats.reduce((acc, stat) => {
    acc[stat.column_id] = stat.task_count;
    return acc;
  }, {});

  return (
    <div className="board-grid">
      {columns.map((column) => {
        const columnTasks = tasksByColumn[column.id] || [];
        const taskCount = statsMap[column.id] ?? columnTasks.length;

        return (
          <Column
            key={column.id}
            column={column}
            tasks={columnTasks}
            taskCount={taskCount}
            onEditTask={onEditTask}
            onDeleteTask={onDeleteTask}
            hasFilterActive={hasFilterActive}
            searchQuery={searchQuery}
          />
        );
      })}
    </div>
  );
}

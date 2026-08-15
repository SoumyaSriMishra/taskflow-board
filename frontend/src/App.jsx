import React, { useState, useMemo } from 'react';
import { Plus } from 'lucide-react';
import { useBoard } from './hooks/useBoard';
import { Board } from './components/Board';
import { FilterBar } from './components/FilterBar';
import { TaskModal } from './components/TaskModal';
import { ConfirmDeleteModal } from './components/ConfirmDeleteModal';
import { ErrorBanner } from './components/ErrorBanner';

export function App() {
  const {
    board,
    stats,
    loading,
    error,
    priorityFilter,
    setPriorityFilter,
    searchQuery,
    setSearchQuery,
    createTask,
    editTask,
    deleteTask,
    refresh,
    dismissError,
  } = useBoard(1);

  // Modal State for Create / Edit
  const [modalOpen, setModalOpen] = useState(false);
  const [editingTask, setEditingTask] = useState(null);
  const [targetColumnId, setTargetColumnId] = useState(null);

  // State for Delete Confirmation Dialog
  const [deletingTask, setDeletingTask] = useState(null);

  // Filter tasks client-side based on priority and search query
  const filteredTasksByColumn = useMemo(() => {
    if (!board || !board.columns) return {};

    const result = {};
    const query = searchQuery.trim().toLowerCase();

    board.columns.forEach((col) => {
      let tasks = col.tasks || [];

      // Filter by priority
      if (priorityFilter !== 'All') {
        tasks = tasks.filter((t) => t.priority === priorityFilter);
      }

      // Filter by search query (title or description)
      if (query) {
        tasks = tasks.filter(
          (t) =>
            t.title.toLowerCase().includes(query) ||
            (t.description && t.description.toLowerCase().includes(query))
        );
      }

      result[col.id] = tasks;
    });

    return result;
  }, [board, priorityFilter, searchQuery]);

  const handleOpenCreateModal = (columnId = null) => {
    setEditingTask(null);
    setTargetColumnId(columnId || board?.columns[0]?.id || 1);
    setModalOpen(true);
  };

  const handleOpenEditModal = (task) => {
    setEditingTask(task);
    setTargetColumnId(task.column_id);
    setModalOpen(true);
  };

  const handleModalSubmit = async (taskData) => {
    if (editingTask) {
      await editTask(editingTask.id, taskData);
    } else {
      await createTask(taskData);
    }
  };

  // Open delete confirmation modal
  const handlePromptDelete = (task) => {
    setDeletingTask(task);
  };

  // Confirm delete
  const handleConfirmDelete = async () => {
    if (deletingTask) {
      const taskId = deletingTask.id;
      setDeletingTask(null);
      await deleteTask(taskId);
    }
  };

  const handleResetFilters = () => {
    setPriorityFilter('All');
    setSearchQuery('');
  };

  const columns = board?.columns || [];
  const hasFilterActive = priorityFilter !== 'All' || searchQuery.trim().length > 0;

  return (
    <div className="app-container">
      {/* Top Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="brand-section">
            <span className="brand-title">TaskFlow</span>
            <span className="brand-subtitle">Kanban Board</span>
          </div>

          <div className="header-center">
            <img
              src="/dg_logo.png"
              alt="DG Logo"
              className="brand-logo"
            />
          </div>

          <div className="header-right">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => handleOpenCreateModal()}
            >
              <Plus size={16} /> New Task
            </button>
          </div>
        </div>
      </header>

      {/* Main Content Area */}
      <main className="main-content">
        {/* Error Banner if any */}
        <ErrorBanner
          message={error}
          onDismiss={dismissError}
          onRetry={refresh}
        />

        {/* Board Title & Controls */}
        <div className="controls-bar">
          <div className="board-info">
            <h1>{board?.name || 'Sprint Board'}</h1>
          </div>

          <FilterBar
            priorityFilter={priorityFilter}
            onPriorityChange={setPriorityFilter}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            onResetFilters={handleResetFilters}
          />
        </div>

        {/* Columns & Task Cards */}
        <Board
          columns={columns}
          tasksByColumn={filteredTasksByColumn}
          stats={stats}
          loading={loading}
          onEditTask={handleOpenEditModal}
          onDeleteTask={handlePromptDelete}
          hasFilterActive={hasFilterActive}
          searchQuery={searchQuery}
        />
      </main>

      {/* Task Creation & Edit Modal */}
      <TaskModal
        isOpen={modalOpen}
        onClose={() => setModalOpen(false)}
        onSubmit={handleModalSubmit}
        initialData={editingTask}
        columns={columns}
        defaultColumnId={targetColumnId}
      />

      {/* Task Deletion Confirmation Dialog */}
      <ConfirmDeleteModal
        isOpen={Boolean(deletingTask)}
        onClose={() => setDeletingTask(null)}
        onConfirm={handleConfirmDelete}
        taskTitle={deletingTask?.title || ''}
      />
    </div>
  );
}

export default App;

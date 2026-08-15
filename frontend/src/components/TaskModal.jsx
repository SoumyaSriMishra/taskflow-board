import React, { useState, useEffect, useRef } from 'react';
import { X } from 'lucide-react';

export function TaskModal({
  isOpen,
  onClose,
  onSubmit,
  initialData = null,
  columns = [],
  defaultColumnId = null,
}) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState('Medium');
  const [columnId, setColumnId] = useState(defaultColumnId || (columns[0]?.id ?? 1));
  const [touched, setTouched] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const titleInputRef = useRef(null);

  const isEditing = Boolean(initialData);

  useEffect(() => {
    if (isOpen) {
      if (initialData) {
        setTitle(initialData.title || '');
        setDescription(initialData.description || '');
        setPriority(initialData.priority || 'Medium');
        setColumnId(initialData.column_id || columns[0]?.id || 1);
      } else {
        setTitle('');
        setDescription('');
        setPriority('Medium');
        setColumnId(defaultColumnId || columns[0]?.id || 1);
      }
      setTouched(false);
      setSubmitting(false);
      
      // Auto-focus title input on open
      setTimeout(() => {
        titleInputRef.current?.focus();
      }, 50);
    }
  }, [isOpen, initialData, defaultColumnId, columns]);

  // Handle ESC key to close
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  const isTitleEmpty = !title.trim();
  const showTitleError = touched && isTitleEmpty;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setTouched(true);

    if (isTitleEmpty) {
      return;
    }

    try {
      setSubmitting(true);
      const payload = {
        title: title.trim(),
        description: description.trim() ? description.trim() : null,
        priority,
        column_id: Number(columnId),
      };
      await onSubmit(payload);
      onClose();
    } catch {
      // Error handled at parent/hook level
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal-card"
        onClick={(e) => e.stopPropagation()}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
      >
        <div className="modal-header">
          <h2 id="modal-title">{isEditing ? 'Edit Full Task Details' : 'Create New Task'}</h2>
          <button
            type="button"
            className="btn btn-ghost btn-icon"
            onClick={onClose}
            aria-label="Close modal"
          >
            <X size={18} />
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="modal-body">
            <div className="form-group">
              <label htmlFor="task-title" className="form-label">
                Title <span style={{ color: '#000000' }}>*</span>
              </label>
              <input
                id="task-title"
                ref={titleInputRef}
                type="text"
                className="form-input"
                placeholder="e.g. Implement authentication middleware"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                onBlur={() => setTouched(true)}
                style={showTitleError ? { borderColor: '#000000', borderWidth: '2px' } : {}}
              />
              {showTitleError && (
                <span className="form-error-msg">Task title cannot be empty or whitespace-only.</span>
              )}
            </div>

            <div className="form-group">
              <label htmlFor="task-desc" className="form-label">
                Description
              </label>
              <textarea
                id="task-desc"
                className="form-textarea"
                placeholder="Add optional notes, context, or requirements..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div className="form-group">
                <label htmlFor="task-priority" className="form-label">
                  Priority
                </label>
                <select
                  id="task-priority"
                  className="form-select"
                  value={priority}
                  onChange={(e) => setPriority(e.target.value)}
                >
                  <option value="Low">Low Priority</option>
                  <option value="Medium">Medium Priority</option>
                  <option value="High">High Priority</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="task-column" className="form-label">
                  {isEditing ? 'Move to Column' : 'Column'}
                </label>
                <select
                  id="task-column"
                  className="form-select"
                  value={columnId}
                  onChange={(e) => setColumnId(Number(e.target.value))}
                >
                  {columns.map((col) => (
                    <option key={col.id} value={col.id}>
                      {col.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          <div className="modal-footer">
            <button
              type="button"
              className="btn btn-secondary"
              onClick={onClose}
              disabled={submitting}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={submitting || (touched && isTitleEmpty)}
            >
              {submitting ? 'Saving...' : isEditing ? 'Save Changes' : 'Create Task'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

import React from 'react';
import { Search, X } from 'lucide-react';

export function FilterBar({
  priorityFilter,
  onPriorityChange,
  searchQuery,
  onSearchChange,
  onResetFilters,
}) {
  const hasActiveFilters = priorityFilter !== 'All' || searchQuery.trim().length > 0;

  return (
    <div className="filter-group">
      <div className="search-input-wrapper">
        <Search size={14} className="search-icon" />
        <input
          type="text"
          className="search-input"
          placeholder="Filter by title..."
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
        />
      </div>

      <div className="select-wrapper">
        <select
          className="select-input"
          value={priorityFilter}
          onChange={(e) => onPriorityChange(e.target.value)}
          aria-label="Filter by priority"
        >
          <option value="All">All Priorities</option>
          <option value="High">High Priority</option>
          <option value="Medium">Medium Priority</option>
          <option value="Low">Low Priority</option>
        </select>
      </div>

      {hasActiveFilters && (
        <button
          onClick={onResetFilters}
          className="btn btn-ghost btn-sm"
          title="Reset all filters"
        >
          <X size={14} /> Reset
        </button>
      )}
    </div>
  );
}

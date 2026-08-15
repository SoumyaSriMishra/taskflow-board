import { useState, useEffect, useCallback } from 'react';
import { api, ApiError } from '../api/client';

export function useBoard(boardId = 1) {
  const [board, setBoard] = useState(null);
  const [stats, setStats] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [priorityFilter, setPriorityFilter] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');

  const fetchBoardData = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const [boardData, statsData] = await Promise.all([
        api.getBoard(boardId),
        api.getBoardStats(boardId),
      ]);
      setBoard(boardData);
      setStats(statsData);
    } catch (err) {
      setError(err.message || 'Failed to load board data');
    } finally {
      setLoading(false);
    }
  }, [boardId]);

  useEffect(() => {
    fetchBoardData();
  }, [fetchBoardData]);

  const createTask = async (taskData) => {
    try {
      setError(null);
      const newTask = await api.createTask(taskData);
      // Re-fetch to guarantee sync with Query A stats and DB order
      await fetchBoardData();
      return newTask;
    } catch (err) {
      setError(err.message || 'Failed to create task');
      throw err;
    }
  };

  const editTask = async (taskId, taskData) => {
    try {
      setError(null);
      const updated = await api.updateTask(taskId, taskData);
      await fetchBoardData();
      return updated;
    } catch (err) {
      setError(err.message || 'Failed to update task');
      throw err;
    }
  };

  const moveTask = async (taskId, targetColumnId) => {
    try {
      setError(null);
      const moved = await api.moveTask(taskId, targetColumnId);
      await fetchBoardData();
      return moved;
    } catch (err) {
      setError(err.message || 'Failed to move task');
      throw err;
    }
  };

  const deleteTask = async (taskId) => {
    try {
      setError(null);
      await api.deleteTask(taskId);
      await fetchBoardData();
    } catch (err) {
      setError(err.message || 'Failed to delete task');
      throw err;
    }
  };

  const dismissError = () => {
    setError(null);
  };

  return {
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
    moveTask,
    deleteTask,
    refresh: fetchBoardData,
    dismissError,
  };
}

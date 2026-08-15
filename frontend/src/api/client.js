const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || import.meta.env.VITE_API_URL || 'http://localhost:8000';

export class ApiError extends Error {
  constructor(message, status = 500, details = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.details = details;
  }
}

async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  try {
    const response = await fetch(url, {
      ...options,
      headers,
    });

    let data = null;
    const contentType = response.headers.get('content-type');
    if (contentType && contentType.includes('application/json')) {
      data = await response.json();
    }

    if (!response.ok) {
      const errorMessage =
        data?.detail ||
        (data?.errors && data.errors[0]?.msg) ||
        `Server returned error ${response.status}: ${response.statusText}`;
      throw new ApiError(errorMessage, response.status, data);
    }

    return data;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    // Network or connection failure
    throw new ApiError(
      `Unable to connect to TaskFlow server. Please ensure the backend is running at ${API_BASE_URL}.`,
      0,
      error
    );
  }
}

export const api = {
  // Boards
  getBoards: () => request('/boards'),
  getBoard: (boardId) => request(`/boards/${boardId}`),
  getBoardStats: (boardId) => request(`/boards/${boardId}/stats`),
  getBoardTasks: (boardId, priority = null) => {
    const query = priority && priority !== 'All' ? `?priority=${encodeURIComponent(priority)}` : '';
    return request(`/boards/${boardId}/tasks${query}`);
  },

  // Tasks
  createTask: (taskData) =>
    request('/tasks', {
      method: 'POST',
      body: JSON.stringify(taskData),
    }),

  updateTask: (taskId, taskData) =>
    request(`/tasks/${taskId}`, {
      method: 'PATCH',
      body: JSON.stringify(taskData),
    }),

  moveTask: (taskId, columnId) =>
    request(`/tasks/${taskId}/move`, {
      method: 'PATCH',
      body: JSON.stringify({ column_id: columnId }),
    }),

  deleteTask: (taskId) =>
    request(`/tasks/${taskId}`, {
      method: 'DELETE',
    }),
};

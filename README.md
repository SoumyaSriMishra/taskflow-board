# TaskFlow — Lightweight Kanban Task Board

TaskFlow is a fast, responsive, monochromatic Trello-style Kanban task board. Built with **FastAPI**, **SQLite**, and **React (Vite)** following the minimalist black-and-white design aesthetic of recruiter Dinesh Gahlot ([dineshgahlot.com](https://dineshgahlot.com)).

🔗 **Repository:** [https://github.com/SoumyaSriMishra/taskflow-board](https://github.com/SoumyaSriMishra/taskflow-board)

---

## 📸 Application Screenshots

### 🏠 Kanban Board Overview
![Home Page](./img/Screenshots/1.home_page.png)

### 🔍 Real-Time Search & Text Highlighting
![Search Text Highlight](./img/Screenshots/2.text_highlight.png)

### 🗑️ Permanent Deletion Warning Dialog
![Delete Confirmation](./img/Screenshots/3.delete_remainder.png)

---

## 🚀 Quick Start (Local Setup)

### 1. Backend Setup (FastAPI)

```bash
# Navigate to backend directory
cd backend

# Create & activate virtual environment (optional)
python -m venv venv
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run initial database seed
python seed.py

# Start FastAPI backend server
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
Backend API will be running at **`http://localhost:8000`** (Swagger docs: **`http://localhost:8000/docs`**).

---

### 2. Frontend Setup (React + Vite)

Open a **new terminal**:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start Vite dev server
npm run dev
```
Open **`http://localhost:5173`** in your browser.

---

### 3. Run Automated Tests

```bash
cd backend
pytest -v
```

---

## 💾 Persistent Storage

- **Local Development:** Data persists in a real SQLite database file (`backend/taskflow.db`). Full relational integrity is guaranteed using foreign keys (`PRAGMA foreign_keys = ON;`) and cascading deletes.
- **Render Production Deployment:** On Render's free tier, the filesystem is ephemeral by default. For production permanence:
  1. Attach a **Render Persistent Disk** mounted at `/data`.
  2. Set the environment variable `TASKFLOW_DB_PATH=/data/taskflow.db`.
  3. The database file will remain permanently persistent across redeploys and restarts.

---

## 📊 Database Schema & Complex SQL Queries

Defined in [`backend/schema.sql`](./backend/schema.sql):

- **`boards`**: `id` (PK), `name`, `created_at`
- **`columns`**: `id` (PK), `board_id` (FK → `boards.id`), `name`, `position`
- **`tasks`**: `id` (PK), `column_id` (FK → `columns.id`), `title` (CHECK non-empty), `description`, `priority` (CHECK Low/Medium/High), `created_at`

### Mandatory SQL Queries (in `backend/app/crud.py`)

1. **Query A — Task Count per Column (GROUP BY + LEFT JOIN):**
   ```sql
   SELECT c.id AS column_id, c.name AS column_name, COUNT(t.id) AS task_count
   FROM columns c
   LEFT JOIN tasks t ON t.column_id = c.id
   WHERE c.board_id = ?
   GROUP BY c.id, c.name
   ORDER BY c.position;
   ```
   *Exposed via `GET /boards/{id}/stats` to display real-time column count badges.*

2. **Query B — Tasks by Priority, Newest First (WHERE + ORDER BY DESC):**
   ```sql
   SELECT t.id, t.title, t.description, t.priority, t.created_at, t.column_id
   FROM tasks t
   JOIN columns c ON c.id = t.column_id
   WHERE c.board_id = ? AND t.priority = ?
   ORDER BY t.created_at DESC;
   ```
   *Exposed via `GET /boards/{id}/tasks?priority=High` to power server-side priority filtering.*

---

## ☁️ Render Deployment Guide

### Backend (Render Web Service)
1. **Repository:** Connect your GitHub repo.
2. **Root Directory:** `backend`
3. **Runtime:** `Python 3`
4. **Build Command:** `pip install -r requirements.txt`
5. **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
6. **Environment Variables:**
   - `ALLOWED_ORIGIN`: `https://your-frontend-subdomain.onrender.com`
   - `TASKFLOW_DB_PATH`: `/data/taskflow.db` (if attaching a persistent disk)

### Frontend (Render Static Site)
1. **Repository:** Connect your GitHub repo.
2. **Root Directory:** `frontend`
3. **Build Command:** `npm install && npm run build`
4. **Publish Directory:** `dist`
5. **Environment Variables:**
   - `VITE_API_BASE_URL`: `https://your-backend-subdomain.onrender.com`

---

## ⚙️ Key Architectural Decisions

1. **Column ID as Status:** Rather than maintaining a duplicate `status` string field, a task's status is inherently represented by its `column_id`.
2. **Server-Side Validation:** Rejects empty or whitespace-only titles with `422 Unprocessable Entity` / `400 Bad Request`.
3. **Dinesh Gahlot Aesthetic:** Strict black-and-white design system with centered DG branding, monochromatic priority pills, and zero color noise.

---

## ⏱️ Time Spent

- **Planning & Database Schema:** 25 mins
- **FastAPI Backend & Tests:** 35 mins
- **React Frontend & Minimalist Styling:** 45 mins
- **Verification & Cleanup:** 25 mins
- **Total:** ~2 hours 10 mins

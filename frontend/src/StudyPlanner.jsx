
import { useEffect, useState } from "react";
import {
  CalendarDays,
  Clock3,
  Plus,
  Trash2,
  CheckCircle2,
  Circle,
  BookOpen,
  Target,
  ClipboardList,
  X,
  Timer,
  AlertCircle
} from "lucide-react";
import "./StudyPlanner.css";

const API = "http://127.0.0.1:8000";

const initialForm = {
  title: "",
  subject: "",
  description: "",
  study_date: new Date().toISOString().split("T")[0],
  start_time: "09:00",
  duration_minutes: 60,
  priority: "Medium"
};

export default function StudyPlanner() {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState(initialForm);

  const getHeaders = () => {
    const token = localStorage.getItem("edusaathi_token");
    return {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`
    };
  };

  const fetchTasks = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await fetch(`${API}/api/study/tasks`, {
        headers: getHeaders()
      });

      if (!response.ok) {
        throw new Error("Tasks load nahi ho paaye. Please login again.");
      }

      const data = await response.json();
      setTasks(Array.isArray(data) ? data : data.tasks || []);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, []);

  const handleFormChange = (e) => {
    const { name, value } = e.target;
    setForm((prev) => ({
      ...prev,
      [name]: name === "duration_minutes" ? Number(value) : value
    }));
  };

  const addTask = async (e) => {
    e.preventDefault();

    if (!form.title.trim() || !form.subject.trim()) {
      setError("Task title aur subject required hain.");
      return;
    }

    try {
      setSaving(true);
      setError("");

      const response = await fetch(`${API}/api/study/tasks`, {
        method: "POST",
        headers: getHeaders(),
        body: JSON.stringify(form)
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Task add nahi hua.");
      }

      setForm(initialForm);
      setShowForm(false);
      await fetchTasks();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  };

  const toggleComplete = async (taskId) => {
    try {
      const response = await fetch(
        `${API}/api/study/tasks/${taskId}/complete`,
        {
          method: "PATCH",
          headers: getHeaders()
        }
      );

      if (!response.ok) {
        throw new Error("Task update nahi hua.");
      }

      await fetchTasks();
    } catch (err) {
      setError(err.message);
    }
  };

  const deleteTask = async (taskId) => {
    if (!window.confirm("Kya aap ye task delete karna chahte hain?")) {
      return;
    }

    try {
      const response = await fetch(
        `${API}/api/study/tasks/${taskId}`,
        {
          method: "DELETE",
          headers: getHeaders()
        }
      );

      if (!response.ok) {
        throw new Error("Task delete nahi hua.");
      }

      await fetchTasks();
    } catch (err) {
      setError(err.message);
    }
  };

  const completedTasks = tasks.filter((task) => task.completed).length;
  const pendingTasks = tasks.length - completedTasks;

  const plannedMinutes = tasks.reduce(
    (total, task) => total + (Number(task.duration_minutes) || 0),
    0
  );

  const progress = tasks.length
    ? Math.round((completedTasks / tasks.length) * 100)
    : 0;

  const sortedTasks = [...tasks].sort((a, b) => {
    if (a.completed !== b.completed) {
      return a.completed ? 1 : -1;
    }
    return (a.study_date || "").localeCompare(b.study_date || "");
  });

  return (
    <div className="study-planner">
      <div className="sp-header">
        <div>
          <h2>Study Planner</h2>
          <p>Plan your learning journey and achieve your daily goals.</p>
        </div>

        <button
          className="sp-primary-btn"
          onClick={() => {
            setError("");
            setShowForm(true);
          }}
        >
          <Plus size={17} style={{ verticalAlign: "middle" }} /> Add New Task
        </button>
      </div>

      {error && (
        <div style={{
          background: "#7f1d1d33",
          border: "1px solid #991b1b",
          color: "#fca5a5",
          padding: "12px 15px",
          borderRadius: "10px",
          marginBottom: "18px",
          display: "flex",
          gap: "9px",
          alignItems: "center"
        }}>
          <AlertCircle size={18} />
          {error}
        </div>
      )}

      <div className="sp-stats">
        <div className="sp-stat-card">
          <span><ClipboardList size={15} /> Total Tasks</span>
          <strong>{tasks.length}</strong>
          <small>All your study tasks</small>
        </div>

        <div className="sp-stat-card">
          <span><CheckCircle2 size={15} /> Completed</span>
          <strong>{completedTasks}</strong>
          <small>Tasks finished</small>
        </div>

        <div className="sp-stat-card">
          <span><Target size={15} /> Pending</span>
          <strong>{pendingTasks}</strong>
          <small>Tasks remaining</small>
        </div>

        <div className="sp-stat-card">
          <span><Timer size={15} /> Planned Minutes</span>
          <strong>{plannedMinutes}</strong>
          <small>Total study time</small>
        </div>
      </div>

      <div className="sp-card sp-progress">
        <h3 className="sp-card-title">Your Study Progress</h3>

        <div className="sp-progress-track">
          <div
            className="sp-progress-fill"
            style={{ width: `${progress}%` }}
          />
        </div>

        <div className="sp-progress-label">
          <span>{completedTasks} of {tasks.length} tasks completed</span>
          <strong>{progress}%</strong>
        </div>
      </div>

      <div className="sp-card">
        <div style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "18px"
        }}>
          <h3 className="sp-card-title" style={{ margin: 0 }}>
            My Study Tasks
          </h3>
          <span style={{ color: "#94a3b8", fontSize: "12px" }}>
            {tasks.length} tasks
          </span>
        </div>

        {loading ? (
          <div className="sp-empty">Loading your study tasks...</div>
        ) : sortedTasks.length === 0 ? (
          <div className="sp-empty">
            <BookOpen size={35} style={{ marginBottom: "12px" }} />
            <h3>No study tasks yet</h3>
            <p>Add your first task and start planning your learning.</p>
          </div>
        ) : (
          <div className="sp-task-list">
            {sortedTasks.map((task) => (
              <div
                className={`sp-task ${task.completed ? "sp-completed" : ""}`}
                key={task.id}
              >
                <div className="sp-task-info">
                  <h4>{task.title}</h4>

                  <p>
                    <BookOpen size={13} style={{ verticalAlign: "middle" }} />{" "}
                    {task.subject}
                    {"  "}•{"  "}
                    <CalendarDays size={13} style={{ verticalAlign: "middle" }} />{" "}
                    {task.study_date}
                    {"  "}•{"  "}
                    <Clock3 size={13} style={{ verticalAlign: "middle" }} />{" "}
                    {task.start_time || "No time"}
                    {"  "}•{"  "}
                    {task.duration_minutes} min
                  </p>

                  {task.description && (
                    <p style={{ marginTop: "5px" }}>{task.description}</p>
                  )}

                  <span className={`sp-priority ${(task.priority || "medium").toLowerCase()}`}>
                    {task.priority || "Medium"} Priority
                  </span>
                </div>

                <div className="sp-task-actions">
                  <button
                    title={task.completed ? "Mark as pending" : "Mark as completed"}
                    onClick={() => toggleComplete(task.id)}
                  >
                    {task.completed ? (
                      <CheckCircle2 size={17} />
                    ) : (
                      <Circle size={17} />
                    )}
                    {task.completed ? "Completed" : "Complete"}
                  </button>

                  <button
                    title="Delete task"
                    onClick={() => deleteTask(task.id)}
                  >
                    <Trash2 size={17} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {showForm && (
        <div
          className="sp-modal-overlay"
          onClick={() => setShowForm(false)}
        >
          <div
            className="sp-modal"
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center"
            }}>
              <h3>Create Study Task</h3>
              <button
                className="sp-icon-btn"
                onClick={() => setShowForm(false)}
                type="button"
              >
                <X size={18} />
              </button>
            </div>

            <form onSubmit={addTask}>
              <div className="sp-form-group">
                <label>Task Title *</label>
                <input
                  name="title"
                  value={form.title}
                  onChange={handleFormChange}
                  placeholder="e.g. Complete DSA practice"
                  required
                />
              </div>

              <div className="sp-form-group">
                <label>Subject *</label>
                <input
                  name="subject"
                  value={form.subject}
                  onChange={handleFormChange}
                  placeholder="e.g. Data Structures"
                  required
                />
              </div>

              <div className="sp-form-group">
                <label>Description</label>
                <textarea
                  name="description"
                  value={form.description}
                  onChange={handleFormChange}
                  placeholder="Write task details..."
                  rows="3"
                />
              </div>

              <div className="sp-form-group">
                <label>Study Date *</label>
                <input
                  type="date"
                  name="study_date"
                  value={form.study_date}
                  onChange={handleFormChange}
                  required
                />
              </div>

              <div className="sp-form-group">
                <label>Start Time</label>
                <input
                  type="time"
                  name="start_time"
                  value={form.start_time}
                  onChange={handleFormChange}
                />
              </div>

              <div className="sp-form-group">
                <label>Duration (minutes)</label>
                <input
                  type="number"
                  name="duration_minutes"
                  min="1"
                  value={form.duration_minutes}
                  onChange={handleFormChange}
                  required
                />
              </div>

              <div className="sp-form-group">
                <label>Priority</label>
                <select
                  name="priority"
                  value={form.priority}
                  onChange={handleFormChange}
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                </select>
              </div>

              <div className="sp-modal-actions">
                <button
                  type="button"
                  className="sp-secondary-btn"
                  onClick={() => setShowForm(false)}
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  className="sp-primary-btn"
                  disabled={saving}
                >
                  {saving ? "Saving..." : "Save Task"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}


import { useEffect, useMemo, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, LineChart,
  Line
} from "recharts";
import {
  TrendingUp, Clock3, BookOpen, Target,
  Award, Activity, RefreshCw
} from "lucide-react";
import "./Analytics.css";

const API = "http://127.0.0.1:8000";
const COLORS = ["#818cf8", "#34d399", "#fbbf24", "#f472b6", "#38bdf8"];

export default function Analytics() {
  const [tasks, setTasks] = useState([]);
  const [quizData, setQuizData] = useState({});
  const [learningData, setLearningData] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const headers = {
    Authorization: `Bearer ${localStorage.getItem("edusaathi_token")}`
  };

  const loadAnalytics = async () => {
    setLoading(true);
    setError("");

    try {
      const endpoints = [
        `${API}/api/study/tasks`,
        `${API}/api/quiz/history`,
        `${API}/api/learning/progress/summary`
      ];

      const results = await Promise.all(
        endpoints.map(async (url) => {
          const response = await fetch(url, { headers });
          if (!response.ok) return {};
          return response.json();
        })
      );

      const [taskResult, quizResult, learningResult] = results;

      setTasks(
        Array.isArray(taskResult)
          ? taskResult
          : taskResult.tasks || []
      );
      setQuizData(quizResult || {});
      setLearningData(learningResult || {});
    } catch {
      setError("Analytics data load nahi ho paaya. Backend check karein.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics();
  }, []);

  const completedTasks = tasks.filter((task) => task.completed).length;
  const totalTasks = tasks.length;

  const totalMinutes = tasks.reduce(
    (sum, task) => sum + (Number(task.duration_minutes) || 0),
    0
  );

  const studyHours = (totalMinutes / 60).toFixed(1);

  const quizAttempts =
    quizData.attempts ||
    quizData.history ||
    quizData.results ||
    [];

  const quizTotal =
    quizData.total_attempts ??
    quizData.total ??
    quizAttempts.length ??
    0;

  const quizScores = quizAttempts
    .map((item) => Number(item.score ?? item.percentage ?? 0))
    .filter((score) => !Number.isNaN(score));

  const averageScore = quizScores.length
    ? Math.round(
        quizScores.reduce((sum, score) => sum + score, 0) /
        quizScores.length
      )
    : 0;

  const taskProgress = totalTasks
    ? Math.round((completedTasks / totalTasks) * 100)
    : 0;

  const weeklyData = useMemo(() => {
    const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    const today = new Date();

    return Array.from({ length: 7 }, (_, index) => {
      const date = new Date(today);
      date.setDate(today.getDate() - (6 - index));

      const dateString = [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
      ].join("-");

      const dayTasks = tasks.filter(
        (task) => task.study_date === dateString
      );

      const minutes = dayTasks.reduce(
        (sum, task) =>
          sum + (task.completed
            ? Number(task.duration_minutes) || 0
            : 0),
        0
      );

      return {
        day: days[date.getDay()],
        hours: Number((minutes / 60).toFixed(1))
      };
    });
  }, [tasks]);

  const subjectData = useMemo(() => {
    const subjects = {};

    tasks.forEach((task) => {
      const subject = task.subject || "Other";
      if (!subjects[subject]) {
        subjects[subject] = 0;
      }
      if (task.completed) {
        subjects[subject] += Number(task.duration_minutes) || 0;
      }
    });

    return Object.entries(subjects).map(([name, minutes]) => ({
      name,
      hours: Number((minutes / 60).toFixed(1))
    }));
  }, [tasks]);

  const learningSummary =
    learningData.data || learningData.summary || learningData;

  const courseCount =
    learningSummary.total_courses ??
    learningSummary.courses ??
    learningSummary.enrolled_courses ??
    0;

  const lessonsCompleted =
    learningSummary.completed_lessons ??
    learningSummary.lessons_completed ??
    0;

  if (loading) {
    return (
      <div className="analytics-page">
        <div className="analytics-loading">
          <RefreshCw className="analytics-spin" size={25} />
          <p>Preparing your learning analytics...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="analytics-page">
      <div className="analytics-header">
        <div>
          <h2>Learning Analytics</h2>
          <p>Track your performance, consistency and learning journey.</p>
        </div>

        <button className="analytics-refresh" onClick={loadAnalytics}>
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && <div className="analytics-error">{error}</div>}

      <div className="analytics-stats">
        <div className="analytics-stat">
          <div className="analytics-stat-icon purple">
            <Clock3 size={21} />
          </div>
          <span>Total Study Hours</span>
          <strong>{studyHours}</strong>
          <small>Based on planned tasks</small>
        </div>

        <div className="analytics-stat">
          <div className="analytics-stat-icon green">
            <Target size={21} />
          </div>
          <span>Task Completion</span>
          <strong>{taskProgress}%</strong>
          <small>{completedTasks} of {totalTasks} tasks</small>
        </div>

        <div className="analytics-stat">
          <div className="analytics-stat-icon yellow">
            <Award size={21} />
          </div>
          <span>Quiz Average</span>
          <strong>{averageScore}%</strong>
          <small>{quizTotal} quiz attempts</small>
        </div>

        <div className="analytics-stat">
          <div className="analytics-stat-icon blue">
            <BookOpen size={21} />
          </div>
          <span>Lessons Completed</span>
          <strong>{lessonsCompleted}</strong>
          <small>{courseCount} courses enrolled</small>
        </div>
      </div>

      <div className="analytics-grid">
        <div className="analytics-card analytics-wide">
          <div className="analytics-card-heading">
            <div>
              <h3>Weekly Study Activity</h3>
              <p>Completed task hours over the last 7 days</p>
            </div>
            <Activity size={20} />
          </div>

          <div className="analytics-chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={weeklyData}>
                <CartesianGrid stroke="#263247" strokeDasharray="4 4" />
                <XAxis dataKey="day" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{
                    background: "#111827",
                    border: "1px solid #334155",
                    borderRadius: "10px",
                    color: "#fff"
                  }}
                />
                <Bar
                  dataKey="hours"
                  name="Study Hours"
                  fill="#818cf8"
                  radius={[6, 6, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="analytics-card">
          <div className="analytics-card-heading">
            <div>
              <h3>Task Overview</h3>
              <p>Completed vs pending</p>
            </div>
            <TrendingUp size={20} />
          </div>

          <div className="analytics-chart">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={[
                    { name: "Completed", value: completedTasks },
                    { name: "Pending", value: totalTasks - completedTasks }
                  ]}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={58}
                  outerRadius={88}
                  paddingAngle={5}
                >
                  <Cell fill="#34d399" />
                  <Cell fill="#818cf8" />
                </Pie>
                <Tooltip
                  contentStyle={{
                    background: "#111827",
                    border: "1px solid #334155",
                    borderRadius: "10px",
                    color: "#fff"
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>

          <div className="analytics-legend">
            <span><i className="legend-green" /> Completed: {completedTasks}</span>
            <span><i className="legend-purple" /> Pending: {pendingTasksValue(totalTasks, completedTasks)}</span>
          </div>
        </div>

        <div className="analytics-card">
          <div className="analytics-card-heading">
            <div>
              <h3>Subject-wise Progress</h3>
              <p>Completed study hours by subject</p>
            </div>
            <BookOpen size={20} />
          </div>

          {subjectData.length ? (
            <div className="analytics-chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={subjectData} layout="vertical">
                  <CartesianGrid stroke="#263247" strokeDasharray="4 4" />
                  <XAxis type="number" stroke="#94a3b8" />
                  <YAxis
                    dataKey="name"
                    type="category"
                    width={75}
                    stroke="#94a3b8"
                  />
                  <Tooltip
                    contentStyle={{
                      background: "#111827",
                      border: "1px solid #334155",
                      borderRadius: "10px",
                      color: "#fff"
                    }}
                  />
                  <Bar dataKey="hours" name="Hours" fill="#38bdf8" radius={[0, 6, 6, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="analytics-empty">Add study tasks to see subject progress.</div>
          )}
        </div>

        <div className="analytics-card">
          <div className="analytics-card-heading">
            <div>
              <h3>Learning Consistency</h3>
              <p>Daily completed study hours</p>
            </div>
            <Activity size={20} />
          </div>

          <div className="analytics-chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={weeklyData}>
                <CartesianGrid stroke="#263247" strokeDasharray="4 4" />
                <XAxis dataKey="day" stroke="#94a3b8" />
                <YAxis stroke="#94a3b8" />
                <Tooltip
                  contentStyle={{
                    background: "#111827",
                    border: "1px solid #334155",
                    borderRadius: "10px",
                    color: "#fff"
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="hours"
                  name="Study Hours"
                  stroke="#34d399"
                  strokeWidth={3}
                  dot={{ fill: "#34d399", r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}

function pendingTasksValue(total, completed) {
  return total - completed;
}

import SettingsPage from "./Settings";
import HelpCenter from "./HelpCenter";

import Analytics from "./Analytics";
import StudyPlanner from "./StudyPlanner";
import { useEffect, useState } from "react";
import Auth from "./Auth";
import Quiz from "./Quiz";
import {
  LayoutDashboard, BookOpen, Bot, FileText,
  BrainCircuit, CalendarDays, ChartNoAxesCombined,
  Settings, Search, Bell, ChevronRight,
  Clock3, Trophy, Target, ArrowUpRight,
  Menu, X, Sparkles, CircleHelp, GraduationCap,
  Play, Zap, LogOut, UserCircle, History, Trash2, RefreshCw
} from "lucide-react";

const API = "http://127.0.0.1:8000";

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "My Profile", icon: UserCircle },
  { label: "My Learning", icon: BookOpen },
  { label: "AI Tutor", icon: Bot },
  { label: "PDF Assistant", icon: FileText },
  { label: "Chat History", icon: History },
  { label: "AI Quiz", icon: BrainCircuit },
  { label: "Study Planner", icon: CalendarDays },
  { label: "Analytics", icon: ChartNoAxesCombined },
  { label: "Settings", icon: Settings },
  { label: "Help Center", icon: CircleHelp },
];

const activities = [
  { title: "Introduction to NLP", detail: "Completed a lesson", time: "10:30 AM", icon: BookOpen },
  { title: "AI Tutor Session", detail: "Asked 5 questions", time: "Yesterday", icon: Bot },
  { title: "Python Quiz", detail: "Scored 90%", time: "Yesterday", icon: Trophy },
];

function App() {
  const [active, setActive] = useState("Overview");
  const [searchOpen, setSearchOpen] = useState(false);
  function handleSearchKeyDown(e) {
  if (e.key === "Enter" && filteredSearchItems.length > 0) {
    openSearchResult(filteredSearchItems[0]);
  }

  if (e.key === "Escape") {
    setSearchOpen(false);
  }
}
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const searchablePages = [
    ...navigation.map(item => ({
      label: item.label,
      target: item.label,
      description: "Open " + item.label
    })),
    {
      label: "Python Programming",
      target: "My Learning",
      description: "Find Python courses"
    },
    {
      label: "Machine Learning",
      target: "My Learning",
      description: "Explore Machine Learning courses"
    },
    {
      label: "Natural Language Processing",
      target: "My Learning",
      description: "Explore NLP courses"
    },
    {
      label: "Notifications",
      target: "Notifications",
      description: "View your notifications"
    }
  ];
  const [searchQuery, setSearchQuery] = useState("");
  
  
const filteredSearchItems = searchQuery.trim()
  ? searchablePages.filter((item) =>
      item.label.toLowerCase().includes(searchQuery.trim().toLowerCase())
    )
  : [];

function openSearchResult(item) {
  if (item.target === "Notifications") {
    setNotificationsOpen(true);
  } else {
    setActive(item.target);
  }

  setSearchQuery("");
  setSearchOpen(false);
}

function handleSearchKeyDown(e) {
  if (e.key === "Enter" && filteredSearchItems.length > 0) {
    openSearchResult(filteredSearchItems[0]);
  }

  if (e.key === "Escape") {
    setSearchOpen(false);
  }
}

  const [profileOpen, setProfileOpen] = useState(false);
  const [apiStatus, setApiStatus] = useState("Checking...");
  const [user, setUser] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
const [notifications, setNotifications] = useState([
  {
    id: 1,
    title: "Welcome to EduSaathi AI",
    detail: "Your learning dashboard is ready.",
    time: "Just now",
    read: false
  },
  {
    id: 2,
    title: "Continue Learning",
    detail: "Explore your courses and complete your lessons.",
    time: "Today",
    read: false
  },
  {
    id: 3,
    title: "AI Tutor Available",
    detail: "Ask your AI Tutor any study question.",
    time: "Today",
    read: false
  }
]);
  const [dashboardData, setDashboardData] = useState({
    courses: 0,
    completed_lessons: 0,
    study_hours: 0,
    quiz_average: 0
  });

  useEffect(() => {
    async function checkUser() {
      const token = localStorage.getItem("edusaathi_token");

      try {
        const healthResponse = await fetch(`${API}/api/health`);

        if (!healthResponse.ok) throw new Error("Backend offline");

        setApiStatus("Connected");

        if (token) {
          const profileResponse = await fetch(`${API}/api/auth/me`, {
            headers: {
              Authorization: `Bearer ${token}`
            }
          });

          if (!profileResponse.ok) {
            throw new Error("Session expired");
          }

          const profile = await profileResponse.json();
          setUser(profile);
        }
      } catch (error) {
        if (error.message === "Session expired") {
          localStorage.removeItem("edusaathi_token");
        }

        if (
          error.message === "Backend offline" ||
          error.message.includes("fetch")
        ) {
          setApiStatus("Offline");
        }
      } finally {
        setCheckingAuth(false);
      }
    }

    checkUser();
  }, []);

  useEffect(() => {
    async function loadDashboard() {
      try {
        const response = await fetch(`${API}/api/dashboard/summary`);

        if (!response.ok) {
          throw new Error("Could not load dashboard data");
        }

        const result = await response.json();

        if (result.success && result.data) {
          setDashboardData(result.data);
        }
      } catch (error) {
        console.error("Dashboard data error:", error);
      }
    }

    loadDashboard();
  }, []);

  function handleLogout() {
    localStorage.removeItem("edusaathi_token");
    setUser(null);
    setActive("Overview");
  }

const profileMenuButtonStyle = {
  display: "flex",
  alignItems: "center",
  gap: 10,
  width: "100%",
  padding: 11,
  marginTop: 6,
  border: "none",
  borderRadius: 8,
  background: "#19243a",
  color: "white",
  cursor: "pointer",
  textAlign: "left"
};


  if (checkingAuth) {
    return (
      <div style={{
        minHeight: "100vh",
        display: "grid",
        placeItems: "center",
        background: "#090d19",
        color: "#a78bfa",
        fontSize: 18
      }}>
        Loading EduSaathi AI...
      </div>
    );
  }

  if (!user) {
    return <Auth onLogin={setUser} />;
  }

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <div
          className="mobile-overlay"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside className={`sidebar ${sidebarOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <GraduationCap size={25} />
          </div>

          <div>
            <h2>EduSaathi<span>.AI</span></h2>
            <small>YOUR LEARNING COMPANION</small>
          </div>

          <button
            className="close-menu"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={19} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="nav-list">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.label}
                className={`nav-item ${active === item.label ? "active" : ""}`}
                onClick={() => {
                  setActive(item.label);
                  setSidebarOpen(false);
                }}
              >
                <Icon size={19} />
                <span>{item.label}</span>
                {active === item.label && <ChevronRight size={16} />}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="upgrade-card">
            <div className="upgrade-icon">
              <Sparkles size={19} />
            </div>

            <h3>Learn Smarter</h3>
            <p>Your AI-powered learning journey starts here.</p>

            <button onClick={() => setActive("AI Tutor")}>
              Explore AI Tutor <ArrowUpRight size={15} />
            </button>
          </div>

          <div className="profile">
            <div className="avatar">
              {user.full_name?.charAt(0).toUpperCase() || "S"}
            </div>

            <div className="profile-info">
              <strong>{user.full_name}</strong>
              <small>{user.email}</small>
            </div>

            <button
              onClick={handleLogout}
              title="Logout"
              aria-label="Logout"
              style={{
                background: "transparent",
                border: "none",
                color: "#fb7185",
                cursor: "pointer",
                padding: 8
              }}
            >
              <LogOut size={19} />
            </button>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="menu-button"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={22} />
            </button>

            <div>
              <div className="breadcrumb">
                Workspace / <span>{active}</span>
              </div>
              <h2>{active}</h2>
            </div>
          </div>

          <div className="topbar-right">
            
<div style={{ position: "relative" }}>
  <div className="search-box">
    <Search size={17} />
    <input
      value={searchQuery}
      onChange={e => {
        setSearchQuery(e.target.value);
        setSearchOpen(true);
      }}
      onFocus={() => setSearchOpen(true)}
      onKeyDown={handleSearchKeyDown}
      placeholder="Search anything..."
    />
    <kbd>Enter</kbd>
  </div>

  {searchOpen && searchQuery.trim() && (
    <div style={{
      position: "absolute",
      top: 48,
      left: 0,
      width: 300,
      maxWidth: "85vw",
      maxHeight: 320,
      overflowY: "auto",
      background: "#111a2e",
      border: "1px solid #39445f",
      borderRadius: 12,
      padding: 10,
      zIndex: 9999,
      boxShadow: "0 15px 40px rgba(0,0,0,.4)"
    }}>
      {filteredSearchItems.length > 0 ? (
        filteredSearchItems.map((item, index) => (
          <button
            key={index}
            onClick={() => openSearchResult(item)}
            style={{
              display: "block",
              width: "100%",
              textAlign: "left",
              padding: 12,
              marginBottom: 5,
              border: "none",
              borderRadius: 8,
              background: "#19243a",
              color: "white",
              cursor: "pointer"
            }}
          >
            <strong>{item.label}</strong>
            <small style={{
              display: "block",
              color: "#aab3ca",
              marginTop: 5
            }}>
              {item.description}
            </small>
          </button>
        ))
      ) : (
        <p style={{
          color: "#aab3ca",
          textAlign: "center",
          padding: 12
        }}>
          No results found.
        </p>
      )}
    </div>
  )}
</div>


            <div style={{ position: "relative" }}>
  <button
    className="icon-button"
    onClick={() => setNotificationsOpen(prev => !prev)}
    aria-label="Notifications"
    title="Notifications"
  >
    <Bell size={19} />

    {notifications.some(n => !n.read) && (
      <span style={{
        position: "absolute",
        top: 3,
        right: 3,
        width: 8,
        height: 8,
        borderRadius: "50%",
        background: "#f87171"
      }} />
    )}
  </button>

  {notificationsOpen && (
    <div style={{
      position: "absolute",
      top: 48,
      right: 0,
      width: 320,
      maxWidth: "85vw",
      background: "#111a2e",
      border: "1px solid #39445f",
      borderRadius: 14,
      padding: 16,
      zIndex: 9999,
      color: "white",
      boxShadow: "0 15px 40px rgba(0,0,0,.4)"
    }}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center"
      }}>
        <div>
          <h3 style={{ margin: 0 }}>Notifications</h3>
          <small style={{ color: "#aab3ca" }}>
            {notifications.filter(n => !n.read).length} unread
          </small>
        </div>

        <button
          onClick={() => setNotificationsOpen(false)}
          style={{
            background: "transparent",
            border: 0,
            color: "white",
            cursor: "pointer"
          }}
        >
          <X size={19} />
        </button>
      </div>

      <div style={{ maxHeight: 300, overflowY: "auto", marginTop: 15 }}>
        {notifications.length === 0 ? (
          <p style={{ color: "#aab3ca", textAlign: "center" }}>
            No notifications
          </p>
        ) : (
          notifications.map(n => (
            <div
              key={n.id}
              style={{
                padding: 12,
                marginBottom: 9,
                borderRadius: 10,
                background: n.read ? "#0d1425" : "#202c49",
                border: "1px solid #39445f"
              }}
            >
              <div style={{
                display: "flex",
                justifyContent: "space-between"
              }}>
                <strong style={{ fontSize: 13 }}>{n.title}</strong>

                {!n.read && (
                  <span style={{ color: "#a78bfa" }}>●</span>
                )}
              </div>

              <p style={{
                fontSize: 12,
                color: "#aab3ca",
                margin: "7px 0"
              }}>
                {n.detail}
              </p>

              <small style={{ color: "#718096" }}>{n.time}</small>

              {!n.read && (
                <button
                  onClick={() => setNotifications(prev =>
                    prev.map(item =>
                      item.id === n.id
                        ? { ...item, read: true }
                        : item
                    )
                  )}
                  style={{
                    display: "block",
                    marginTop: 8,
                    background: "transparent",
                    border: 0,
                    color: "#a78bfa",
                    cursor: "pointer",
                    fontSize: 12
                  }}
                >
                  Mark as read
                </button>
              )}
            </div>
          ))
        )}
      </div>

      <div style={{
        display: "flex",
        justifyContent: "space-between",
        borderTop: "1px solid #39445f",
        paddingTop: 12,
        marginTop: 10
      }}>
        <button
          onClick={() => setNotifications(prev =>
            prev.map(n => ({ ...n, read: true }))
          )}
          style={{
            background: "transparent",
            border: 0,
            color: "#a78bfa",
            cursor: "pointer"
          }}
        >
          Mark all read
        </button>

        <button
          onClick={() => setNotifications([])}
          style={{
            background: "transparent",
            border: 0,
            color: "#fb7185",
            cursor: "pointer"
          }}
        >
          Clear all
        </button>
      </div>
    </div>
  )}
</div>

            
<div style={{ position: "relative" }}>
  <button
    className="avatar top-avatar"
    onClick={() => setProfileOpen(prev => !prev)}
    title="My Account"
    aria-label="Open profile menu"
    style={{
      cursor: "pointer",
      border: "none"
    }}
  >
    {user.full_name?.charAt(0).toUpperCase() || "S"}
  </button>

  {profileOpen && (
    <div style={{
      position: "absolute",
      top: 48,
      right: 0,
      width: 230,
      padding: 14,
      borderRadius: 12,
      background: "#111a2e",
      border: "1px solid #39445f",
      color: "white",
      zIndex: 9999,
      boxShadow: "0 15px 40px rgba(0,0,0,.4)"
    }}>
      <strong>{user.full_name}</strong>
      <p style={{
        color: "#aab3ca",
        fontSize: 12,
        overflowWrap: "anywhere"
      }}>
        {user.email}
      </p>

      <button
        onClick={() => {
          setActive("My Profile");
          setProfileOpen(false);
        }}
        style={profileMenuButtonStyle}
      >
        <UserCircle size={16} /> My Profile
      </button>

      <button
        onClick={() => {
          setActive("Settings");
          setProfileOpen(false);
        }}
        style={profileMenuButtonStyle}
      >
        <Settings size={16} /> Settings
      </button>

      <button
        onClick={handleLogout}
        style={{
          ...profileMenuButtonStyle,
          color: "#fb7185"
        }}
      >
        <LogOut size={16} /> Logout
      </button>
    </div>
  )}
</div>

          </div>
        </header>

        <div className="dashboard-content">

          {/* MY PROFILE */}
          {active === "My Profile" && (
            <section className="panel" style={{ padding: 30, marginBottom: 25 }}>
              <div className="ai-panel-icon">
                <UserCircle size={32} />
              </div>

              <h2 style={{ marginTop: 20 }}>Student Profile</h2>

              <p style={{ color: "#aab3ca" }}>
                Manage and view your personal account information.
              </p>

              <div style={{
                marginTop: 30,
                padding: 22,
                borderRadius: 14,
                background: "#0d1425",
                border: "1px solid #303951",
                lineHeight: 2.8
              }}>
                <p><strong>Full Name:</strong> {user.full_name}</p>
                <p><strong>Email Address:</strong> {user.email}</p>
                <p><strong>Student ID:</strong> {user.id}</p>
                <p><strong>Account Role:</strong> {user.role}</p>
                <p>
                  <strong>Account Status:</strong>{" "}
                  <span style={{ color: "#4ade80" }}>Active</span>
                </p>
              </div>

              <button
                className="primary-button"
                style={{ marginTop: 25 }}
                onClick={() => setActive("Overview")}
              >
                Back to Dashboard <ArrowUpRight size={17} />
              </button>

              <button
                className="primary-button"
                style={{
                  marginTop: 25,
                  marginLeft: 12,
                  background: "#7f1d1d"
                }}
                onClick={handleLogout}
              >
                <LogOut size={17} /> Logout
              </button>
            </section>
          )}

          {/* DASHBOARD */}
          {active === "Overview" && (
            <>
              <section className="welcome-section">
                <div>
                  <div className="eyebrow">
                    <Sparkles size={15} /> YOUR PERSONAL AI LEARNING SPACE
                  </div>

                  <h1>
                    Welcome back, <span>{user.full_name}!</span> 👋
                  </h1>

                  <p>
                    Every small step takes you closer to your goals.
                    Let's learn something amazing today.
                  </p>
                </div>

                <div className="date-chip">
                  <CalendarDays size={16} /> Your Learning Dashboard
                </div>
              </section>

              <section className="hero-card">
                <div className="hero-content">
                  <div className="hero-tag">
                    <Zap size={14} /> AI POWERED LEARNING
                  </div>

                  <h2>
                    Unlock your potential<br />
                    with <span>intelligent learning.</span>
                  </h2>

                  <p>
                    Your personal AI companion helps you understand concepts,
                    prepare for exams and achieve more.
                  </p>

                  <button
                    className="primary-button"
                    onClick={() => setActive("AI Tutor")}
                  >
                    Start Learning <ArrowUpRight size={17} />
                  </button>
                </div>

                <div className="hero-art">
                  <div className="orbit orbit-one"></div>
                  <div className="orbit orbit-two"></div>

                  <div className="hero-core">
                    <BrainCircuit size={76} />
                  </div>

                  <div className="floating-chip chip-one">
                    <Sparkles size={15} /> Smart AI
                  </div>

                  <div className="floating-chip chip-two">
                    <BookOpen size={15} /> Learn Daily
                  </div>
                </div>
              </section>

              <section className="stats-grid">
                <StatCard icon={BookOpen} title="Active Courses" value={dashboardData.courses} note="Your learning paths" color="purple" />
                <StatCard icon={Clock3} title="Study Hours" value={`${dashboardData.study_hours}h`} note="Total learning time" color="blue" />
                <StatCard icon={Target} title="Quiz Average" value={`${dashboardData.quiz_average}%`} note="Across your quizzes" color="green" />
                <StatCard icon={Trophy} title="Completed Lessons" value={dashboardData.completed_lessons} note="Lessons completed" color="orange" />
              </section>

              <section className="content-grid">
                <div className="panel courses-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Continue Learning</h3>
                      <p>Pick up where you left off</p>
                    </div>

                    <button className="text-button" onClick={() => setActive("My Learning")}>
                      View all <ArrowUpRight size={15} />
                    </button>
                  </div>

                  <CourseCard title="Natural Language Processing" category="ARTIFICIAL INTELLIGENCE" progress={72} color="violet" icon="NLP" />
                  <CourseCard title="Python Programming" category="PROGRAMMING" progress={45} color="cyan" icon="PY" />
                  <CourseCard title="Machine Learning" category="DATA SCIENCE" progress={28} color="pink" icon="ML" />
                </div>

                <div className="panel goal-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Weekly Goal</h3>
                      <p>Your learning consistency</p>
                    </div>
                    <Target size={20} className="muted-icon" />
                  </div>

                  <div className="goal-circle">
                    <div className="goal-inner">
                      <strong>75%</strong>
                      <span>Completed</span>
                    </div>
                  </div>

                  <h4>You're doing great!</h4>
                  <p className="goal-caption">
                    Complete one more learning session to reach your weekly goal.
                  </p>

                  <div className="goal-meta">
                    <span>Weekly progress</span>
                    <strong>6 / 8 hours</strong>
                  </div>

                  <div className="progress-track">
                    <div className="progress-fill green-fill" style={{ width: "75%" }} />
                  </div>
                </div>
              </section>

              <section className="content-grid bottom-grid">
                <div className="panel activity-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Recent Activity</h3>
                      <p>Your latest learning activities</p>
                    </div>
                    <button
                      className="text-button"
                      onClick={() => setActive("Chat History")}
                    >
                      See history <ArrowUpRight size={15} />
                    </button>
                  </div>

                  {activities.map((activity, index) => {
                    const Icon = activity.icon;

                    return (
                      <div className="activity-item" key={index}>
                        <div className="activity-icon"><Icon size={19} /></div>
                        <div className="activity-text">
                          <strong>{activity.title}</strong>
                          <span>{activity.detail}</span>
                        </div>
                        <small>{activity.time}</small>
                      </div>
                    );
                  })}
                </div>

                <div className="panel ai-panel">
                  <div className="ai-panel-icon"><Bot size={26} /></div>
                  <div className="ai-label"><span></span> YOUR AI ASSISTANT</div>
                  <h3>Need help with<br />something?</h3>
                  <p>
                    Ask your AI tutor to explain concepts, solve problems
                    or create a study plan.
                  </p>

                  <button
                    className="primary-button full-button"
                    onClick={() => setActive("AI Tutor")}
                  >
                    Ask AI Tutor <ArrowUpRight size={17} />
                  </button>
                </div>
              </section>
            </>
          )}
{/* MY LEARNING */}
{active === "My Learning" && <MyLearning />}
{/* AI QUIZ */}
{active === "AI Quiz" && <Quiz />}
          {/* AI TUTOR */}
          {active === "AI Tutor" && <AITutor />}
{/* STUDY PLANNER */}
{active === "Study Planner" && <StudyPlanner />}
{active === "Analytics" && <Analytics />}
          {/* PDF ASSISTANT */}
          {active === "PDF Assistant" && <PDFAssistant />}

          {/* PERMANENT CHAT HISTORY */}
          {active === "Chat History" && <ChatHistoryPage user={user} />}
{/* SETTINGS */}
{active === "Settings" && (
  <SettingsPage user={user} onLogout={handleLogout} />
)}
{/* HELP CENTER */}
{active === "Help Center" && (
  <HelpCenter />
)}
          {/* OTHER MODULES */}
          {active !== "Overview" &&
            active !== "My Profile" &&
            active !== "My Learning" &&
            active !== "AI Quiz" &&
            active !== "AI Tutor" &&
            active !== "PDF Assistant" &&
            active !== "Chat History" &&
            active !== "Study Planner" &&
            active !== "Analytics" &&
            active !== "Settings" &&
            active !== "Help Center" &&(
              <section className="panel">
    <h2>{active}</h2>
    <p>This module is being developed for EduSaathi AI. More features will be available here soon.</p>
  </section>
)}

          <footer className="footer">
            <span>© 2026 EduSaathi AI. Learn without limits.</span>

            <span className="api-status">
              <span className={apiStatus === "Connected" ? "status-dot" : "status-dot offline"} />
              Backend: {apiStatus}
            </span>
          </footer>
        </div>
      </main>
    </div>
  );
}

function MyLearning() {
  const [courses, setCourses] = useState([]);
  const [summary, setSummary] = useState(null);
  const [selectedCourse, setSelectedCourse] = useState(null);
  const [lessons, setLessons] = useState([]);
  const [selectedLesson, setSelectedLesson] = useState(null);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [lessonLoading, setLessonLoading] = useState(false);
  const [completing, setCompleting] = useState(false);
  const [error, setError] = useState("");

  const token = localStorage.getItem("edusaathi_token");

  async function loadCourses() {
    setLoading(true);
    setError("");

    try {
      const headers = {
        Authorization: `Bearer ${token}`
      };

      const [courseResponse, summaryResponse] = await Promise.all([
        fetch(`${API}/api/learning/courses`, { headers }),
        fetch(`${API}/api/learning/progress/summary`, { headers })
      ]);

      const courseData = await courseResponse.json();
      const summaryData = await summaryResponse.json();

      if (!courseResponse.ok) {
        throw new Error(courseData.detail || "Could not load courses");
      }

      if (!summaryResponse.ok) {
        throw new Error(summaryData.detail || "Could not load progress");
      }

      const courseList = Array.isArray(courseData)
        ? courseData
        : courseData.courses || [];

      setCourses(courseList);
      setSummary(summaryData);

      // Refresh selected course data after completing a lesson.
      if (selectedCourse) {
        const updatedCourse = courseList.find(
          course => course.id === selectedCourse.id
        );

        if (updatedCourse) {
          setSelectedCourse(updatedCourse);
        }
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadCourses();
  }, []);

  async function openCourse(course) {
    setSelectedCourse(course);
    setSelectedLesson(null);
    setLessons([]);
    setLessonLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API}/api/learning/courses/${course.id}/lessons`,
        {
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not load lessons");
      }

      setLessons(data.lessons || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLessonLoading(false);
    }
  }

  async function completeLesson(lesson) {
    if (!selectedCourse || completing || lesson.completed) return;

    setCompleting(true);
    setError("");

    try {
      const response = await fetch(
        `${API}/api/learning/lessons/${lesson.lesson_id}/complete`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`
          }
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not complete lesson");
      }

      setLessons(prev =>
        prev.map(item =>
          item.lesson_id === lesson.lesson_id
            ? { ...item, completed: true }
            : item
        )
      );

      setSelectedLesson(prev =>
        prev?.lesson_id === lesson.lesson_id
          ? { ...prev, completed: true }
          : prev
      );

      await loadCourses();
    } catch (err) {
      setError(err.message);
    } finally {
      setCompleting(false);
    }
  }

  const filteredCourses = courses.filter(course =>
    `${course.title} ${course.category || ""}`
      .toLowerCase()
      .includes(search.toLowerCase())
  );

  const completedCount = lessons.filter(item => item.completed).length;

  if (loading) {
    return (
      <section className="panel" style={{ padding: 30 }}>
        <p style={{ color: "#a78bfa" }}>Loading your learning dashboard...</p>
      </section>
    );
  }

  return (
    <section style={{ marginBottom: 25 }}>
      <div className="welcome-section">
        <div>
          <div className="eyebrow">
            <BookOpen size={15} /> PERSONALIZED LEARNING
          </div>
          <h1>My <span>Learning</span> 📚</h1>
          <p>Explore your courses, learn lessons and track your progress.</p>
        </div>

        <button
          className="primary-button"
          onClick={loadCourses}
          disabled={loading}
        >
          <RefreshCw size={16} /> Refresh
        </button>
      </div>

      {error && (
        <div style={{
          padding: 14,
          marginBottom: 18,
          borderRadius: 10,
          color: "#fecaca",
          background: "#451a1a",
          border: "1px solid #7f1d1d"
        }}>
          {error}
        </div>
      )}

      {summary && (
        <div className="stats-grid">
          <StatCard
            icon={BookOpen}
            title="Enrolled Courses"
            value={summary.total_courses}
            note="Your learning paths"
            color="purple"
          />
          <StatCard
            icon={Target}
            title="Total Lessons"
            value={summary.total_lessons}
            note="Across all courses"
            color="blue"
          />
          <StatCard
            icon={Trophy}
            title="Completed"
            value={summary.completed_lessons}
            note="Lessons finished"
            color="green"
          />
          <StatCard
            icon={ChartNoAxesCombined}
            title="Overall Progress"
            value={`${summary.overall_progress}%`}
            note={`${summary.remaining_lessons} lessons remaining`}
            color="orange"
          />
        </div>
      )}

      {selectedCourse ? (
        <div className="panel" style={{ padding: 24, marginTop: 22 }}>
          <button
            className="text-button"
            onClick={() => {
              setSelectedCourse(null);
              setSelectedLesson(null);
              setLessons([]);
              loadCourses();
            }}
            style={{ marginBottom: 18 }}
          >
            ← Back to all courses
          </button>

          <div className="panel-heading">
            <div>
              <h3>{selectedCourse.title}</h3>
              <p>{selectedCourse.category || "Learning Course"}</p>
            </div>
            <span style={{ color: "#a78bfa", fontWeight: 700 }}>
              {completedCount}/{lessons.length} completed
            </span>
          </div>

          <div className="progress-track" style={{ margin: "18px 0 25px" }}>
            <div
              className="progress-fill"
              style={{
                width: `${lessons.length
                  ? (completedCount / lessons.length) * 100
                  : 0}%`,
                background: "linear-gradient(90deg,#8b5cf6,#22d3ee)"
              }}
            />
          </div>

          {lessonLoading ? (
            <p style={{ color: "#a78bfa" }}>Loading lessons...</p>
          ) : (
            <div style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit,minmax(230px,1fr))",
              gap: 12
            }}>
              {lessons.map(lesson => (
                <button
                  key={lesson.lesson_id}
                  onClick={() => setSelectedLesson(lesson)}
                  style={{
                    textAlign: "left",
                    padding: 16,
                    borderRadius: 12,
                    border: selectedLesson?.lesson_id === lesson.lesson_id
                      ? "1px solid #a78bfa"
                      : "1px solid #303951",
                    background: "#0d1425",
                    color: "white",
                    cursor: "pointer"
                  }}
                >
                  <div style={{
                    display: "flex",
                    justifyContent: "space-between",
                    gap: 8
                  }}>
                    <span style={{ color: "#a78bfa", fontSize: 12 }}>
                      LESSON {lesson.lesson_number}
                    </span>
                    <span style={{
                      color: lesson.completed ? "#4ade80" : "#8995ad",
                      fontSize: 12
                    }}>
                      {lesson.completed ? "✓ Completed" : "Not started"}
                    </span>
                  </div>

                  <strong style={{
                    display: "block",
                    marginTop: 12,
                    lineHeight: 1.5
                  }}>
                    {lesson.title}
                  </strong>

                  <small style={{
                    display: "block",
                    marginTop: 10,
                    color: "#8995ad"
                  }}>
                    <Clock3 size={13} /> {lesson.duration_minutes} minutes
                  </small>
                </button>
              ))}
            </div>
          )}

          {selectedLesson && (
            <div style={{
              marginTop: 25,
              padding: 22,
              borderRadius: 14,
              background: "#111a2e",
              border: "1px solid #39445f"
            }}>
              <div className="eyebrow">
                <BookOpen size={15} /> LESSON {selectedLesson.lesson_number}
              </div>

              <h2 style={{ marginTop: 12 }}>
                {selectedLesson.title}
              </h2>

              <p style={{
                color: "#d5dbea",
                lineHeight: 1.9,
                whiteSpace: "pre-wrap"
              }}>
                {selectedLesson.content || "No lesson content available yet."}
              </p>

              <button
                className="primary-button"
                onClick={() => completeLesson(selectedLesson)}
                disabled={completing || selectedLesson.completed}
                style={{
                  marginTop: 15,
                  opacity: selectedLesson.completed ? 0.7 : 1
                }}
              >
                {completing
                  ? "Saving progress..."
                  : selectedLesson.completed
                    ? "✓ Lesson Completed"
                    : "Mark as Complete"}
              </button>
            </div>
          )}
        </div>
      ) : (
        <>
          <div className="panel" style={{ padding: 20, marginTop: 22 }}>
            <div style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 12,
              flexWrap: "wrap"
            }}>
              <div>
                <h3 style={{ margin: 0 }}>Your Courses</h3>
                <p style={{ color: "#aab3ca", marginBottom: 0 }}>
                  Choose a course to explore its lessons.
                </p>
              </div>

              <div className="search-box">
                <Search size={17} />
                <input
                  value={search}
                  onChange={e => setSearch(e.target.value)}
                  placeholder="Search courses..."
                />
              </div>
            </div>
          </div>

          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit,minmax(245px,1fr))",
            gap: 18,
            marginTop: 20
          }}>
            {filteredCourses.map((course, index) => {
              const total = course.total_lessons || 0;
              const completed = course.completed_lessons || 0;
              const progress = course.progress ??
                (total ? Math.round((completed / total) * 100) : 0);

              return (
                <div className="panel" key={course.id} style={{ padding: 20 }}>
                  <div style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center"
                  }}>
                    <div className={`course-icon ${
                      ["violet", "cyan", "pink", "purple"][index % 4]
                    }`}>
                      <BookOpen size={23} />
                    </div>

                    <span style={{
                      fontSize: 12,
                      color: "#a78bfa"
                    }}>
                      {progress}% complete
                    </span>
                  </div>

                  <h3 style={{ marginTop: 18 }}>{course.title}</h3>

                  <p style={{
                    color: "#aab3ca",
                    minHeight: 38,
                    fontSize: 13
                  }}>
                    {course.description || course.category || "Explore this learning path"}
                  </p>

                  <div className="progress-track">
                    <div
                      className="progress-fill"
                      style={{
                        width: `${progress}%`,
                        background: "linear-gradient(90deg,#8b5cf6,#22d3ee)"
                      }}
                    />
                  </div>

                  <div style={{
                    display: "flex",
                    justifyContent: "space-between",
                    marginTop: 12,
                    color: "#8995ad",
                    fontSize: 12
                  }}>
                    <span>{completed}/{total} lessons</span>
                    <span>{total - completed} remaining</span>
                  </div>

                  <button
                    className="primary-button full-button"
                    style={{ marginTop: 18 }}
                    onClick={() => openCourse(course)}
                  >
                    Open Course <ArrowUpRight size={16} />
                  </button>
                </div>
              );
            })}
          </div>

          {filteredCourses.length === 0 && (
            <div className="panel" style={{
              padding: 30,
              marginTop: 20,
              textAlign: "center",
              color: "#aab3ca"
            }}>
              No courses found.
            </div>
          )}
        </>
      )}
    </section>
  );
}

function AITutor() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const token = localStorage.getItem("edusaathi_token");

  // Load this student's previously saved AI Tutor conversations.
  useEffect(() => {
    async function loadTutorHistory() {
      try {
        const response = await fetch(`${API}/api/chat/my-history`, {
          headers: {
            Authorization: `Bearer ${token}`
          }
        });

        if (!response.ok) return;

        const data = await response.json();
        const savedMessages = (data.history || [])
          .filter(item => item.assistant_type === "AI Tutor")
          .reverse()
          .flatMap(item => [
            { role: "user", text: item.question },
            { role: "assistant", text: item.answer }
          ]);

        setMessages(savedMessages);
      } catch (error) {
        console.error("Could not load AI Tutor history:", error);
      }
    }

    if (token) loadTutorHistory();
  }, [token]);

  async function askQuestion(e) {
    e.preventDefault();

    if (!question.trim() || loading) return;

    const userQuestion = question.trim();

    setMessages(prev => [
      ...prev,
      { role: "user", text: userQuestion }
    ]);

    setQuestion("");
    setLoading(true);

    try {
      const response = await fetch(`${API}/api/tutor/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          question: userQuestion
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
      }

      // The backend /api/tutor/ask endpoint saves this conversation.
      setMessages(prev => [
        ...prev,
        { role: "assistant", text: data.answer }
      ]);

    } catch (error) {
      setMessages(prev => [
        ...prev,
        { role: "assistant", text: "Error: " + error.message }
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel" style={{ padding: 24, marginBottom: 25 }}>
      <div className="ai-panel-icon">
        <Bot size={30} />
      </div>

      <h2 style={{ marginTop: 15 }}>EduSaathi AI Tutor</h2>

      <p style={{ color: "#aab3ca" }}>
        Your personal study assistant. Conversations are saved automatically.
      </p>

      <div style={{
        minHeight: 300,
        maxHeight: 420,
        overflowY: "auto",
        marginTop: 25,
        padding: 15,
        borderRadius: 12,
        background: "#0d1425"
      }}>
        {messages.length === 0 && (
          <p style={{ color: "#aab3ca", textAlign: "center", padding: 50 }}>
            👋 Hello! Ask me anything about your studies.
          </p>
        )}

        {messages.map((message, index) => (
          <div
            key={index}
            style={{
              marginBottom: 15,
              padding: 14,
              borderRadius: 12,
              background: message.role === "user" ? "#35245e" : "#19243a",
              marginLeft: message.role === "user" ? 35 : 0,
              marginRight: message.role === "assistant" ? 35 : 0
            }}
          >
            <strong>
              {message.role === "user" ? "You" : "EduSaathi AI"}
            </strong>

            <p style={{ marginBottom: 0, whiteSpace: "pre-wrap" }}>
              {message.text}
            </p>
          </div>
        ))}

        {loading && (
          <p style={{ color: "#a78bfa" }}>AI Tutor is responding...</p>
        )}
      </div>

      <form onSubmit={askQuestion} style={{
        display: "flex",
        gap: 10,
        marginTop: 18
      }}>
        <input
          value={question}
          onChange={e => setQuestion(e.target.value)}
          placeholder="Ask your question here..."
          style={{
            flex: 1,
            minWidth: 0,
            padding: 14,
            borderRadius: 10,
            border: "1px solid #39445f",
            background: "#0d1425",
            color: "white"
          }}
        />

        <button
          type="submit"
          disabled={loading || !question.trim()}
          className="primary-button"
        >
          {loading ? "Sending..." : "Send"}
        </button>
      </form>
    </section>
  );
}

/* ADVANCED PDF ASSISTANT WITH LOCAL RAG AI */

function PDFAssistant() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [asking, setAsking] = useState(false);

  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const [question, setQuestion] = useState("");
  const [chatMessages, setChatMessages] = useState([]);

  async function uploadPDF(e) {
    e.preventDefault();

    if (!file) {
      setError("Please select a PDF file first.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setError("PDF size must be less than 10 MB.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);
    setChatMessages([]);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API}/api/pdf/upload`, {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "PDF upload failed.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  async function askPDFQuestion(e) {
    e.preventDefault();

    if (!result?.file_id) {
      setError("Please upload a PDF first.");
      return;
    }

    if (!question.trim() || asking) return;

    const userQuestion = question.trim();

    setChatMessages(prev => [
      ...prev,
      {
        role: "user",
        text: userQuestion
      }
    ]);

    setQuestion("");
    setAsking(true);
    setError("");

    try {
      const response = await fetch(`${API}/api/pdf/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          file_id: result.file_id,
          question: userQuestion
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not get PDF answer.");
      }

      setChatMessages(prev => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          sources: data.sources || [],
          model: data.model
        }
      ]);

      // Save the PDF question and answer to this student's permanent history.
      try {
        const historyResponse = await fetch(`${API}/api/chat/save`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${localStorage.getItem("edusaathi_token")}`
          },
          body: JSON.stringify({
            question: userQuestion,
            answer: data.answer,
            assistant_type: "PDF Assistant"
          })
        });

        if (!historyResponse.ok) {
          const historyError = await historyResponse.json();
          console.error("PDF history was not saved:", historyError);
        }
      } catch (historyError) {
        console.error("PDF history save error:", historyError);
      }

    } catch (err) {
      setChatMessages(prev => [
        ...prev,
        {
          role: "assistant",
          text: "Error: " + err.message,
          sources: []
        }
      ]);
    } finally {
      setAsking(false);
    }
  }

  return (
    <section className="panel" style={{
      padding: 25,
      marginBottom: 25
    }}>
      <div className="ai-panel-icon">
        <FileText size={30} />
      </div>

      <h2 style={{ marginTop: 18 }}>Smart PDF Assistant</h2>

      <p style={{ color: "#aab3ca" }}>
        Upload your study notes, books or documents and ask questions
        using your personal AI study assistant.
      </p>

      {/* PDF UPLOAD */}

      <form onSubmit={uploadPDF}>
        <div style={{
          marginTop: 25,
          padding: 35,
          border: "2px dashed #6250a5",
          borderRadius: 15,
          background: "#111a2e",
          textAlign: "center"
        }}>
          <FileText size={42} color="#a78bfa" />

          <h3>Upload your PDF</h3>

          <p style={{ color: "#aab3ca" }}>
            Select a PDF file (Maximum 10 MB)
          </p>

          <input
            type="file"
            accept=".pdf,application/pdf"
            onChange={(e) => {
              setFile(e.target.files[0] || null);
              setResult(null);
              setError("");
              setChatMessages([]);
            }}
            style={{
              display: "block",
              margin: "20px auto",
              maxWidth: "100%",
              color: "#fff"
            }}
          />

          {file && (
            <p style={{ color: "#a78bfa" }}>
              Selected: {file.name}
            </p>
          )}

          <button
            type="submit"
            className="primary-button"
            disabled={loading || !file}
          >
            {loading ? "Processing PDF..." : "Upload & Create AI Index"}
          </button>
        </div>
      </form>

      {error && (
        <p style={{
          color: "#fb7185",
          marginTop: 20
        }}>
          {error}
        </p>
      )}

      {/* PDF UPLOAD RESULT */}

      {result && (
        <div style={{
          marginTop: 25,
          padding: 20,
          background: "#0d1425",
          border: "1px solid #39445f",
          borderRadius: 12
        }}>
          <h3 style={{ color: "#4ade80" }}>
            ✓ PDF Processed Successfully!
          </h3>

          <p><strong>File:</strong> {result.filename}</p>

          <p><strong>Total Pages:</strong> {result.total_pages}</p>

          <p><strong>Total Chunks:</strong> {result.total_chunks}</p>

          <p>
            <strong>RAG Status:</strong>{" "}
            <span style={{ color: "#4ade80" }}>
              {result.rag_enabled ? "Enabled" : "Not available"}
            </span>
          </p>

          <p style={{ color: "#aab3ca", fontSize: 13 }}>
            Your document is ready. You can now ask questions from it.
          </p>

          <h3 style={{ marginTop: 25 }}>
            Extracted Text Preview
          </h3>

          <div style={{
            maxHeight: 250,
            overflowY: "auto",
            padding: 15,
            background: "#080e1c",
            borderRadius: 10,
            whiteSpace: "pre-wrap",
            overflowWrap: "anywhere",
            color: "#d5dbea",
            lineHeight: 1.7
          }}>
            {result.text}
          </div>
        </div>
      )}

      {/* PDF AI CHAT */}

      {result?.file_id && (
        <div style={{
          marginTop: 25,
          padding: 20,
          borderRadius: 14,
          border: "1px solid #39445f",
          background: "#0d1425"
        }}>
          <div style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            marginBottom: 20
          }}>
            <div className="ai-panel-icon">
              <Bot size={25} />
            </div>

            <div>
              <h3 style={{ margin: 0 }}>
                Chat with your PDF
              </h3>

              <p style={{
                color: "#aab3ca",
                fontSize: 13,
                margin: "5px 0 0"
              }}>
                Powered by EduSaathi Local RAG AI
              </p>
            </div>
          </div>

          {/* CHAT MESSAGES */}

          <div style={{
            minHeight: 220,
            maxHeight: 450,
            overflowY: "auto",
            padding: 15,
            background: "#080e1c",
            borderRadius: 12
          }}>
            {chatMessages.length === 0 && (
              <div style={{
                textAlign: "center",
                padding: 35,
                color: "#aab3ca"
              }}>
                <Sparkles size={30} color="#a78bfa" />

                <h3>Ask anything about your PDF</h3>

                <p>
                  Your AI assistant will find relevant information
                  and generate answers from your document.
                </p>
              </div>
            )}

            {chatMessages.map((message, index) => (
              <div
                key={index}
                style={{
                  marginBottom: 18,
                  padding: 15,
                  borderRadius: 12,
                  background:
                    message.role === "user"
                      ? "#35245e"
                      : "#19243a",
                  marginLeft:
                    message.role === "user" ? 30 : 0,
                  marginRight:
                    message.role === "assistant" ? 20 : 0
                }}
              >
                <strong style={{
                  color:
                    message.role === "user"
                      ? "#c4b5fd"
                      : "#a78bfa"
                }}>
                  {message.role === "user"
                    ? "You"
                    : "EduSaathi AI"}
                </strong>

                <p style={{
                  marginBottom: 0,
                  marginTop: 10,
                  whiteSpace: "pre-wrap",
                  lineHeight: 1.7,
                  overflowWrap: "anywhere"
                }}>
                  {message.text}
                </p>

                {message.sources?.length > 0 && (
                  <div style={{
                    marginTop: 15,
                    paddingTop: 12,
                    borderTop: "1px solid #39445f"
                  }}>
                    <strong style={{
                      fontSize: 12,
                      color: "#a78bfa"
                    }}>
                      <FileText size={14} /> PDF Sources
                    </strong>

                    <div style={{
                      display: "flex",
                      gap: 8,
                      flexWrap: "wrap",
                      marginTop: 10
                    }}>
                      {message.sources.map((source, sourceIndex) => (
                        <span
                          key={sourceIndex}
                          style={{
                            padding: "6px 10px",
                            borderRadius: 20,
                            background: "#30234f",
                            color: "#c4b5fd",
                            fontSize: 12
                          }}
                        >
                          Page {source.page}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {message.model && (
                  <p style={{
                    color: "#8995ad",
                    fontSize: 11,
                    marginTop: 12,
                    marginBottom: 0
                  }}>
                    Generated by {message.model}
                  </p>
                )}
              </div>
            ))}

            {asking && (
              <p style={{
                color: "#a78bfa",
                padding: 10
              }}>
                <Sparkles size={15} /> EduSaathi AI is thinking...
              </p>
            )}
          </div>

          {/* QUESTION INPUT */}

          <form
            onSubmit={askPDFQuestion}
            style={{
              display: "flex",
              gap: 10,
              marginTop: 18
            }}
          >
            <input
              value={question}
              onChange={e => setQuestion(e.target.value)}
              placeholder="Ask a question about your PDF..."
              disabled={asking}
              style={{
                flex: 1,
                minWidth: 0,
                padding: 14,
                borderRadius: 10,
                border: "1px solid #39445f",
                background: "#080e1c",
                color: "white"
              }}
            />

            <button
              type="submit"
              className="primary-button"
              disabled={asking || !question.trim()}
            >
              {asking ? "Thinking..." : "Ask AI"}
              {!asking && <ArrowUpRight size={16} />}
            </button>
          </form>

          <p style={{
            color: "#8995ad",
            fontSize: 12,
            marginTop: 12
          }}>
            <Zap size={13} /> Free local AI · Ollama · FAISS · Sentence Transformers
          </p>
        </div>
      )}
    </section>
  );
}

function ChatHistoryPage({ user }) {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const token = localStorage.getItem("edusaathi_token");
  const isAdmin = user?.role === "admin";

  async function loadHistory() {
    setLoading(true);
    setError("");

    try {
      const endpoint = isAdmin
        ? `${API}/api/chat/admin/all-history`
        : `${API}/api/chat/my-history`;

      const response = await fetch(endpoint, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not load chat history");
      }

      setHistory(data.history || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadHistory();
  }, []);

  async function deleteChat(chatId) {
    if (!window.confirm("Delete this conversation permanently?")) return;

    try {
      const response = await fetch(`${API}/api/chat/${chatId}`, {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${token}`
        }
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete this chat");
      }

      setHistory(prev => prev.filter(item => item.id !== chatId));
    } catch (err) {
      alert(err.message);
    }
  }

  async function clearMyHistory() {
    if (!window.confirm("Delete all of your conversations permanently?")) return;

    try {
      const response = await fetch(`${API}/api/chat/clear/my-history`, {
        method: "DELETE",
        headers: {
          Authorization: `Bearer ${token}`
        }
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not clear your history");
      }

      setHistory(prev => isAdmin
        ? prev.filter(item => item.user_id !== user.id)
        : []
      );
    } catch (err) {
      alert(err.message);
    }
  }

  return (
    <section className="panel" style={{
      padding: 25,
      marginBottom: 25
    }}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        flexWrap: "wrap",
        gap: 15
      }}>
        <div>
          <div className="ai-panel-icon">
            <History size={28} />
          </div>

          <h2 style={{ marginTop: 15 }}>
            {isAdmin ? "All Student Chat History" : "Your Chat History"}
          </h2>

          <p style={{ color: "#aab3ca" }}>
            {isAdmin
              ? "Review conversations saved by students."
              : "Your saved AI Tutor and PDF Assistant conversations."}
          </p>
        </div>

        <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
          <button
            onClick={loadHistory}
            disabled={loading}
            className="primary-button"
          >
            <RefreshCw size={15} /> Refresh
          </button>

          <button
            onClick={clearMyHistory}
            disabled={!history.length}
            style={{
              padding: "11px 15px",
              borderRadius: 9,
              border: "1px solid #7f1d1d",
              background: "#451a1a",
              color: "#fecaca",
              cursor: history.length ? "pointer" : "not-allowed",
              opacity: history.length ? 1 : 0.5
            }}
          >
            Clear {isAdmin ? "My" : "All"} History
          </button>
        </div>
      </div>

      <div style={{
        marginTop: 25,
        padding: 15,
        borderRadius: 10,
        background: "#111a2e",
        color: "#aab3ca"
      }}>
        Total conversations:{" "}
        <strong style={{ color: "white" }}>{history.length}</strong>
      </div>

      {loading && (
        <p style={{ color: "#a78bfa", marginTop: 25 }}>
          Loading conversations...
        </p>
      )}

      {error && (
        <p style={{ color: "#fb7185", marginTop: 20 }}>
          {error}
        </p>
      )}

      {!loading && !error && history.length === 0 && (
        <div style={{
          textAlign: "center",
          padding: 55,
          color: "#aab3ca"
        }}>
          <History size={42} color="#a78bfa" />
          <h3>No Chat History Yet</h3>
          <p>Your saved conversations will appear here.</p>
        </div>
      )}

      {!loading && history.map(item => (
        <div
          key={item.id}
          style={{
            marginTop: 18,
            padding: 20,
            borderRadius: 12,
            background: "#0d1425",
            border: "1px solid #303951"
          }}
        >
          <div style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            flexWrap: "wrap",
            gap: 10
          }}>
            <div>
              <strong style={{ color: "#a78bfa" }}>
                {item.assistant_type}
              </strong>

              {isAdmin && (
                <p style={{
                  color: "#aab3ca",
                  fontSize: 12,
                  margin: "6px 0 0"
                }}>
                  Student: {item.student_name} ({item.student_email})
                </p>
              )}
            </div>

            <button
              onClick={() => deleteChat(item.id)}
              title="Delete conversation"
              aria-label="Delete conversation"
              style={{
                background: "#451a1a",
                color: "#fca5a5",
                border: "none",
                borderRadius: 8,
                padding: 9,
                cursor: "pointer"
              }}
            >
              <Trash2 size={17} />
            </button>
          </div>

          <p style={{
            color: "#8995ad",
            fontSize: 12,
            marginTop: 10
          }}>
            {item.created_at
              ? new Date(item.created_at).toLocaleString()
              : "Saved conversation"}
          </p>

          <div style={{
            marginTop: 15,
            padding: 13,
            borderRadius: 9,
            background: "#35245e"
          }}>
            <strong>You asked:</strong>
            <p style={{
              whiteSpace: "pre-wrap",
              marginBottom: 0
            }}>
              {item.question}
            </p>
          </div>

          <div style={{
            marginTop: 12,
            padding: 13,
            borderRadius: 9,
            background: "#19243a"
          }}>
            <strong style={{ color: "#a78bfa" }}>
              EduSaathi AI:
            </strong>

            <p style={{
              whiteSpace: "pre-wrap",
              marginBottom: 0,
              lineHeight: 1.7
            }}>
              {item.answer}
            </p>
          </div>
        </div>
      ))}
    </section>
  );
}

function StatCard({ icon: Icon, title, value, note, color }) {
  return (
    <div className="stat-card">
      <div className={`stat-icon ${color}`}>
        <Icon size={21} />
      </div>

      <span>{title}</span>
      <h3>{value}</h3>
      <small>{note}</small>
    </div>
  );
}

function CourseCard({ title, category, progress, color, icon }) {
  return (
    <div className="course-item">
      <div className={`course-icon ${color}`}>{icon}</div>

      <div className="course-details">
        <small>{category}</small>
        <h4>{title}</h4>

        <div className="progress-track">
          <div
            className={`progress-fill ${color}-fill`}
            style={{ width: `${progress}%` }}
          />
        </div>
      </div>

      <strong className="course-percent">{progress}%</strong>

      <button className="course-play">
        <Play size={15} />
      </button>
    </div>
  );
}
export default App;

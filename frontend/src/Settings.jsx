
import { useEffect, useState } from "react";
import {
  Settings as SettingsIcon,
  User,
  Bell,
  Shield,
  Palette,
  Moon,
  Sun,
  LogOut,
  Save,
  RotateCcw,
  BookOpen,
  CheckCircle2
} from "lucide-react";

const DEFAULT_SETTINGS = {
  theme: "dark",
  emailNotifications: true,
  studyReminders: true,
  progressUpdates: true
};

export default function SettingsPage({ user, onLogout }) {
  const [settings, setSettings] = useState(() => {
    try {
      return {
        theme: localStorage.getItem("edusaathi_theme") || "dark",
        emailNotifications:
          localStorage.getItem("edusaathi_email_notifications") !== "false",
        studyReminders:
          localStorage.getItem("edusaathi_study_reminders") !== "false",
        progressUpdates:
          localStorage.getItem("edusaathi_progress_updates") !== "false"
      };
    } catch {
      return DEFAULT_SETTINGS;
    }
  });

  const [saved, setSaved] = useState(false);

  useEffect(() => {
    document.body.classList.toggle(
      "edusaathi-light",
      settings.theme === "light"
    );

    return () => {
      document.body.classList.remove("edusaathi-light");
    };
  }, [settings.theme]);

  function updateSetting(key, value) {
    setSettings((previous) => ({
      ...previous,
      [key]: value
    }));
    setSaved(false);
  }

  function saveSettings() {
    try {
      localStorage.setItem("edusaathi_theme", settings.theme);
      localStorage.setItem(
        "edusaathi_email_notifications",
        String(settings.emailNotifications)
      );
      localStorage.setItem(
        "edusaathi_study_reminders",
        String(settings.studyReminders)
      );
      localStorage.setItem(
        "edusaathi_progress_updates",
        String(settings.progressUpdates)
      );

      setSaved(true);
    } catch (error) {
      console.error("Settings could not be saved:", error);
      setSaved(false);
    }
  }

  function resetSettings() {
    setSettings(DEFAULT_SETTINGS);
    setSaved(false);
  }

  function Toggle({ label, description, checked, onChange }) {
    return (
      <div style={styles.toggleRow}>
        <div>
          <strong>{label}</strong>
          <p style={styles.description}>{description}</p>
        </div>

        <button
          type="button"
          role="switch"
          aria-checked={checked}
          onClick={() => onChange(!checked)}
          style={{
            ...styles.toggle,
            background: checked ? "#8b5cf6" : "#39445f"
          }}
        >
          <span
            style={{
              ...styles.toggleCircle,
              transform: checked
                ? "translateX(20px)"
                : "translateX(0)"
            }}
          />
        </button>
      </div>
    );
  }

  function Info({ label, value }) {
    return (
      <div style={styles.infoBox}>
        <small style={styles.muted}>{label}</small>
        <strong>{value ?? "Not available"}</strong>
      </div>
    );
  }

  return (
    <section style={styles.page}>
      {/* HEADER */}
      <div style={styles.heading}>
        <div>
          <div style={styles.eyebrow}>
            <SettingsIcon size={15} />
            PERSONAL PREFERENCES
          </div>

          <h1 style={styles.title}>Settings</h1>

          <p style={styles.description}>
            Customize your EduSaathi AI learning experience.
          </p>
        </div>

        <div style={styles.headingIcon}>
          <SettingsIcon size={30} />
        </div>
      </div>

      {/* PROFILE */}
      <div style={styles.card}>
        <div style={styles.sectionHeading}>
          <User color="#a78bfa" size={21} />

          <div>
            <h3 style={styles.cardTitle}>Profile Information</h3>
            <p style={styles.description}>
              Your registered account details.
            </p>
          </div>
        </div>

        <div style={styles.profile}>
          <div style={styles.avatar}>
            {user?.full_name?.charAt(0)?.toUpperCase() || "S"}
          </div>

          <div>
            <h3 style={styles.cardTitle}>
              {user?.full_name || "Student"}
            </h3>

            <p style={styles.description}>
              {user?.email || "No email available"}
            </p>

            <span style={styles.active}>
              <CheckCircle2 size={13} />
              Active Account
            </span>
          </div>
        </div>

        <div style={styles.infoGrid}>
          <Info label="Full Name" value={user?.full_name} />
          <Info label="Email Address" value={user?.email} />
          <Info label="Student ID" value={user?.id} />
          <Info label="Account Role" value={user?.role} />
        </div>
      </div>

      {/* APPEARANCE */}
      <div style={styles.card}>
        <div style={styles.sectionHeading}>
          <Palette color="#a78bfa" size={21} />

          <div>
            <h3 style={styles.cardTitle}>Appearance</h3>
            <p style={styles.description}>
              Choose your preferred interface theme.
            </p>
          </div>
        </div>

        <div style={styles.themeGrid}>
          <button
            type="button"
            onClick={() => updateSetting("theme", "dark")}
            style={{
              ...styles.themeOption,
              borderColor:
                settings.theme === "dark" ? "#a78bfa" : "#303951"
            }}
          >
            <Moon size={26} />
            <strong>Dark Mode</strong>
            <small>Comfortable dark interface</small>

            {settings.theme === "dark" && (
              <CheckCircle2 color="#a78bfa" />
            )}
          </button>

          <button
            type="button"
            onClick={() => updateSetting("theme", "light")}
            style={{
              ...styles.themeOption,
              borderColor:
                settings.theme === "light" ? "#a78bfa" : "#303951"
            }}
          >
            <Sun size={26} />
            <strong>Light Mode</strong>
            <small>Bright interface</small>

            {settings.theme === "light" && (
              <CheckCircle2 color="#a78bfa" />
            )}
          </button>
        </div>
      </div>

      {/* NOTIFICATIONS */}
      <div style={styles.card}>
        <div style={styles.sectionHeading}>
          <Bell color="#a78bfa" size={21} />

          <div>
            <h3 style={styles.cardTitle}>Notifications</h3>
            <p style={styles.description}>
              Manage your notification preferences.
            </p>
          </div>
        </div>

        <Toggle
          label="Email Notifications"
          description="Preference for receiving learning updates by email."
          checked={settings.emailNotifications}
          onChange={(value) =>
            updateSetting("emailNotifications", value)
          }
        />

        <Toggle
          label="Study Reminders"
          description="Preference for study session reminders."
          checked={settings.studyReminders}
          onChange={(value) =>
            updateSetting("studyReminders", value)
          }
        />

        <Toggle
          label="Progress Updates"
          description="Preference for learning and quiz progress updates."
          checked={settings.progressUpdates}
          onChange={(value) =>
            updateSetting("progressUpdates", value)
          }
        />
      </div>

      {/* PRIVACY */}
      <div style={styles.card}>
        <div style={styles.sectionHeading}>
          <Shield color="#a78bfa" size={21} />

          <div>
            <h3 style={styles.cardTitle}>Privacy & Security</h3>
            <p style={styles.description}>
              Information about your account security.
            </p>
          </div>
        </div>

        <div style={styles.securityRow}>
          <div>
            <strong>Authentication</strong>
            <p style={styles.description}>
              Your account uses token-based authentication.
            </p>
          </div>

          <CheckCircle2 color="#4ade80" size={21} />
        </div>

        <div style={styles.securityRow}>
          <div>
            <strong>Personal Chat History</strong>
            <p style={styles.description}>
              Manage your saved conversations from Chat History.
            </p>
          </div>

          <BookOpen color="#a78bfa" size={21} />
        </div>
      </div>

      {/* ACCOUNT */}
      <div style={styles.card}>
        <div style={styles.sectionHeading}>
          <LogOut color="#fb7185" size={21} />

          <div>
            <h3 style={styles.cardTitle}>Account Actions</h3>
            <p style={styles.description}>
              Manage your current session.
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onLogout}
          style={styles.logoutButton}
        >
          <LogOut size={17} />
          Logout from EduSaathi AI
        </button>
      </div>

      {/* ACTION BUTTONS */}
      <div style={styles.actions}>
        {saved && (
          <span style={styles.success}>
            <CheckCircle2 size={16} />
            Settings saved!
          </span>
        )}

        <button
          type="button"
          onClick={resetSettings}
          style={styles.resetButton}
        >
          <RotateCcw size={16} />
          Reset
        </button>

        <button
          type="button"
          onClick={saveSettings}
          style={styles.saveButton}
        >
          <Save size={17} />
          Save Settings
        </button>
      </div>
    </section>
  );
}

const styles = {
  page: {
    color: "#f1f5f9",
    paddingBottom: 30,
    width: "100%",
    boxSizing: "border-box"
  },

  heading: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 25,
    gap: 15
  },

  eyebrow: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    color: "#a78bfa",
    fontSize: 12,
    fontWeight: 700,
    letterSpacing: 1
  },

  title: {
    fontSize: 30,
    margin: "10px 0"
  },

  description: {
    color: "#aab3ca",
    fontSize: 13,
    lineHeight: 1.6,
    margin: "5px 0"
  },

  muted: {
    color: "#aab3ca"
  },

  headingIcon: {
    width: 60,
    height: 60,
    display: "grid",
    placeItems: "center",
    borderRadius: 16,
    background: "#30234f",
    color: "#c4b5fd",
    flexShrink: 0
  },

  card: {
    padding: 23,
    borderRadius: 16,
    background: "#111a2e",
    border: "1px solid #303951",
    marginBottom: 18,
    boxSizing: "border-box",
    width: "100%"
  },

  cardTitle: {
    margin: 0,
    fontSize: 17,
    color: "#f1f5f9"
  },

  sectionHeading: {
    display: "flex",
    alignItems: "center",
    gap: 12,
    marginBottom: 22
  },

  profile: {
    display: "flex",
    alignItems: "center",
    gap: 17,
    padding: 18,
    borderRadius: 12,
    background: "#0d1425",
    marginBottom: 18
  },

  avatar: {
    width: 55,
    height: 55,
    display: "grid",
    placeItems: "center",
    borderRadius: 16,
    background: "linear-gradient(135deg,#8b5cf6,#4f46e5)",
    fontSize: 25,
    fontWeight: 700,
    flexShrink: 0
  },

  active: {
    display: "inline-flex",
    alignItems: "center",
    gap: 5,
    color: "#4ade80",
    fontSize: 12,
    marginTop: 7
  },

  infoGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(190px,1fr))",
    gap: 12
  },

  infoBox: {
    padding: 15,
    borderRadius: 10,
    background: "#0d1425",
    display: "flex",
    flexDirection: "column",
    gap: 8,
    overflowWrap: "anywhere"
  },

  themeGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))",
    gap: 12
  },

  themeOption: {
    position: "relative",
    display: "flex",
    flexDirection: "column",
    alignItems: "flex-start",
    gap: 10,
    padding: 18,
    borderRadius: 12,
    border: "1px solid #303951",
    background: "#0d1425",
    color: "white",
    cursor: "pointer",
    textAlign: "left"
  },

  toggleRow: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 15,
    padding: "17px 0",
    borderBottom: "1px solid #303951"
  },

  toggle: {
    width: 46,
    height: 26,
    border: "none",
    borderRadius: 20,
    padding: 3,
    cursor: "pointer",
    flexShrink: 0
  },

  toggleCircle: {
    display: "block",
    width: 20,
    height: 20,
    borderRadius: "50%",
    background: "white",
    transition: "transform 0.2s"
  },

  securityRow: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 15,
    padding: "15px 0",
    borderBottom: "1px solid #303951"
  },

  logoutButton: {
    display: "flex",
    alignItems: "center",
    gap: 9,
    padding: "12px 17px",
    borderRadius: 9,
    border: "1px solid #7f1d1d",
    background: "#451a1a",
    color: "#fecaca",
    cursor: "pointer"
  },

  actions: {
    display: "flex",
    alignItems: "center",
    justifyContent: "flex-end",
    flexWrap: "wrap",
    gap: 12,
    padding: "10px 0"
  },

  success: {
    display: "flex",
    alignItems: "center",
    gap: 6,
    color: "#4ade80",
    marginRight: "auto"
  },

  resetButton: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    padding: "12px 17px",
    borderRadius: 9,
    border: "1px solid #39445f",
    background: "#19243a",
    color: "white",
    cursor: "pointer"
  },

  saveButton: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    padding: "12px 19px",
    borderRadius: 9,
    border: "none",
    background: "#7c3aed",
    color: "white",
    fontWeight: 700,
    cursor: "pointer"
  }
};

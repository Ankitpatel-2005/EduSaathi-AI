
import { useMemo, useState } from "react";
import {
  CircleHelp, Search, BookOpen, Bot, FileText,
  CalendarDays, BrainCircuit, MessageSquare,
  ChevronDown, ChevronUp, Send, Mail,
  GraduationCap, Sparkles, CheckCircle2,
  LifeBuoy, Lightbulb
} from "lucide-react";

const faqs = [
  {
    category: "Getting Started",
    question: "What is EduSaathi AI?",
    answer: "EduSaathi AI is an intelligent student learning platform. It provides AI tutoring, PDF question answering, personalized learning, quizzes, study planning and learning analytics."
  },
  {
    category: "Getting Started",
    question: "How do I use the dashboard?",
    answer: "After logging in, use the sidebar to access Overview, My Learning, AI Tutor, PDF Assistant, AI Quiz, Study Planner, Analytics and other modules."
  },
  {
    category: "AI Tutor",
    question: "How can I ask questions to AI Tutor?",
    answer: "Open AI Tutor from the sidebar, enter your academic question and click Send. Your conversations are saved in Chat History when the backend supports the save operation."
  },
  {
    category: "AI Tutor",
    question: "Can AI Tutor explain programming concepts?",
    answer: "Yes. You can ask about programming, mathematics, computer science, exam preparation, definitions, examples and many other academic topics."
  },
  {
    category: "PDF Assistant",
    question: "How do I ask questions from a PDF?",
    answer: "Open PDF Assistant, select a PDF file, upload it and wait for processing. Once the document is indexed, enter your question in the PDF chat section."
  },
  {
    category: "PDF Assistant",
    question: "What is the PDF upload size limit?",
    answer: "The current frontend allows PDF files up to 10 MB. The backend may also enforce its own upload limits."
  },
  {
    category: "Learning",
    question: "How can I complete a lesson?",
    answer: "Open My Learning, select a course, choose a lesson, read its content and click Mark as Complete. Your progress is updated through the learning API."
  },
  {
    category: "Learning",
    question: "How does the Study Planner work?",
    answer: "Open Study Planner to add study tasks, select subjects, set due dates and estimate study duration. Your planner data is managed by the connected planner feature."
  },
  {
    category: "Learning",
    question: "How can I test my knowledge?",
    answer: "Open AI Quiz, choose the available quiz options and attempt questions. Your quiz results can contribute to your learning progress and analytics."
  },
  {
    category: "Account & Privacy",
    question: "Where can I see my previous conversations?",
    answer: "Open Chat History from the sidebar. You can review saved conversations and delete individual conversations or clear your history."
  },
  {
    category: "Account & Privacy",
    question: "How do I change my settings?",
    answer: "Open Settings to view your account details, select a theme preference and manage notification preferences. Remember to click Save Settings."
  },
  {
    category: "Account & Privacy",
    question: "How do I log out?",
    answer: "Open Settings or use the logout icon beside your profile in the sidebar."
  }
];

const categories = [
  "All Topics",
  "Getting Started",
  "AI Tutor",
  "PDF Assistant",
  "Learning",
  "Account & Privacy"
];

const guides = [
  {
    title: "Getting Started",
    description: "Learn how to navigate your student dashboard.",
    icon: GraduationCap,
    category: "Getting Started"
  },
  {
    title: "AI Tutor Guide",
    description: "Get better answers from your personal AI tutor.",
    icon: Bot,
    category: "AI Tutor"
  },
  {
    title: "PDF Assistant Guide",
    description: "Upload notes and ask questions from documents.",
    icon: FileText,
    category: "PDF Assistant"
  },
  {
    title: "Learning & Planning",
    description: "Manage courses, lessons and study schedules.",
    icon: CalendarDays,
    category: "Learning"
  }
];

export default function HelpCenter() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All Topics");
  const [expanded, setExpanded] = useState(null);
  const [subject, setSubject] = useState("General Support");
  const [message, setMessage] = useState("");
  const [feedback, setFeedback] = useState("");
  const [submitted, setSubmitted] = useState(false);

  const filteredFaqs = useMemo(() => {
    return faqs.filter(item => {
      const matchesCategory =
        category === "All Topics" || item.category === category;

      const matchesSearch =
        `${item.question} ${item.answer} ${item.category}`
          .toLowerCase()
          .includes(search.toLowerCase());

      return matchesCategory && matchesSearch;
    });
  }, [search, category]);

  function openCategory(value) {
    setCategory(value);
    setExpanded(null);
    document.getElementById("help-faqs")?.scrollIntoView({
      behavior: "smooth",
      block: "start"
    });
  }

  function submitFeedback(e) {
    e.preventDefault();

    if (!message.trim()) return;

    const request = {
      id: Date.now(),
      subject,
      message: message.trim(),
      feedback,
      created_at: new Date().toISOString()
    };

    try {
      const existing = JSON.parse(
        localStorage.getItem("edusaathi_support_requests") || "[]"
      );

      localStorage.setItem(
        "edusaathi_support_requests",
        JSON.stringify([request, ...existing])
      );

      setSubmitted(true);
      setMessage("");
      setFeedback("");
    } catch {
      alert("Could not save your request in this browser.");
    }
  }

  return (
    <section style={styles.page}>
      {/* HERO */}
      <div style={styles.hero}>
        <div style={styles.heroIcon}>
          <LifeBuoy size={34} />
        </div>

        <div style={styles.eyebrow}>
          <Sparkles size={14} /> EDU SAATHI SUPPORT
        </div>

        <h1>How can we help you?</h1>

        <p>
          Find answers, explore learning guides and get help
          using your EduSaathi AI platform.
        </p>

        <div style={styles.search}>
          <Search size={20} color="#a78bfa" />
          <input
            value={search}
            onChange={e => {
              setSearch(e.target.value);
              setExpanded(null);
            }}
            placeholder="Search your question..."
            style={styles.searchInput}
          />
        </div>
      </div>

      {/* QUICK GUIDES */}
      <div style={styles.section}>
        <div style={styles.sectionTitle}>
          <div>
            <h2>Explore Help Topics</h2>
            <p>Quick guides for your learning journey.</p>
          </div>
          <Lightbulb color="#a78bfa" size={23} />
        </div>

        <div style={styles.guideGrid}>
          {guides.map(guide => {
            const Icon = guide.icon;

            return (
              <button
                key={guide.title}
                style={styles.guideCard}
                onClick={() => openCategory(guide.category)}
              >
                <div style={styles.guideIcon}>
                  <Icon size={24} />
                </div>
                <strong>{guide.title}</strong>
                <p>{guide.description}</p>
                <span style={styles.guideLink}>
                  Explore guide →
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* FAQ */}
      <div id="help-faqs" style={styles.section}>
        <div style={styles.sectionTitle}>
          <div>
            <h2>Frequently Asked Questions</h2>
            <p>Find answers to common questions.</p>
          </div>
          <CircleHelp color="#a78bfa" size={24} />
        </div>

        <div style={styles.categories}>
          {categories.map(item => (
            <button
              key={item}
              onClick={() => {
                setCategory(item);
                setExpanded(null);
              }}
              style={{
                ...styles.categoryButton,
                background: category === item ? "#6d3bd1" : "#19243a",
                borderColor: category === item ? "#a78bfa" : "#303951"
              }}
            >
              {item}
            </button>
          ))}
        </div>

        <div style={styles.faqContainer}>
          {filteredFaqs.length === 0 && (
            <div style={styles.empty}>
              <Search size={30} />
              <h3>No matching questions</h3>
              <p>Try another search term or topic.</p>
            </div>
          )}

          {filteredFaqs.map((item, index) => {
            const isOpen = expanded === index;

            return (
              <div key={item.question} style={styles.faqItem}>
                <button
                  onClick={() => setExpanded(isOpen ? null : index)}
                  style={styles.faqQuestion}
                >
                  <span>{item.question}</span>
                  {isOpen
                    ? <ChevronUp size={19} />
                    : <ChevronDown size={19} />
                  }
                </button>

                {isOpen && (
                  <div style={styles.faqAnswer}>
                    {item.answer}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        <p style={styles.resultCount}>
          Showing {filteredFaqs.length} helpful answers
        </p>
      </div>

      {/* MODULE SHORTCUTS */}
      <div style={styles.section}>
        <div style={styles.sectionTitle}>
          <div>
            <h2>Platform Modules</h2>
            <p>Explore the main tools available in EduSaathi AI.</p>
          </div>
          <BookOpen color="#a78bfa" size={23} />
        </div>

        <div style={styles.moduleGrid}>
          <Module
            icon={Bot}
            title="AI Tutor"
            description="Ask questions and understand difficult topics."
          />
          <Module
            icon={FileText}
            title="PDF Assistant"
            description="Learn directly from your uploaded documents."
          />
          <Module
            icon={BrainCircuit}
            title="AI Quiz"
            description="Practice questions and test your knowledge."
          />
          <Module
            icon={CalendarDays}
            title="Study Planner"
            description="Organize your daily study activities."
          />
        </div>
      </div>

      {/* CONTACT / FEEDBACK */}
      <div style={styles.supportCard}>
        <div style={styles.sectionTitle}>
          <div>
            <h2>Still need help?</h2>
            <p>
              Describe your issue or share feedback with the project team.
            </p>
          </div>
          <MessageSquare color="#a78bfa" size={25} />
        </div>

        {submitted ? (
          <div style={styles.success}>
            <CheckCircle2 size={32} color="#4ade80" />
            <h3>Request saved successfully!</h3>
            <p>
              Your feedback has been saved in this browser.
              It has not been sent to a support server.
            </p>
            <button
              style={styles.submitButton}
              onClick={() => setSubmitted(false)}
            >
              Submit another request
            </button>
          </div>
        ) : (
          <form onSubmit={submitFeedback}>
            <label style={styles.label}>What do you need help with?</label>

            <select
              value={subject}
              onChange={e => setSubject(e.target.value)}
              style={styles.select}
            >
              <option>General Support</option>
              <option>Login & Account</option>
              <option>AI Tutor Problem</option>
              <option>PDF Assistant Problem</option>
              <option>Study Planner Problem</option>
              <option>AI Quiz Problem</option>
              <option>Bug Report</option>
              <option>Feature Suggestion</option>
            </select>

            <label style={styles.label}>Describe your issue</label>

            <textarea
              value={message}
              onChange={e => setMessage(e.target.value)}
              placeholder="Tell us what happened or what feature you need..."
              rows={5}
              required
              style={styles.textarea}
            />

            <label style={styles.label}>Your feedback (optional)</label>

            <select
              value={feedback}
              onChange={e => setFeedback(e.target.value)}
              style={styles.select}
            >
              <option value="">Choose feedback</option>
              <option value="Very helpful">Very helpful</option>
              <option value="Needs improvement">Needs improvement</option>
              <option value="Found a bug">Found a bug</option>
              <option value="Feature request">Feature request</option>
            </select>

            <button
              type="submit"
              disabled={!message.trim()}
              style={{
                ...styles.submitButton,
                opacity: message.trim() ? 1 : 0.5
              }}
            >
              <Send size={16} /> Save Support Request
            </button>
          </form>
        )}
      </div>

      <div style={styles.footer}>
        <Mail size={17} color="#a78bfa" />
        <span>
          EduSaathi AI Help Center · Student Support & Learning Resources
        </span>
      </div>
    </section>
  );
}

function Module({ icon: Icon, title, description }) {
  return (
    <div style={styles.moduleCard}>
      <Icon size={23} color="#a78bfa" />
      <strong>{title}</strong>
      <p>{description}</p>
    </div>
  );
}

const styles = {
  page: {
    color: "#f1f5f9",
    paddingBottom: 35
  },
  hero: {
    padding: "38px 25px",
    borderRadius: 18,
    textAlign: "center",
    background: "linear-gradient(135deg,#211943,#172747,#111a2e)",
    border: "1px solid #39445f",
    marginBottom: 28
  },
  heroIcon: {
    width: 65,
    height: 65,
    margin: "0 auto 17px",
    display: "grid",
    placeItems: "center",
    borderRadius: 18,
    background: "#493078",
    color: "#ddd6fe"
  },
  eyebrow: {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    gap: 7,
    color: "#c4b5fd",
    fontSize: 12,
    fontWeight: 700,
    letterSpacing: 1
  },
  search: {
    maxWidth: 550,
    margin: "25px auto 0",
    display: "flex",
    alignItems: "center",
    gap: 12,
    padding: "0 17px",
    borderRadius: 11,
    background: "#0d1425",
    border: "1px solid #514477"
  },
  searchInput: {
    width: "100%",
    padding: 15,
    border: "none",
    outline: "none",
    background: "transparent",
    color: "white",
    fontSize: 14
  },
  section: {
    marginBottom: 30
  },
  sectionTitle: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 12,
    marginBottom: 18
  },
  "sectionTitle h2": {
    margin: 0,
    fontSize: 21
  },
  "sectionTitle p": {
    color: "#aab3ca",
    fontSize: 13,
    margin: "6px 0 0"
  },
  guideGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(210px,1fr))",
    gap: 14
  },
  guideCard: {
    textAlign: "left",
    padding: 19,
    borderRadius: 13,
    border: "1px solid #303951",
    background: "#111a2e",
    color: "white",
    cursor: "pointer"
  },
  guideIcon: {
    width: 43,
    height: 43,
    display: "grid",
    placeItems: "center",
    borderRadius: 12,
    background: "#30234f",
    color: "#c4b5fd",
    marginBottom: 14
  },
  guideLink: {
    display: "block",
    marginTop: 14,
    color: "#c4b5fd",
    fontSize: 13
  },
  categories: {
    display: "flex",
    gap: 9,
    flexWrap: "wrap",
    marginBottom: 17
  },
  categoryButton: {
    padding: "9px 13px",
    borderRadius: 22,
    border: "1px solid #303951",
    color: "white",
    cursor: "pointer",
    fontSize: 12
  },
  faqContainer: {
    borderRadius: 14,
    border: "1px solid #303951",
    background: "#111a2e",
    overflow: "hidden"
  },
  faqItem: {
    borderBottom: "1px solid #303951"
  },
  faqQuestion: {
    width: "100%",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    gap: 15,
    padding: 18,
    background: "transparent",
    border: "none",
    color: "white",
    textAlign: "left",
    cursor: "pointer",
    fontSize: 14,
    fontWeight: 600
  },
  faqAnswer: {
    padding: "0 18px 18px",
    color: "#b9c3d8",
    fontSize: 13,
    lineHeight: 1.8
  },
  resultCount: {
    color: "#8995ad",
    fontSize: 12,
    marginTop: 12
  },
  empty: {
    padding: 35,
    textAlign: "center",
    color: "#aab3ca"
  },
  moduleGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit,minmax(190px,1fr))",
    gap: 13
  },
  moduleCard: {
    padding: 18,
    display: "flex",
    flexDirection: "column",
    gap: 10,
    borderRadius: 13,
    background: "#111a2e",
    border: "1px solid #303951"
  },
  supportCard: {
    padding: 23,
    borderRadius: 16,
    background: "#111a2e",
    border: "1px solid #39445f"
  },
  label: {
    display: "block",
    color: "#d5dbea",
    fontSize: 13,
    margin: "18px 0 8px"
  },
  select: {
    width: "100%",
    padding: 13,
    borderRadius: 9,
    background: "#0d1425",
    color: "white",
    border: "1px solid #39445f"
  },
  textarea: {
    width: "100%",
    boxSizing: "border-box",
    padding: 14,
    borderRadius: 9,
    background: "#0d1425",
    color: "white",
    border: "1px solid #39445f",
    resize: "vertical",
    fontFamily: "inherit",
    lineHeight: 1.6
  },
  submitButton: {
    display: "inline-flex",
    alignItems: "center",
    gap: 9,
    marginTop: 18,
    padding: "12px 18px",
    borderRadius: 9,
    border: "none",
    background: "#7c3aed",
    color: "white",
    fontWeight: 700,
    cursor: "pointer"
  },
  success: {
    padding: 25,
    textAlign: "center",
    borderRadius: 12,
    background: "#0d1425",
    color: "#d5dbea"
  },
  footer: {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    flexWrap: "wrap",
    gap: 9,
    color: "#8995ad",
    fontSize: 12,
    padding: 20
  }
};

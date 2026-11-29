
import { useEffect, useState } from "react";
import {
  BrainCircuit, Clock3, Trophy, CheckCircle2,
  XCircle, ArrowRight, RotateCcw, Sparkles,
  Target, History, ChevronRight
} from "lucide-react";

const API = "http://127.0.0.1:8000";

export default function Quiz() {
  const [topics, setTopics] = useState([]);
  const [difficulty, setDifficulty] = useState("Easy");
  const [topic, setTopic] = useState("");
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [started, setStarted] = useState(false);
  const [seconds, setSeconds] = useState(0);

  const token = localStorage.getItem("edusaathi_token");

  async function apiRequest(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        ...options.headers
      }
    });

    const data = await response.json();

  if (!response.ok) {
  const detail = data.detail;

  let message = "Something went wrong";

  if (typeof detail === "string") {
    message = detail;
  } else if (Array.isArray(detail)) {
    message = detail
      .map(item => item.msg || JSON.stringify(item))
      .join(", ");
  } else if (detail && typeof detail === "object") {
    message = detail.msg || detail.message || JSON.stringify(detail);
  }

  throw new Error(message);
}

    return data;
  }

  async function loadData() {
    try {
      const [topicData, historyData] = await Promise.all([
        apiRequest("/api/quiz/topics"),
        apiRequest("/api/quiz/history")
      ]);

      setTopics(topicData.topics || []);
      setTopic(topicData.topics?.[0] || "");
      setHistory(historyData.history || []);
    } catch (err) {
      setError(err.message);
    }
  }

  useEffect(() => {
    loadData();
  }, []);

  useEffect(() => {
    if (!started || result) return;

    const timer = setInterval(() => {
      setSeconds(prev => prev + 1);
    }, 1000);

    return () => clearInterval(timer);
  }, [started, result]);

  const formatTime = (time) => {
    const minutes = Math.floor(time / 60);
    const secs = time % 60;
    return `${String(minutes).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  };

  async function startQuiz() {
    if (!topic) return;

    setLoading(true);
    setError("");
    setResult(null);
    setAnswers({});
    setSeconds(0);

    try {
      const data = await apiRequest("/api/quiz/generate", {
        method: "POST",
        body: JSON.stringify({
          topic,
          difficulty,
          num_questions: 30
        })
      });

      setQuestions(data.questions);
      setStarted(true);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function selectAnswer(questionId, answer) {
    setAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  }

  async function submitQuiz() {
    if (Object.keys(answers).length !== questions.length) {
      setError("Please answer all questions before submitting.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const data = await apiRequest("/api/quiz/submit", {
        method: "POST",
        body: JSON.stringify({
          topic,
          difficulty,
          answers
        })
      });

      setResult(data);
      setStarted(false);

      const historyData = await apiRequest("/api/quiz/history");
      setHistory(historyData.history || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function resetQuiz() {
    setStarted(false);
    setQuestions([]);
    setAnswers({});
    setResult(null);
    setSeconds(0);
    setError("");
  }

  const card = {
    background: "#151d31",
    border: "1px solid #283550",
    borderRadius: 16,
    padding: 22
  };

  const button = {
    border: 0,
    borderRadius: 10,
    padding: "13px 20px",
    color: "white",
    fontWeight: 700,
    cursor: "pointer",
    background: "linear-gradient(90deg,#7656ed,#a855f7)"
  };

  const muted = { color: "#9ca9c3" };

  return (
    <div style={{
      color: "#edf1ff",
      fontFamily: "DM Sans, sans-serif",
      padding: "8px 4px 30px"
    }}>
      <div style={{
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        gap: 15,
        flexWrap: "wrap",
        marginBottom: 25
      }}>
        <div>
          <div style={{
            color: "#b69aff",
            fontSize: 12,
            fontWeight: 800,
            letterSpacing: 2
          }}>
            KNOWLEDGE ARENA
          </div>
          <h1 style={{ fontSize: 28, margin: "8px 0" }}>
            AI Quiz <span style={{ color: "#a78bfa" }}>Challenge</span>
          </h1>
          <p style={muted}>
            Test your knowledge and track your learning progress.
          </p>
        </div>

        <div style={{
          ...card,
          display: "flex",
          alignItems: "center",
          gap: 12
        }}>
          <Trophy color="#fbbf24" size={25} />
          <div>
            <div style={muted}>Your Attempts</div>
            <strong style={{ fontSize: 22 }}>{history.length}</strong>
          </div>
        </div>
      </div>

      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fit,minmax(180px,1fr))",
        gap: 14,
        marginBottom: 22
      }}>
        {[
          { label: "Total Attempts", value: history.length, icon: Target },
          {
            label: "Best Score",
            value: history.length
              ? `${Math.max(...history.map(h => h.score))}%`
              : "0%",
            icon: Trophy
          },
          {
            label: "Average Score",
            value: history.length
              ? `${Math.round(history.reduce((sum, h) => sum + h.score, 0) / history.length)}%`
              : "0%",
            icon: BrainCircuit
          }
        ].map((item, index) => {
          const Icon = item.icon;
          return (
            <div key={index} style={card}>
              <Icon color="#a78bfa" size={23} />
              <p style={muted}>{item.label}</p>
              <strong style={{ fontSize: 25 }}>{item.value}</strong>
            </div>
          );
        })}
      </div>

      {error && (
        <div style={{
          background: "#3a1d2c",
          border: "1px solid #9f4262",
          color: "#ffb4c5",
          padding: 13,
          borderRadius: 10,
          marginBottom: 18
        }}>
          {error}
        </div>
      )}

      {!started && !result && (
        <div style={{
          ...card,
          maxWidth: 720,
          margin: "0 auto 24px"
        }}>
          <div style={{
            display: "flex",
            gap: 12,
            alignItems: "center",
            marginBottom: 20
          }}>
            <div style={{
              background: "#34275d",
              padding: 12,
              borderRadius: 12
            }}>
              <Sparkles color="#c4b5fd" size={26} />
            </div>
            <div>
              <h2 style={{ margin: 0 }}>Create Your Quiz</h2>
              <p style={{ ...muted, margin: "5px 0" }}>
                Choose your subject and challenge level.
              </p>
            </div>
          </div>

          <label style={{ display: "block", marginBottom: 9 }}>
            Select Topic
          </label>
          <select
            value={topic}
            onChange={e => setTopic(e.target.value)}
            style={selectStyle}
          >
            {topics.map(item => (
              <option key={item} value={item}>{item}</option>
            ))}
          </select>

          <label style={{ display: "block", margin: "20px 0 10px" }}>
            Difficulty Level
          </label>

          <div style={{
            display: "grid",
            gridTemplateColumns: "repeat(3,1fr)",
            gap: 10
          }}>
            {["Easy", "Medium", "Hard"].map(level => (
              <button
                key={level}
                onClick={() => setDifficulty(level)}
                style={{
                  padding: 13,
                  borderRadius: 10,
                  cursor: "pointer",
                  color: difficulty === level ? "white" : "#aab4cb",
                  border: difficulty === level
                    ? "1px solid #a78bfa"
                    : "1px solid #39445f",
                  background: difficulty === level
                    ? "#453477"
                    : "#10182a"
                }}
              >
                {level}
              </button>
            ))}
          </div>

          <div style={{
            ...muted,
            display: "flex",
            gap: 20,
            flexWrap: "wrap",
            margin: "20px 0"
          }}>
            <span><BrainCircuit size={15} /> 30 Questions</span>
            <span><Clock3 size={15} /> Timed Quiz</span>
            <span><Target size={15} /> Instant Results</span>
          </div>

          <button
            onClick={startQuiz}
            disabled={loading || !topics.length}
            style={{ ...button, width: "100%", opacity: loading ? 0.6 : 1 }}
          >
            {loading ? "Generating Quiz..." : "Start Quiz →"}
          </button>
        </div>
      )}

      {started && (
        <div style={{ maxWidth: 800, margin: "0 auto" }}>
          <div style={{
            ...card,
            display: "flex",
            justifyContent: "space-between",
            flexWrap: "wrap",
            gap: 10,
            marginBottom: 16
          }}>
            <strong>{topic}</strong>
            <span style={muted}>
              <Clock3 size={16} /> {formatTime(seconds)}
            </span>
            <strong>{Object.keys(answers).length}/{questions.length} Answered</strong>
          </div>

          <div style={{
            height: 7,
            background: "#283550",
            borderRadius: 10,
            overflow: "hidden",
            marginBottom: 20
          }}>
            <div style={{
              height: "100%",
              width: `${Object.keys(answers).length / questions.length * 100}%`,
              background: "linear-gradient(90deg,#7656ed,#c084fc)",
              transition: "width .3s"
            }} />
          </div>

          {questions.map((q, index) => (
            <div key={q.id} style={{ ...card, marginBottom: 16 }}>
              <div style={{
                color: "#b69aff",
                fontWeight: 700,
                marginBottom: 12
              }}>
                QUESTION {index + 1} OF {questions.length}
              </div>

              <h3 style={{ lineHeight: 1.5 }}>{q.question}</h3>

              <div style={{
                display: "grid",
                gap: 10,
                marginTop: 18
              }}>
                {q.options.map((option, i) => (
                  <button
                    key={i}
                    onClick={() => selectAnswer(q.id, option)}
                    style={{
                      padding: 14,
                      borderRadius: 10,
                      textAlign: "left",
                      cursor: "pointer",
                      color: "white",
                      border: answers[q.id] === option
                        ? "1px solid #a78bfa"
                        : "1px solid #39445f",
                      background: answers[q.id] === option
                        ? "#453477"
                        : "#10182a"
                    }}
                  >
                    <span style={{ color: "#a78bfa", marginRight: 12 }}>
                      {String.fromCharCode(65 + i)}.
                    </span>
                    {option}
                  </button>
                ))}
              </div>
            </div>
          ))}

          <button
            onClick={submitQuiz}
            disabled={loading}
            style={{ ...button, width: "100%" }}
          >
            {loading ? "Submitting..." : "Submit Quiz →"}
          </button>
        </div>
      )}

      {result && (
        <div style={{ ...card, maxWidth: 800, margin: "0 auto" }}>
          <div style={{ textAlign: "center", padding: 20 }}>
            <Trophy color="#fbbf24" size={55} />
            <h1 style={{ fontSize: 34 }}>Quiz Completed!</h1>
            <div style={{
              fontSize: 54,
              fontWeight: 800,
              color: "#c4b5fd"
            }}>
              {result.score}%
            </div>
            <p style={muted}>Your final score</p>

            <div style={{
              display: "flex",
              justifyContent: "center",
              gap: 35,
              flexWrap: "wrap",
              margin: "25px 0"
            }}>
              <div>
                <CheckCircle2 color="#4ade80" />
                <h2>{result.correct_answers}</h2>
                <span style={muted}>Correct</span>
              </div>
              <div>
                <XCircle color="#fb7185" />
                <h2>{result.wrong_answers}</h2>
                <span style={muted}>Wrong</span>
              </div>
              <div>
                <Target color="#a78bfa" />
                <h2>{result.total_questions}</h2>
                <span style={muted}>Total</span>
              </div>
            </div>
          </div>

          <h2>Answer Review</h2>
          {result.review.map((item, index) => (
            <div key={index} style={{
              background: "#10182a",
              padding: 16,
              borderRadius: 12,
              marginBottom: 12
            }}>
              <strong>{index + 1}. {item.question}</strong>
              <p style={{
                color: item.is_correct ? "#4ade80" : "#fb7185"
              }}>
                Your answer: {item.your_answer}
              </p>
              <p style={{ color: "#4ade80" }}>
                Correct answer: {item.correct_answer}
              </p>
              <p style={muted}>{item.explanation}</p>
            </div>
          ))}

          <button onClick={resetQuiz} style={{ ...button, width: "100%", marginTop: 15 }}>
            <RotateCcw size={16} /> Take Another Quiz
          </button>
        </div>
      )}

      {!started && !result && (
        <div style={{ ...card, marginTop: 24 }}>
          <h2><History size={20} /> Recent Quiz History</h2>

          {history.length === 0 ? (
            <p style={muted}>No quiz attempts yet. Start your first quiz!</p>
          ) : history.slice(0, 5).map(item => (
            <div key={item.id} style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 12,
              padding: "14px 0",
              borderBottom: "1px solid #283550"
            }}>
              <div>
                <strong>{item.topic}</strong>
                <p style={muted}>
                  {item.difficulty} · {item.correct_answers}/{item.total_questions} correct
                </p>
              </div>
              <strong style={{ color: "#c4b5fd" }}>{item.score}%</strong>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

const selectStyle = {
  width: "100%",
  padding: 14,
  borderRadius: 10,
  color: "white",
  background: "#10182a",
  border: "1px solid #39445f",
  outline: "none"
};


import { useState } from "react";
import {
  Code2,
  GitBranch,
  FolderGit2,
  Files,
  Layers,
  MessageCircle,
  ArrowUp,
  ArrowRight,
  Sparkles,
  Loader2,
} from "lucide-react";
import "./App.css";

const API_URL = "http://127.0.0.1:8000";

interface Source {
  file_path: string;
  start_line: number;
  end_line: number;
  symbol_name?: string;
}

function App() {
  const [repoUrl, setRepoUrl] = useState("");
  const [repository, setRepository] = useState("");
  const [indexed, setIndexed] = useState(false);
  const [loading, setLoading] = useState(false);
  const [files, setFiles] = useState(0);
  const [chunks, setChunks] = useState(0);

  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [sources, setSources] = useState<Source[]>([]);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState("");

  async function analyzeRepository() {
    if (!repoUrl.trim()) return;

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/repository/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ github_url: repoUrl.trim() }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Repository indexing failed.");
      }

      setRepository(data.repository);
      setFiles(data.total_files);
      setChunks(data.total_chunks);
      setIndexed(true);
      setAnswer("");
      setSources([]);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  async function askQuestion() {
    if (!question.trim() || !repository || asking) return;

    setAsking(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/repository/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          github_url: repository,
          query: question.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Failed to process your question.");
      }

      setAnswer(data.answer);
      setSources(data.sources || []);
      setQuestion("");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setAsking(false);
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">
            <Code2 size={21} />
          </div>
          <span>CodeLens</span>
          <span className="brand-tag">AI</span>
        </div>

        <div className="topbar-note">
          <span className="status-dot" />
          Codebase intelligence
        </div>
      </header>

      <main>
        {!indexed ? (
          <section className="welcome">
            <div className="eyebrow">
              <Sparkles size={14} />
              CODEBASE INTELLIGENCE
            </div>

            <h1>
              Understand your code,
              <span> one question at a time.</span>
            </h1>

            <p className="welcome-description">
              Explore, understand and debug your GitHub repositories
              with AI-powered code intelligence.
            </p>

            <div className="connect-box">
              <div className="input-wrapper">
                <GitBranch size={19} />

                <input
                  value={repoUrl}
                  onChange={(e) => setRepoUrl(e.target.value)}
                  onKeyDown={(e) =>
                    e.key === "Enter" && analyzeRepository()
                  }
                  placeholder="Paste a GitHub repository URL..."
                />

                <button
                  className="primary-button"
                  onClick={analyzeRepository}
                  disabled={loading || !repoUrl.trim()}
                >
                  {loading ? (
                    <Loader2 className="spin" size={16} />
                  ) : (
                    <>
                      Analyze
                      <ArrowRight size={16} />
                    </>
                  )}
                </button>
              </div>

              <div className="connect-note">
                Public repositories · Source-grounded answers
              </div>
            </div>

            {loading && (
              <div className="loading-message">
                <Loader2 className="spin" size={16} />
                Analyzing repository. This may take a few minutes...
              </div>
            )}

            {error && (
              <div className="error-message">{error}</div>
            )}
          </section>
        ) : (
          <section className="workspace">
            <aside className="sidebar">
              <div className="sidebar-heading">WORKSPACE</div>

              <div className="repo-item">
                <FolderGit2 size={17} />
                <span>
                  {repository.split("/").slice(-1)[0].replace(".git", "")}
                </span>
              </div>

              <div className="repo-card">
                <div className="sidebar-heading">REPOSITORY</div>
                <strong>
                  {repository.split("/").slice(-2).join("/")}
                </strong>
              </div>

              <div className="sidebar-heading stats-heading">
                INDEX SUMMARY
              </div>

              <div className="stat">
                <Files size={17} />
                <strong>{files}</strong>
                <span>Python files</span>
              </div>

              <div className="stat">
                <Layers size={17} />
                <strong>{chunks}</strong>
                <span>Code chunks</span>
              </div>

              <div className="indexed-label">
                <span className="status-dot" />
                Successfully indexed
              </div>
            </aside>

            <section className="chat-panel">
              <div className="chat-heading">
                <div className="chat-title">
                  <div className="chat-icon">
                    <MessageCircle size={19} />
                  </div>

                  <div>
                    <h2>Ask your codebase</h2>
                    <p>Ask questions about your repository</p>
                  </div>
                </div>

                <span className="ready-label">Ready</span>
              </div>

              <div className="chat-content">
                {!answer ? (
                  <div className="empty-chat">
                    <div className="empty-icon">
                      <Code2 size={25} />
                    </div>

                    <h3>What would you like to understand?</h3>

                    <p>
                      Ask about functions, classes, architecture
                      or code behaviour.
                    </p>

                    <button
                      className="suggestion"
                      onClick={() =>
                        setQuestion("How does this repository work?")
                      }
                    >
                      How does this repository work?
                      <ArrowRight size={14} />
                    </button>
                  </div>
                ) : (
                  <div className="answer">
                    <div className="answer-label">
                      <Sparkles size={16} />
                      CodeLens
                    </div>

                    <p className="answer-text">{answer}</p>

                    {sources.length > 0 && (
                      <div className="sources">
                        <div className="sources-heading">
                          SOURCE REFERENCES
                        </div>

                        {sources.map((source, index) => (
                          <div className="source-item" key={index}>
                            <span>{source.file_path}</span>
                            <span>
                              Lines {source.start_line}–
                              {source.end_line}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>

              <div className="composer">
                <input
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  onKeyDown={(e) =>
                    e.key === "Enter" && askQuestion()
                  }
                  placeholder="Ask a question about your codebase..."
                  disabled={asking}
                />

                <button
                  onClick={askQuestion}
                  disabled={asking || !question.trim()}
                  aria-label="Send question"
                >
                  {asking ? (
                    <Loader2 className="spin" size={18} />
                  ) : (
                    <ArrowUp size={19} />
                  )}
                </button>
              </div>

              {asking && (
                <div className="loading-message">
                  <Loader2 className="spin" size={15} />
                  Analyzing your question...
                </div>
              )}

              {error && (
                <div className="error-message">{error}</div>
              )}
            </section>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;

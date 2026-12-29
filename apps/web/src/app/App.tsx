import { useCallback, useEffect, useMemo, useState } from "react";
import { HashRouter, NavLink, Outlet, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { BrandMark } from "../components/BrandMark";
import {
  SYNTHETIC_DEMO,
  type DemoInvestigation,
  type SurvivalCellStatus,
} from "../lib/demoData";

const STATUS_META: Record<
  SurvivalCellStatus,
  { label: string; symbol: string; summary: string }
> = {
  PASS: {
    label: "Pass",
    symbol: "✓",
    summary: "Historical expectation remained satisfied under this revision.",
  },
  ASSERTION_FAILURE: {
    label: "Failed",
    symbol: "×",
    summary:
      "Observed mismatch against the historical assertion. Requires investigation before concluding a regression.",
  },
  TARGET_API_UNAVAILABLE: {
    label: "API absent",
    symbol: "⊘",
    summary:
      "Target revision no longer defines the referenced symbol or API. Not a behavioural failure.",
  },
  FIXTURE_FAILURE: {
    label: "Fixture",
    symbol: "△",
    summary:
      "Required historical fixture was unavailable or incompatible in the target revision.",
  },
  NOT_EXECUTED: {
    label: "Untested",
    symbol: "·",
    summary: "Revision was not executed. Never interpolated from neighbouring revisions.",
  },
  SKIPPED: {
    label: "Skipped",
    symbol: "–",
    summary: "Execution skipped due to an explicit marker or conditional exclusion.",
  },
};

function StatusLabel({ status }: { status: SurvivalCellStatus }) {
  const m = STATUS_META[status];
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: "0.4rem" }}>
      <span className={`status-icon-${status}`} aria-hidden="true" style={{ fontWeight: 600 }}>
        {m.symbol}
      </span>
      <span>{m.label}</span>
    </span>
  );
}

/* -------------------------------------------------------------------------- */
/* PUBLIC PRODUCT WEBSITE (/)                                                 */
/* -------------------------------------------------------------------------- */

function PublicHeader({
  theme,
  toggleTheme,
}: {
  theme: "light" | "dark";
  toggleTheme: () => void;
}) {
  const location = useLocation();
  const navigate = useNavigate();

  const scrollTop = () => window.scrollTo({ top: 0, behavior: "smooth" });
  const scrollToSection = (id: string) => {
    if (location.pathname === "/") {
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
      return;
    }
    navigate("/");
    window.setTimeout(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });
    }, 60);
  };

  return (
    <header className="site-header">
      <div className="site-header-inner">
        <NavLink to="/" className="wordmark" onClick={scrollTop}>
          <BrandMark size={18} />
          <span>TestAfterlife</span>
        </NavLink>
        <nav className="site-nav" aria-label="Product navigation">
          <button type="button" className="nav-link-btn" onClick={() => scrollToSection("product")}>
            Product
          </button>
          <button type="button" className="nav-link-btn" onClick={() => scrollToSection("how-it-works")}>
            How it works
          </button>
          <NavLink to="/about">About</NavLink>
          <NavLink to="/contact">Contact us</NavLink>
          <NavLink to="/docs">Documentation</NavLink>
          <button
            type="button"
            className="btn-secondary"
            style={{ padding: "0.35rem 0.7rem", fontSize: "13px" }}
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "light" ? "dark" : "light"} mode`}
            title="Toggle theme (Ctrl+B)"
          >
            {theme === "light" ? "Dark" : "Light"}
          </button>
          <NavLink to="/survival" className="btn-primary">
            Launch workspace
          </NavLink>
        </nav>
      </div>
    </header>
  );
}

function PublicFooter() {
  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <div>
          <strong>TestAfterlife</strong>: Open-source software archaeology laboratory.
          <br />
          <span className="meta-text">
            MIT License · Aditya Raj ·{" "}
            <a
              href="https://mail.google.com/mail/?view=cm&fs=1&to=aditya.swe.work@gmail.com"
              target="_blank"
              rel="noreferrer"
            >
              aditya.swe.work@gmail.com
            </a>
          </span>
        </div>
        <div style={{ display: "flex", gap: "1.5rem", flexWrap: "wrap" }}>
          <NavLink to="/survival">Workspace</NavLink>
          <NavLink to="/about">About</NavLink>
          <NavLink to="/contact">Contact us</NavLink>
          <NavLink to="/docs">Documentation</NavLink>
          <a href="https://github.com/adityadivine" target="_blank" rel="noreferrer">
            GitHub
          </a>
          <a href="https://www.linkedin.com/in/adityadivine/" target="_blank" rel="noreferrer">
            LinkedIn
          </a>
          <a
            href="https://mail.google.com/mail/?view=cm&fs=1&to=aditya.swe.work@gmail.com"
            target="_blank"
            rel="noreferrer"
          >
            Email
          </a>
        </div>
      </div>
    </footer>
  );
}

function AboutPage() {
  return (
    <div style={{ minHeight: "100vh", background: "var(--bg)" }}>
      <main>
        <section className="site-section">
          <div className="hero-block">
            <h1 className="hero-title" style={{ fontSize: "clamp(32px, 4vw, 44px)" }}>
              About TestAfterlife
            </h1>
            <p className="hero-description">
              Deleted tests still have something to say. TestAfterlife is an open-source software
              archaeology laboratory built to recover historical tests, reconstruct how assertions
              evolved across Git history, and surface lost regression protection with reproducible
              evidence.
            </p>
          </div>
          <div className="editorial-row">
            <div>
              <h3>Why it exists</h3>
              <p>
                Conventional testing tools only inspect the tests that remain in your repository
                today. When tests are deleted, renamed, consolidated, or weakened, the behavioural
                intent they encoded quietly disappears. TestAfterlife helps engineers investigate
                what changed and whether important protection was lost.
              </p>
            </div>
            <div>
              <h3>Core engineering principles</h3>
              <ul style={{ margin: 0, paddingLeft: "1.25rem", color: "var(--text-secondary)", display: "grid", gap: "0.5rem" }}>
                <li>Deterministic analysis first; optional local AI strictly layered on evidence.</li>
                <li>No arbitrary host execution of untrusted repository code (fail-closed containers).</li>
                <li>Approval-gated experiments bound to immutable plan digests.</li>
                <li>Zero mandatory paid APIs, hosted vector databases, or cloud services.</li>
                <li>No fabricated findings, execution results, coverage, or citations.</li>
              </ul>
            </div>
          </div>
          <div className="editorial-row">
            <div>
              <h3>Maintainer</h3>
              <p>
                Created and maintained by <strong>Aditya Raj</strong> under the MIT License.
              </p>
              <div className="actions-row">
                <NavLink to="/contact" className="btn-primary">
                  Contact us
                </NavLink>
                <a
                  href="https://github.com/adityadivine/TestAfterlife"
                  target="_blank"
                  rel="noreferrer"
                  className="btn-secondary"
                >
                  View repository
                </a>
              </div>
            </div>
            <div className="editorial-visual">
              <div className="meta-text" style={{ marginBottom: "0.35rem" }}>Project details</div>
              <div className="mono" style={{ fontSize: "13px", lineHeight: 1.8 }}>
                Repository: github.com/adityadivine/TestAfterlife
                <br />
                License: MIT
                <br />
                Modes: Static (browser) &amp; Connected (local Python engine)
              </div>
            </div>
          </div>
        </section>
      </main>
      <PublicFooter />
    </div>
  );
}

function ContactPage() {
  const [name, setName] = useState("");
  const [senderEmail, setSenderEmail] = useState("");
  const [subject, setSubject] = useState("");
  const [message, setMessage] = useState("");
  const [copied, setCopied] = useState(false);
  const recipient = "aditya.swe.work@gmail.com";

  const copyEmail = async () => {
    try {
      await navigator.clipboard.writeText(recipient);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  const buildSubjectAndBody = () => {
    const finalSubject = subject.trim() || "TestAfterlife inquiry";
    const lines = [
      name.trim() ? `From: ${name.trim()}` : null,
      senderEmail.trim() ? `Reply-to: ${senderEmail.trim()}` : null,
      "",
      message.trim(),
    ].filter((line): line is string => line !== null);
    return {
      su: encodeURIComponent(finalSubject),
      body: encodeURIComponent(lines.join("\n").trim()),
    };
  };

  const openGmail = (event: React.FormEvent) => {
    event.preventDefault();
    const { su, body } = buildSubjectAndBody();
    const url = `https://mail.google.com/mail/?view=cm&fs=1&to=${recipient}&su=${su}&body=${body}`;
    window.open(url, "_blank", "noopener,noreferrer");
  };

  const openMailApp = () => {
    const { su, body } = buildSubjectAndBody();
    window.location.href = `mailto:${recipient}?subject=${su}&body=${body}`;
  };

  return (
    <div style={{ minHeight: "100vh", background: "var(--bg)" }}>
      <main>
        <section className="site-section">
          <div className="hero-block">
            <h1 className="hero-title" style={{ fontSize: "clamp(34px, 4.2vw, 46px)" }}>
              Contact us
            </h1>
            <p className="hero-description" style={{ marginBottom: 0 }}>
              Questions, research collaborations, bug reports, or feedback on TestAfterlife are
              always welcome. Reach out directly or compose an email below.
            </p>
          </div>

          <div className="contact-grid">
            <div className="contact-card">
              <h2 className="contact-card-title">Direct channels</h2>
              <p className="meta-text" style={{ margin: 0 }}>
                Maintainer contact details and public profiles.
              </p>
              <ul className="contact-list">
                <li>
                  <span className="contact-list-label">Maintainer</span>
                  <span style={{ fontWeight: 500 }}>Aditya Raj</span>
                </li>
                <li>
                  <span className="contact-list-label">Email</span>
                  <div style={{ display: "flex", alignItems: "center", gap: "0.5rem", flexWrap: "wrap" }}>
                    <a
                      href={`https://mail.google.com/mail/?view=cm&fs=1&to=${recipient}`}
                      target="_blank"
                      rel="noreferrer"
                      className="mono"
                      style={{ fontSize: "13px" }}
                    >
                      {recipient}
                    </a>
                    <button
                      type="button"
                      className="btn-secondary"
                      style={{ padding: "0.25rem 0.55rem", fontSize: "12px" }}
                      onClick={() => void copyEmail()}
                    >
                      {copied ? "Copied" : "Copy"}
                    </button>
                  </div>
                </li>
                <li>
                  <span className="contact-list-label">LinkedIn</span>
                  <a
                    href="https://www.linkedin.com/in/adityadivine/"
                    target="_blank"
                    rel="noreferrer"
                  >
                    linkedin.com/in/adityadivine
                  </a>
                </li>
                <li>
                  <span className="contact-list-label">GitHub</span>
                  <a
                    href="https://github.com/adityadivine"
                    target="_blank"
                    rel="noreferrer"
                  >
                    github.com/adityadivine
                  </a>
                </li>
                <li>
                  <span className="contact-list-label">License</span>
                  <span>MIT (Open source)</span>
                </li>
              </ul>
              <p className="contact-note">
                No form data is sent to or stored on any server. Submitting opens Gmail or your
                default mail client with your draft pre-filled.
              </p>
            </div>

            <form
              onSubmit={openGmail}
              className="contact-card"
              style={{ display: "grid", gap: "1.15rem", width: "100%" }}
              aria-label="Contact email form"
            >
              <div>
                <h2 className="contact-card-title">Send a message</h2>
                <p className="meta-text" style={{ margin: 0 }}>
                  Draft your email here and launch it in Gmail or Apple Mail.
                </p>
              </div>
              <div className="form-row-2">
                <div className="form-field">
                  <label htmlFor="contact-name" className="form-label">Name</label>
                  <input
                    id="contact-name"
                    type="text"
                    className="input"
                    placeholder="Your name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                  />
                </div>
                <div className="form-field">
                  <label htmlFor="contact-email" className="form-label">Your email</label>
                  <input
                    id="contact-email"
                    type="email"
                    className="input"
                    placeholder="you@example.com"
                    value={senderEmail}
                    onChange={(e) => setSenderEmail(e.target.value)}
                  />
                </div>
              </div>
              <div className="form-field">
                <label htmlFor="contact-subject" className="form-label">Subject</label>
                <input
                  id="contact-subject"
                  type="text"
                  className="input"
                  placeholder="TestAfterlife inquiry"
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                />
              </div>
              <div className="form-field">
                <label htmlFor="contact-message" className="form-label">Message</label>
                <textarea
                  id="contact-message"
                  className="textarea"
                  placeholder="Tell us about your question, bug report, or collaboration idea..."
                  required
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                />
              </div>
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  alignItems: "center",
                  justifyContent: "space-between",
                  gap: "0.75rem",
                  paddingTop: "0.5rem",
                  borderTop: "1px solid var(--border)",
                }}
              >
                <div className="actions-row">
                  <button type="submit" className="btn-primary">
                    Send via Gmail
                  </button>
                  <button type="button" className="btn-secondary" onClick={openMailApp}>
                    Open Mail app (Apple Mail)
                  </button>
                </div>
                <span className="meta-text">Replies go to your email</span>
              </div>
            </form>
          </div>
        </section>
      </main>
      <PublicFooter />
    </div>
  );
}

function LandingPage({ demo }: { demo: DemoInvestigation }) {
  const [selectedRev, setSelectedRev] = useState("v3.0");
  const sampleRow = demo.survivalRows[0];
  const sampleStatus = sampleRow.cells[selectedRev] ?? "NOT_EXECUTED";
  const sampleTest = demo.graveyard[0];

  return (
    <div style={{ minHeight: "100vh", background: "var(--bg)" }}>
      <main>
        {/* Hero */}
        <section className="site-section">
          <div className="hero-block">
            <h1 className="hero-title">What did your test suite stop protecting?</h1>
            <p className="hero-description">
              Explore deleted tests, recover historical assertions, and investigate how software
              behaviour changed across Git history, without executing untrusted code on your host.
            </p>
            <div className="actions-row">
              <NavLink to="/survival" className="btn-primary">
                Explore an investigation
              </NavLink>
              <NavLink to="/docs" className="btn-secondary">
                Read the documentation
              </NavLink>
            </div>
          </div>

          {/* Interactive Investigation Demonstration */}
          <div className="demo-surface" aria-label="Interactive investigation demonstration">
            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                justifyContent: "space-between",
                alignItems: "baseline",
                gap: "1rem",
                marginBottom: "1rem",
              }}
            >
              <div>
                <div style={{ fontWeight: 600, fontSize: "15px", overflowWrap: "anywhere" }}>
                  Interactive demonstration: <code className="mono">{sampleTest.name}</code>
                </div>
                <div className="meta-text">
                  Synthetic demo dataset · Select a revision to inspect its recorded outcome and
                  historical assertion.
                </div>
              </div>
              <div role="tablist" aria-label="Sampled revisions" style={{ display: "flex", flexWrap: "wrap", gap: "0.25rem" }}>
                {demo.revisions.map((rev) => (
                  <button
                    key={rev}
                    role="tab"
                    type="button"
                    aria-selected={selectedRev === rev}
                    className={`rev-tab mono${selectedRev === rev ? " active" : ""}`}
                    onClick={() => setSelectedRev(rev)}
                  >
                    {rev}
                  </button>
                ))}
              </div>
            </div>

            <div className="ws-split" style={{ marginTop: "1rem" }}>
              <div>
                <div className="data-table-wrap">
                  <table className="data-table">
                    <thead>
                      <tr>
                        <th>Historical test</th>
                        {demo.revisions.map((rev) => (
                          <th key={rev} className="mono">
                            {rev}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {demo.survivalRows.map((row) => (
                        <tr key={row.lineageId}>
                          <td style={{ fontWeight: 500 }}>{row.testName}</td>
                          {demo.revisions.map((rev) => {
                            const st = row.cells[rev] ?? "NOT_EXECUTED";
                            const isActive =
                              row.lineageId === sampleRow.lineageId && rev === selectedRev;
                            return (
                              <td
                                key={rev}
                                style={{
                                  background: isActive ? "var(--surface-secondary)" : undefined,
                                }}
                              >
                                <StatusLabel status={st} />
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
              <aside className="ws-inspector">
                <div style={{ fontWeight: 600, marginBottom: "0.5rem" }}>
                  Revision {selectedRev}
                </div>
                <div style={{ marginBottom: "0.75rem" }}>
                  <StatusLabel status={sampleStatus} />
                </div>
                <p style={{ fontSize: "14px", color: "var(--text-secondary)", margin: "0 0 1rem" }}>
                  {STATUS_META[sampleStatus].summary}
                </p>
                <div className="meta-text" style={{ marginBottom: "0.4rem" }}>
                  Original historical assertion
                </div>
                <pre>{sampleTest.assertions.join("\n")}</pre>
              </aside>
            </div>
          </div>
        </section>

        {/* Capabilities: Alternating Editorial Layouts */}
        <section id="product" className="site-section">
          <h2 className="section-heading">Built for historical test archaeology</h2>
          <p className="section-lead">
            Conventional testing tools inspect only tests that exist today. TestAfterlife
            reconstructs the behavioural expectations your repository once enforced.
          </p>

          <div className="editorial-row">
            <div>
              <h3>Recover deleted tests</h3>
              <p>
                Separate confirmed deletions from renames, relocations, and disabled tests. Every
                graveyard entry preserves its exact commit, historical assertions, and documentary
                context without inventing maintainer intent.
              </p>
              <NavLink to="/graveyard">Open Test Graveyard →</NavLink>
            </div>
            <div className="editorial-visual">
              <div className="mono" style={{ fontSize: "13px", marginBottom: "0.4rem" }}>
                {sampleTest.name}
              </div>
              <div className="meta-text" style={{ marginBottom: "0.75rem" }}>
                {sampleTest.introducedCommit} → {sampleTest.deletedCommit} ·{" "}
                {sampleTest.commitSubject} ({sampleTest.category})
              </div>
              <pre>{sampleTest.assertions.join("\n")}</pre>
            </div>
          </div>

          <div className="editorial-row reverse">
            <div className="editorial-visual">
              <div className="mono" style={{ fontSize: "13px", marginBottom: "0.5rem" }}>
                v1.0:test_rounding → split_candidate (ambiguous)
              </div>
              <div className="meta-text" style={{ marginBottom: "0.35rem" }}>
                · v2.0:test_rounding_a (assertion_symbol_overlap)
              </div>
              <div className="meta-text">
                · v2.0:test_rounding_b (assertion_symbol_overlap)
              </div>
            </div>
            <div>
              <h3>Explore historical test genealogy</h3>
              <p>
                Track tests across renames, file moves, splits, consolidations, and
                reintroductions. Ambiguous matches remain explicitly ambiguous instead of being
                silently forced into false identity.
              </p>
              <NavLink to="/genealogy">Open Genealogy Explorer →</NavLink>
            </div>
          </div>

          <div className="editorial-row">
            <div>
              <h3>Investigate weakened assertions</h3>
              <p>
                Compare assertions side by side within conservative deterministic domains: numeric
                intervals, collection lengths, exception hierarchies, and string containment. NaN,
                floating-point approximations, and JavaScript loose vs strict equality stay
                conservatively incomparable.
              </p>
              <NavLink to="/assertions">Open Assertion Archaeology →</NavLink>
            </div>
            <div className="editorial-visual">
              <div className="mono meta-text" style={{ marginBottom: "0.5rem" }}>
                {demo.assertions[0].testName} · {demo.assertions[0].revisionRange}
              </div>
              <pre>{`- ${demo.assertions[0].before}\n+ ${demo.assertions[0].after}`}</pre>
              <div className="meta-text" style={{ marginTop: "0.5rem" }}>
                {demo.assertions[0].classification}
              </div>
            </div>
          </div>

          <div className="editorial-row reverse">
            <div className="editorial-visual">
              <div className="mono" style={{ fontSize: "13px", lineHeight: 1.7 }}>
                Isolation: --network=none --cap-drop=ALL
                <br />
                User: 65534:65534 · Rootfs: read-only
                <br />
                Approval: immutable SHA-256 plan digest
              </div>
            </div>
            <div>
              <h3>Reproduce historical outcomes safely</h3>
              <p>
                Resurrect historical tests in Exact, Mechanical, or approval-gated Assisted modes
                inside fail-closed containers via the local Python engine. AI can never self-approve
                or execute experiments.
              </p>
              <NavLink to="/resurrection">Open Resurrection Lab →</NavLink>
            </div>
          </div>
        </section>

        {/* How It Works */}
        <section id="how-it-works" className="site-section">
          <h2 className="section-heading">How it works</h2>
          <p className="section-lead">
            Deterministic repository analysis first, optional local AI strictly layered on top of
            verified evidence.
          </p>
          <ol className="steps-list">
            <li>
              <div className="step-num">01</div>
              <h3 className="step-title">Select or import</h3>
              <p className="step-desc">
                Open the browser demo, import a v1 JSON bundle, or point the local CLI at a Git
                repository.
              </p>
            </li>
            <li>
              <div className="step-num">02</div>
              <h3 className="step-title">Discover history</h3>
              <p className="step-desc">
                Parse Python and JS/TS test files directly from historical Git objects with zero
                code execution.
              </p>
            </li>
            <li>
              <div className="step-num">03</div>
              <h3 className="step-title">Trace lineages</h3>
              <p className="step-desc">
                Detect renames, moves, splits, consolidations, deletions, and assertion strength
                changes.
              </p>
            </li>
            <li>
              <div className="step-num">04</div>
              <h3 className="step-title">Run isolated checks</h3>
              <p className="step-desc">
                Approve immutable plans to execute historical tests inside network-disabled
                containers.
              </p>
            </li>
            <li>
              <div className="step-num">05</div>
              <h3 className="step-title">Export evidence</h3>
              <p className="step-desc">
                Review rules-based recommendations and export reproducible bundles or patch
                proposals.
              </p>
            </li>
          </ol>
        </section>

        {/* Evidence & Security */}
        <section className="site-section">
          <h2 className="section-heading">Evidence and security boundaries</h2>
          <p className="section-lead">
            Not every nonzero exit status is a regression. TestAfterlife separates behavioural
            mismatches from environmental incompatibility and untested revisions.
          </p>
          <div className="data-table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Outcome</th>
                  <th>Meaning</th>
                  <th>What it does not prove</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>
                    <StatusLabel status="PASS" />
                  </td>
                  <td>Historical assertion succeeded on the target revision.</td>
                  <td>Does not prove all original suite expectations remain protected.</td>
                </tr>
                <tr>
                  <td>
                    <StatusLabel status="ASSERTION_FAILURE" />
                  </td>
                  <td>Observed mismatch against the historical assertion.</td>
                  <td>Not automatic proof of a regression; specification may have changed.</td>
                </tr>
                <tr>
                  <td>
                    <StatusLabel status="TARGET_API_UNAVAILABLE" />
                  </td>
                  <td>Referenced production symbol or module was removed.</td>
                  <td>Not a behavioural assertion failure.</td>
                </tr>
                <tr>
                  <td>
                    <StatusLabel status="FIXTURE_FAILURE" />
                  </td>
                  <td>Historical fixture or test data could not be reconstructed.</td>
                  <td>Not a product defect.</td>
                </tr>
                <tr>
                  <td>
                    <StatusLabel status="NOT_EXECUTED" />
                  </td>
                  <td>Revision was not sampled or executed.</td>
                  <td>Never interpolated from neighbouring passing or failing revisions.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        {/* Getting Started */}
        <section className="site-section">
          <h2 className="section-heading">Getting started</h2>
          <p className="section-lead">
            Use Static Mode directly in your browser or run the local deterministic engine with zero
            mandatory paid infrastructure.
          </p>
          <div className="diff-pair">
            <div>
              <h3 style={{ fontSize: "17px", margin: "0 0 0.5rem" }}>Explore in browser</h3>
              <p className="meta-text" style={{ margin: "0 0 1rem" }}>
                Static Mode runs locally in your browser using the synthetic investigation or an
                imported v1 JSON bundle.
              </p>
              <div className="actions-row">
                <NavLink to="/survival" className="btn-primary">
                  Open Survival Matrix
                </NavLink>
                <NavLink to="/library" className="btn-secondary">
                  Import JSON
                </NavLink>
              </div>
            </div>
            <div>
              <h3 style={{ fontSize: "17px", margin: "0 0 0.5rem" }}>Install local engine</h3>
              <pre>{`cd engine
uv sync --extra dev
uv run testafterlife doctor
uv run testafterlife scan .. --max-commits 25`}</pre>
            </div>
          </div>
        </section>
      </main>

      <PublicFooter />
    </div>
  );
}

/* -------------------------------------------------------------------------- */
/* INVESTIGATION WORKSPACE VIEWS                                              */
/* -------------------------------------------------------------------------- */

function OverviewPage({ demo }: { demo: DemoInvestigation }) {
  const totalCells = demo.survivalRows.length * demo.revisions.length;
  const tested = demo.survivalRows.reduce(
    (sum, r) => sum + demo.revisions.filter((rev) => r.cells[rev] !== "NOT_EXECUTED").length,
    0,
  );
  const failed = demo.survivalRows.reduce(
    (sum, r) => sum + demo.revisions.filter((rev) => r.cells[rev] === "ASSERTION_FAILURE").length,
    0,
  );

  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Overview</h1>
        <p className="ws-subtitle">
          Investigation summary for <code className="mono">{demo.repository.name}</code> (
          {demo.repository.scope}, synthetic demonstration dataset).
        </p>
      </header>

      <div className="metrics-strip">
        <div>
          <div className="metric-num">{demo.repository.commitsScanned}</div>
          <div className="metric-label">Commits scanned</div>
        </div>
        <div>
          <div className="metric-num">{demo.graveyard.length}</div>
          <div className="metric-label">Deleted tests catalogued</div>
        </div>
        <div>
          <div className="metric-num">{demo.assertions.length}</div>
          <div className="metric-label">Assertion changes</div>
        </div>
        <div>
          <div className="metric-num">
            {tested}/{totalCells}
          </div>
          <div className="metric-label">Matrix observations ({failed} failed)</div>
        </div>
      </div>

      <h2 style={{ fontSize: "17px", fontWeight: 600, margin: "0 0 0.75rem" }}>
        Evidence narrative
      </h2>
      <p style={{ maxWidth: "72ch", color: "var(--text-secondary)", margin: "0 0 1.5rem" }}>
        Across {demo.revisions.length} sampled revisions ({demo.revisions.join(", ")}),{" "}
        {demo.graveyard.length} historical tests were confirmed removed from the active suite. One
        lineage shows an ambiguous split candidate preserved explicitly, and{" "}
        {demo.assertions.length} assertion modifications were classified conservatively without
        claiming unverified semantic equivalence.
      </p>
      <div className="actions-row">
        <NavLink to="/survival" className="btn-primary">
          Open Survival Matrix
        </NavLink>
        <NavLink to="/graveyard" className="btn-secondary">
          Browse Test Graveyard
        </NavLink>
        <NavLink to="/assertions" className="btn-secondary">
          Review Assertion Diffs
        </NavLink>
      </div>
    </div>
  );
}

function ObservatoryPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Observatory</h1>
        <p className="ws-subtitle">
          Chronological repository scope, detected frameworks, and explicit analysis limitations.
        </p>
      </header>
      <div className="data-table-wrap" style={{ marginBottom: "2rem" }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>Property</th>
              <th>Value</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Repository</td>
              <td className="mono">{demo.repository.name}</td>
            </tr>
            <tr>
              <td>Default branch</td>
              <td className="mono">{demo.repository.defaultBranch}</td>
            </tr>
            <tr>
              <td>Traversal scope</td>
              <td>{demo.repository.scope}</td>
            </tr>
            <tr>
              <td>Detected frameworks</td>
              <td className="mono">{demo.repository.frameworks.join(", ")}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <h2 style={{ fontSize: "17px", fontWeight: 600, margin: "0 0 0.6rem" }}>
        Known limitations
      </h2>
      <ul style={{ margin: 0, paddingLeft: "1.25rem", color: "var(--text-secondary)" }}>
        {demo.limitations.map((item) => (
          <li key={item} style={{ marginBottom: "0.4rem" }}>
            {item}
          </li>
        ))}
      </ul>
    </div>
  );
}

function SurvivalMatrixPage({ demo }: { demo: DemoInvestigation }) {
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("all");
  const [selected, setSelected] = useState<{
    lineageId: string;
    testName: string;
    rev: string;
    status: SurvivalCellStatus;
  }>({
    lineageId: demo.survivalRows[0].lineageId,
    testName: demo.survivalRows[0].testName,
    rev: demo.revisions[2],
    status: demo.survivalRows[0].cells[demo.revisions[2]] ?? "NOT_EXECUTED",
  });

  const rows = useMemo(() => {
    const q = query.trim().toLowerCase();
    return demo.survivalRows.filter((r) => {
      if (q && !r.testName.toLowerCase().includes(q)) return false;
      if (filter !== "all") return demo.revisions.some((rev) => r.cells[rev] === filter);
      return true;
    });
  }, [demo.revisions, demo.survivalRows, filter, query]);

  const meta = STATUS_META[selected.status];

  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Survival Matrix</h1>
        <p className="ws-subtitle">
          Observed outcomes of historical tests across sampled revisions ({demo.revisions.join(", ")}
          ). Select any cell to inspect provenance and limitations.
        </p>
      </header>

      <div className="toolbar">
        <input
          aria-label="Search matrix tests"
          className="input toolbar-input"
          placeholder="Filter historical tests..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <select
          aria-label="Filter by outcome"
          className="select"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
        >
          <option value="all">All outcomes</option>
          <option value="PASS">Pass</option>
          <option value="ASSERTION_FAILURE">Failed</option>
          <option value="TARGET_API_UNAVAILABLE">API absent</option>
          <option value="FIXTURE_FAILURE">Fixture</option>
          <option value="NOT_EXECUTED">Untested</option>
        </select>
      </div>

      <div className="ws-split">
        <div className="data-table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Historical test</th>
                {demo.revisions.map((rev) => (
                  <th key={rev} className="mono">
                    {rev}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.lineageId}>
                  <td>
                    <div style={{ fontWeight: 500 }}>{row.testName}</div>
                    <div className="mono meta-text" style={{ fontSize: "12px" }}>
                      {row.lineageId}
                    </div>
                  </td>
                  {demo.revisions.map((rev) => {
                    const st = row.cells[rev] ?? "NOT_EXECUTED";
                    const isSel =
                      selected.lineageId === row.lineageId && selected.rev === rev;
                    return (
                      <td key={rev} style={{ padding: "0.45rem 0.35rem" }}>
                        <button
                          type="button"
                          aria-label={`${row.testName} at ${rev}: ${STATUS_META[st].label}`}
                          aria-pressed={isSel}
                          className={`matrix-cell${isSel ? " is-selected" : ""}`}
                          onClick={() =>
                            setSelected({
                              lineageId: row.lineageId,
                              testName: row.testName,
                              rev,
                              status: st,
                            })
                          }
                        >
                          <StatusLabel status={st} />
                        </button>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <aside className="ws-inspector" aria-label="Cell Evidence Inspector">
          <div className="meta-text" style={{ marginBottom: "0.25rem" }}>
            Evidence inspector
          </div>
          <h2 style={{ fontSize: "18px", fontWeight: 600, margin: "0 0 0.75rem" }}>
            {selected.testName}
          </h2>
          <div style={{ marginBottom: "0.85rem" }}>
            <StatusLabel status={selected.status} />
            <span className="meta-text mono" style={{ marginLeft: "0.75rem" }}>
              {selected.rev}
            </span>
          </div>
          <p style={{ fontSize: "14px", color: "var(--text-secondary)", margin: "0 0 1.25rem" }}>
            {meta.summary}
          </p>
          <div className="meta-text" style={{ display: "grid", gap: "0.4rem" }}>
            <div>
              Lineage: <code className="mono">{selected.lineageId}</code>
            </div>
            <div>Provenance: Synthetic demonstration</div>
            <div>Interpolation: Disabled (sampled revisions only)</div>
          </div>
        </aside>
      </div>
    </div>
  );
}

function GraveyardPage({ demo }: { demo: DemoInvestigation }) {
  const [query, setQuery] = useState("");
  const [fw, setFw] = useState("all");
  const [selId, setSelId] = useState(demo.graveyard[0]?.id ?? "");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return demo.graveyard.filter((g) => {
      if (fw !== "all" && g.framework !== fw) return false;
      if (!q) return true;
      return (
        g.name.toLowerCase().includes(q) ||
        g.category.toLowerCase().includes(q) ||
        g.commitSubject.toLowerCase().includes(q)
      );
    });
  }, [demo.graveyard, fw, query]);

  const active = filtered.find((g) => g.id === selId) ?? filtered[0] ?? null;

  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Test Graveyard</h1>
        <p className="ws-subtitle">
          Archive of confirmed deleted historical tests, separated from renames and relocations.
        </p>
      </header>
      <div className="toolbar">
        <input
          aria-label="Filter graveyard"
          className="input toolbar-input"
          placeholder="Search test name or commit..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <select
          aria-label="Filter by framework"
          className="select"
          value={fw}
          onChange={(e) => setFw(e.target.value)}
        >
          <option value="all">All frameworks</option>
          <option value="pytest">pytest</option>
          <option value="vitest">vitest</option>
        </select>
      </div>
      <div className="ws-split">
        <div className="data-table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>Historical test</th>
                <th>Framework</th>
                <th>Category</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((item) => (
                <tr
                  key={item.id}
                  className={`row-click${active?.id === item.id ? " row-active" : ""}`}
                  onClick={() => setSelId(item.id)}
                >
                  <td>
                    <div className="mono" style={{ fontSize: "13px", fontWeight: 500 }}>
                      {item.name}
                    </div>
                    <div className="mono meta-text" style={{ fontSize: "12px" }}>
                      {item.introducedCommit} → {item.deletedCommit}
                    </div>
                  </td>
                  <td className="mono">{item.framework}</td>
                  <td className="meta-text" style={{ overflowWrap: "anywhere" }}>{item.category}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {active && (
          <aside className="ws-inspector">
            <div className="meta-text" style={{ marginBottom: "0.25rem" }}>
              Deleted test details
            </div>
            <h2 className="mono" style={{ fontSize: "14px", fontWeight: 600, margin: "0 0 0.75rem", overflowWrap: "anywhere" }}>
              {active.name}
            </h2>
            <p style={{ fontSize: "14px", color: "var(--text-secondary)", margin: "0 0 1rem" }}>
              {active.commitSubject || "(No commit message recorded)"}
            </p>
            <div className="meta-text" style={{ marginBottom: "0.4rem" }}>
              Historical assertions
            </div>
            <pre>{active.assertions.join("\n")}</pre>
          </aside>
        )}
      </div>
    </div>
  );
}

function GenealogyPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Genealogy</h1>
        <p className="ws-subtitle">
          Directed historical lineages across renames, splits, and ambiguous candidates. Solid
          lines mark deterministic matches; dashed lines preserve uncertainty.
        </p>
      </header>
      <div style={{ display: "grid", gap: "2.5rem" }}>
        {demo.lineages.map((lin) => {
          const nodes = Array.from(new Set(lin.edges.flatMap((e) => [e.from, e.to])));
          const colGap = nodes.length > 1 ? 260 : 0;
          const height = lin.edges.length > 1 ? 148 : 96;
          const pos: Record<string, { x: number; y: number }> = {};
          nodes.forEach((id, i) => {
            const isSplit = nodes.length >= 3 && i >= 1;
            pos[id] = { x: 90 + (isSplit && i === 2 ? colGap : i * colGap), y: isSplit ? (i === 1 ? 38 : 104) : height / 2 };
          });
          return (
            <section key={lin.id} style={{ borderBottom: "1px solid var(--border)", paddingBottom: "2rem" }}>
              <h2 className="mono" style={{ fontSize: "16px", fontWeight: 600, margin: "0 0 0.25rem" }}>
                {lin.name}{" "}
                <span className="meta-text" style={{ fontWeight: 400, fontFamily: "var(--sans)" }}>
                  · {lin.status}
                </span>
              </h2>
              <svg
                role="img"
                aria-label={`Lineage diagram for ${lin.name}`}
                viewBox={`0 0 640 ${height}`}
                style={{ width: "100%", maxWidth: "680px", height: "auto", display: "block", margin: "0.75rem 0" }}
              >
                {lin.edges.map((e, i) => {
                  const a = pos[e.from];
                  const b = pos[e.to];
                  if (!a || !b) return null;
                  return (
                    <g key={i}>
                      <line
                        x1={a.x + 8}
                        y1={a.y}
                        x2={b.x - 8}
                        y2={b.y}
                        stroke={e.ambiguous ? "var(--status-warn)" : "var(--status-pass)"}
                        strokeWidth="1.75"
                        strokeDasharray={e.ambiguous ? "5 4" : undefined}
                      />
                      <text x={(a.x + b.x) / 2} y={(a.y + b.y) / 2 - 8} textAnchor="middle" fill="var(--muted)" fontSize="11.5" fontFamily="var(--mono)">
                        {e.relation}
                      </text>
                    </g>
                  );
                })}
                {nodes.map((id) => {
                  const p = pos[id];
                  return (
                    <g key={id}>
                      <circle cx={p.x} cy={p.y} r="6.5" fill="var(--surface)" stroke="var(--text)" strokeWidth="2" />
                      <text x={p.x} y={p.y + 22} textAnchor="middle" fill="var(--text)" fontSize="12" fontFamily="var(--mono)">
                        {id}
                      </text>
                    </g>
                  );
                })}
              </svg>
              <div className="data-table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>From</th>
                      <th>Relation</th>
                      <th>To</th>
                      <th>Signals</th>
                      <th>Ambiguity</th>
                    </tr>
                  </thead>
                  <tbody>
                    {lin.edges.map((e, i) => (
                      <tr key={i}>
                        <td className="mono">{e.from}</td>
                        <td className="mono">{e.relation}</td>
                        <td className="mono">{e.to}</td>
                        <td>{e.signals.join(", ")}</td>
                        <td className="meta-text">{e.ambiguous ? "Preserved (uncertain)" : "Confirmed"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>
          );
        })}
      </div>
    </div>
  );
}

function AssertionsPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Assertions</h1>
        <p className="ws-subtitle">
          Readable side-by-side assertion comparisons within conservative deterministic domains.
        </p>
      </header>
      <div style={{ display: "grid", gap: "2rem" }}>
        {demo.assertions.map((a) => (
          <section key={a.id} style={{ borderBottom: "1px solid var(--border)", paddingBottom: "1.75rem" }}>
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.5rem" }}>
              <div className="mono" style={{ fontSize: "14px", fontWeight: 600 }}>
                {a.testName}
              </div>
              <span className="meta-text mono">{a.classification}</span>
            </div>
            <div className="meta-text" style={{ margin: "0.2rem 0 0.75rem" }}>
              {a.revisionRange} · domain: {a.domain}
            </div>
            <div className="diff-pair">
              <pre>- {a.before}</pre>
              <pre>+ {a.after}</pre>
            </div>
            <p style={{ fontSize: "14px", color: "var(--text-secondary)", margin: 0 }}>
              {a.rationale}
            </p>
          </section>
        ))}
      </div>
    </div>
  );
}

function ResurrectionLabPage({ demo }: { demo: DemoInvestigation }) {
  const [selectedId, setSelectedId] = useState(demo.graveyard[0]?.id ?? "");
  const [targetRev, setTargetRev] = useState(demo.revisions[demo.revisions.length - 1] ?? "v4.0");
  const [mode, setMode] = useState<"exact" | "mechanical" | "assisted">("exact");
  const test = demo.graveyard.find((g) => g.id === selectedId) ?? demo.graveyard[0];

  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Resurrection Lab</h1>
        <p className="ws-subtitle">
          Plan controlled historical test transplantation. Execution requires the local engine and
          explicit human approval of an immutable SHA-256 plan digest.
        </p>
      </header>
      <div className="toolbar">
        <select aria-label="Select historical test" className="select" value={selectedId} onChange={(e) => setSelectedId(e.target.value)}>
          {demo.graveyard.map((g) => (
            <option key={g.id} value={g.id}>{g.name}</option>
          ))}
        </select>
        <select aria-label="Select target revision" className="select" value={targetRev} onChange={(e) => setTargetRev(e.target.value)}>
          {demo.revisions.map((r) => (
            <option key={r} value={r}>Target: {r}</option>
          ))}
        </select>
        <select aria-label="Transplantation mode" className="select" value={mode} onChange={(e) => setMode(e.target.value as "exact" | "mechanical" | "assisted")}>
          <option value="exact">Exact (unmodified assertions)</option>
          <option value="mechanical">Mechanical (import path map)</option>
          <option value="assisted">Assisted (requires diff approval)</option>
        </select>
      </div>
      {test && (
        <pre>{`# Static Mode Plan Preview (zero container executed in browser)
# Isolation: --network=none --cap-drop=ALL --user=65534:65534 --read-only
# Source: ${test.introducedCommit} -> Target: ${targetRev} | Mode: ${mode}
${test.assertions.join("\n")}`}</pre>
      )}
    </div>
  );
}

function RecommendationsPage({ demo }: { demo: DemoInvestigation }) {
  const recs = [
    { name: demo.graveyard[0].name, cls: "INVESTIGATE_BEHAVIOURAL_CHANGE", pos: "baseline verified, no replacement, mismatch observed", neg: "None" },
    { name: demo.graveyard[1].name, cls: "LIKELY_OBSOLETE_WITH_EVIDENCE", pos: "None", neg: "documented feature removed" },
    { name: demo.graveyard[2].name, cls: "RESTORATION_CANDIDATE", pos: "baseline verified, adds coverage", neg: "historically flaky" },
  ];
  const downloadPatch = (name: string) => {
    const blob = new Blob([`# TestAfterlife Proposed Restoration Patch (DO NOT AUTO-APPLY)\n# Test: ${name}\n`], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "restoration-proposal.patch";
    a.click();
    URL.revokeObjectURL(url);
  };
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Recommendations</h1>
        <p className="ws-subtitle">
          Rule-based recommendations with inspectable signals. Patches never auto-modify external
          repositories.
        </p>
      </header>
      <div className="data-table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Test</th>
              <th>Classification</th>
              <th>Positive signals</th>
              <th>Negative signals</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            {recs.map((r) => (
              <tr key={r.name}>
                <td className="mono" style={{ fontSize: "13px" }}>{r.name}</td>
                <td className="mono" style={{ fontSize: "12.5px" }}>{r.cls}</td>
                <td>{r.pos}</td>
                <td className="meta-text">{r.neg}</td>
                <td>
                  <button type="button" className="btn-secondary" onClick={() => downloadPatch(r.name)}>
                    Export patch
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function LibraryPage({ demo }: { demo: DemoInvestigation }) {
  const [msg, setMsg] = useState("");
  const handleFile = async (file: File | undefined) => {
    if (!file) return;
    try {
      const parsed = JSON.parse(await file.text()) as { schema_version?: string; title?: string };
      if (parsed.schema_version !== "v1") {
        setMsg("Rejected: unsupported or missing schema_version (expected 'v1').");
        return;
      }
      setMsg(`Validated v1 investigation artifact: ${parsed.title ?? file.name}`);
    } catch {
      setMsg("Rejected: invalid JSON investigation artifact.");
    }
  };
  const handleExport = () => {
    const blob = new Blob([JSON.stringify({ schema_version: "v1", ...demo }, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${demo.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Library</h1>
        <p className="ws-subtitle">Export or validate portable versioned (v1) investigation artifacts.</p>
      </header>
      <div className="data-table-wrap" style={{ marginBottom: "1.5rem" }}>
        <table className="data-table">
          <thead>
            <tr>
              <th>Investigation</th>
              <th>Provenance</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td style={{ fontWeight: 500 }}>{demo.title}</td>
              <td className="meta-text">Synthetic demo</td>
              <td>
                <div className="actions-row">
                  <button type="button" className="btn-primary" onClick={handleExport}>Export v1 JSON</button>
                  <label className="btn-secondary">
                    Validate import JSON
                    <input type="file" accept="application/json" style={{ display: "none" }} onChange={(e) => void handleFile(e.target.files?.[0])} />
                  </label>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      {msg && <p className="meta-text">{msg}</p>}
    </div>
  );
}

function AIWorkspacePage({ demo }: { demo: DemoInvestigation }) {
  const [cutoff, setCutoff] = useState("2026-12-31");
  const [question, setQuestion] = useState("");
  const [preview, setPreview] = useState<string | null>(null);
  const runPreview = (q: string) => {
    setQuestion(q);
    setPreview(
      `Local Ollama unavailable in Static Mode. In Connected Mode this runs through the bounded ` +
        `workflow (scope: ${demo.repository.name}, cutoff: ${cutoff}) with strict citation validation.`,
    );
  };
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">AI Assistant</h1>
        <p className="ws-subtitle">
          Optional local-only evidence assistant. Deterministic workflows never require AI or paid
          APIs.
        </p>
      </header>
      <div className="toolbar">
        <label className="meta-text" style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
          Historical cutoff
          <input aria-label="Historical cutoff date" className="input" type="date" value={cutoff} onChange={(e) => setCutoff(e.target.value)} />
        </label>
        <button type="button" className="btn-secondary" onClick={() => runPreview("Why was test_session_expiration deleted?")}>Explain deletion</button>
        <button type="button" className="btn-secondary" onClick={() => runPreview("Compare status_code == 201 vs < 400")}>Compare assertion</button>
      </div>
      <div className="toolbar">
        <input aria-label="AI investigation question" className="input toolbar-input" style={{ flex: 1 }} placeholder="Ask an evidence-grounded question..." value={question} onChange={(e) => setQuestion(e.target.value)} />
        <button type="button" className="btn-primary" onClick={() => runPreview(question || "Summarize deleted tests")}>Preview workflow</button>
      </div>
      {preview && <p className="meta-text">{preview}</p>}
    </div>
  );
}

function DocsPage() {
  const items = [
    ["Overview", "/overview", "Summarizes active investigation coverage, deleted tests, and assertion changes."],
    ["Observatory", "/observatory", "Shows traversal scope, detected frameworks, and explicit analysis limitations."],
    ["Survival Matrix", "/survival", "Plain analytical comparison table across sampled revisions. Select any cell to inspect evidence. Untested cells are never interpolated."],
    ["Test Graveyard", "/graveyard", "Searchable archive of confirmed deleted historical tests with inline commit and assertion details."],
    ["Genealogy", "/genealogy", "Directed SVG lineage flow diagram and edge table distinguishing deterministic matches from ambiguous candidates."],
    ["Assertions", "/assertions", "Side-by-side monospace diffs with conservative domain classifications (NaN, pytest.approx, and JS == vs === stay incomparable)."],
    ["Resurrection Lab", "/resurrection", "Prepares Exact, Mechanical, or approval-gated Assisted transplantation plans for the local engine."],
    ["Recommendations", "/recommendations", "Inspectable rule-based classifications and downloadable DO NOT AUTO-APPLY patch proposals."],
    ["Library", "/library", "Export and validate portable v1 investigation JSON bundles."],
    ["AI Assistant", "/ai", "Optional local Ollama + hybrid RAG workflow preview with historical cutoff support."],
    ["Settings", "/settings", "Local CLI setup commands and light/dark theme preference."],
  ] as const;

  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Documentation</h1>
        <p className="ws-subtitle">
          How to use every TestAfterlife workspace, plus Static Mode vs Connected Mode boundaries.
        </p>
      </header>
      <div className="data-table-wrap">
        <table className="data-table">
          <thead>
            <tr>
              <th>Workspace</th>
              <th>Purpose and usage</th>
              <th>Open</th>
            </tr>
          </thead>
          <tbody>
            {items.map(([title, route, desc]) => (
              <tr key={route}>
                <td style={{ fontWeight: 600, whiteSpace: "nowrap" }}>{title}</td>
                <td style={{ color: "var(--text-secondary)" }}>{desc}</td>
                <td style={{ whiteSpace: "nowrap" }}><NavLink to={route}>Open →</NavLink></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function SettingsPage({ theme, toggleTheme }: { theme: "light" | "dark"; toggleTheme: () => void }) {
  return (
    <div>
      <header className="ws-header">
        <h1 className="ws-title">Settings</h1>
        <p className="ws-subtitle">Appearance preference and local deterministic engine setup.</p>
      </header>
      <div style={{ display: "grid", gap: "2rem", maxWidth: "680px" }}>
        <section>
          <h2 style={{ fontSize: "17px", fontWeight: 600, margin: "0 0 0.5rem" }}>Appearance</h2>
          <button type="button" className="btn-secondary" onClick={toggleTheme}>
            Theme: {theme === "light" ? "Light" : "Dark"}
          </button>
          <p className="meta-text" style={{ marginTop: "0.5rem" }}>
            Press <code className="mono">Ctrl+B</code> (or <code className="mono">⌘+B</code>) anywhere to toggle.
          </p>
        </section>
        <section>
          <h2 style={{ fontSize: "17px", fontWeight: 600, margin: "0 0 0.5rem" }}>Local engine CLI</h2>
          <pre>{`cd engine
uv sync --extra dev
uv run testafterlife doctor
uv run testafterlife serve --port 8000`}</pre>
        </section>
      </div>
    </div>
  );
}

function WorkspaceShell({ demo }: { demo: DemoInvestigation }) {
  const cls = ({ isActive }: { isActive: boolean }) => `ws-nav-link${isActive ? " active" : ""}`;
  return (
    <div className="ws-shell">
      <div className="ws-topbar">
        <div className="ws-topbar-left">
          <span className="meta-text">Repository:</span>
          <span className="mono" style={{ fontSize: "13px", fontWeight: 500 }}>{demo.repository.name}</span>
        </div>
        <div className="ws-topbar-right">
          <span className="meta-text">Static mode · Synthetic demo</span>
        </div>
      </div>
      <div className="ws-body">
        <aside className="ws-sidebar" aria-label="Workspace navigation">
          <nav className="ws-nav-section">
            <div className="ws-nav-heading">Investigation</div>
            <NavLink to="/overview" className={cls}>Overview</NavLink>
            <NavLink to="/observatory" className={cls}>Observatory</NavLink>
            <NavLink to="/survival" className={cls}>Survival Matrix</NavLink>
            <NavLink to="/graveyard" className={cls}>Test Graveyard</NavLink>
            <NavLink to="/genealogy" className={cls}>Genealogy</NavLink>
            <NavLink to="/assertions" className={cls}>Assertions</NavLink>
          </nav>
          <nav className="ws-nav-section">
            <div className="ws-nav-heading">Experimentation</div>
            <NavLink to="/resurrection" className={cls}>Resurrection Lab</NavLink>
            <NavLink to="/recommendations" className={cls}>Recommendations</NavLink>
          </nav>
          <nav className="ws-nav-section">
            <div className="ws-nav-heading">Workspace</div>
            <NavLink to="/library" className={cls}>Library</NavLink>
            <NavLink to="/ai" className={cls}>AI Assistant</NavLink>
            <NavLink to="/docs" className={cls}>Documentation</NavLink>
            <NavLink to="/settings" className={cls}>Settings</NavLink>
          </nav>
        </aside>
        <main className="ws-main">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export function App() {
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const toggleTheme = useCallback(() => {
    setTheme((prev) => {
      const next = prev === "light" ? "dark" : "light";
      document.documentElement.setAttribute("data-theme", next);
      return next;
    });
  }, []);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "b") {
        const target = event.target as HTMLElement | null;
        if (
          target &&
          (target.tagName === "INPUT" ||
            target.tagName === "TEXTAREA" ||
            target.tagName === "SELECT" ||
            target.isContentEditable)
        ) {
          return;
        }
        event.preventDefault();
        toggleTheme();
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [toggleTheme]);

  const demo = SYNTHETIC_DEMO;

  return (
    <HashRouter>
      <PublicHeader theme={theme} toggleTheme={toggleTheme} />
      <Routes>
        <Route path="/" element={<LandingPage demo={demo} />} />
        <Route path="/about" element={<AboutPage />} />
        <Route path="/contact" element={<ContactPage />} />
        <Route element={<WorkspaceShell demo={demo} />}>
          <Route path="/overview" element={<OverviewPage demo={demo} />} />
          <Route path="/observatory" element={<ObservatoryPage demo={demo} />} />
          <Route path="/survival" element={<SurvivalMatrixPage demo={demo} />} />
          <Route path="/graveyard" element={<GraveyardPage demo={demo} />} />
          <Route path="/genealogy" element={<GenealogyPage demo={demo} />} />
          <Route path="/assertions" element={<AssertionsPage demo={demo} />} />
          <Route path="/resurrection" element={<ResurrectionLabPage demo={demo} />} />
          <Route path="/recommendations" element={<RecommendationsPage demo={demo} />} />
          <Route path="/library" element={<LibraryPage demo={demo} />} />
          <Route path="/ai" element={<AIWorkspacePage demo={demo} />} />
          <Route path="/docs" element={<DocsPage />} />
          <Route path="/settings" element={<SettingsPage theme={theme} toggleTheme={toggleTheme} />} />
        </Route>
        <Route path="*" element={<LandingPage demo={demo} />} />
      </Routes>
    </HashRouter>
  );
}

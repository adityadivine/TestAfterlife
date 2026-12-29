import { useMemo, useState } from "react";
import { HashRouter, NavLink, Route, Routes } from "react-router-dom";
import {
  SYNTHETIC_DEMO,
  type DemoInvestigation,
  type SurvivalCellStatus,
} from "../lib/demoData";

const CELL_LABEL: Record<SurvivalCellStatus, string> = {
  PASS: "PASS",
  ASSERTION_FAILURE: "FAIL",
  TARGET_API_UNAVAILABLE: "API-",
  FIXTURE_FAILURE: "FIX-",
  NOT_EXECUTED: "UNTESTED",
  SKIPPED: "SKIP",
};

function LandingPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <h1>TestAfterlife</h1>
      <p className="muted">Deleted tests still have something to say.</p>
      <div className="grid-2" style={{ marginTop: "1rem" }}>
        <div className="card">
          <div className="stat-label">Active Dataset</div>
          <div className="stat-value" style={{ fontSize: "1.1rem" }}>
            {demo.repository.name}
          </div>
          <p className="muted" style={{ marginBottom: 0 }}>
            {demo.repository.commitsScanned} commits · {demo.repository.scope}
          </p>
        </div>
        <div className="card">
          <div className="stat-label">Deleted Tests Cataloged</div>
          <div className="stat-value">{demo.graveyard.length}</div>
          <p className="muted" style={{ marginBottom: 0 }}>
            Separated from renames &amp; relocations
          </p>
        </div>
      </div>

      <div className="card">
        <h2>What TestAfterlife Investigates</h2>
        <p>
          Conventional testing tools inspect only tests that exist today. TestAfterlife
          reconstructs historical test lineages, compares assertion strength conservatively,
          tracks replacement candidates, and executes historical tests inside approval-gated,
          network-disabled containers (via the local Python engine).
        </p>
        <div className="toolbar">
          <NavLink className="btn btn-primary" to="/survival" style={{ textDecoration: "none" }}>
            Open Survival Matrix
          </NavLink>
          <NavLink className="btn" to="/graveyard" style={{ textDecoration: "none" }}>
            Browse Test Graveyard
          </NavLink>
          <NavLink className="btn" to="/library" style={{ textDecoration: "none" }}>
            Import Investigation JSON
          </NavLink>
        </div>
      </div>

      <div className="card">
        <h2>Local Engine CLI Quick-Start</h2>
        <pre>{`cd engine
uv sync --extra dev
uv run testafterlife doctor`}</pre>
        <p className="muted" style={{ marginBottom: 0 }}>
          Static mode on GitHub Pages never executes external repository code or pretends to run
          containers.
        </p>
      </div>
    </div>
  );
}

function ObservatoryPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <h1>Repository Observatory</h1>
      <p className="muted">Scope, frameworks, and explicit analysis boundaries.</p>
      <div className="grid-2">
        <div className="card">
          <div className="stat-label">Repository</div>
          <div className="stat-value" style={{ fontSize: "1.1rem" }}>
            {demo.repository.name}
          </div>
          <p className="muted">Branch: {demo.repository.defaultBranch}</p>
        </div>
        <div className="card">
          <div className="stat-label">Frameworks</div>
          <div className="stat-value" style={{ fontSize: "1.1rem" }}>
            {demo.repository.frameworks.join(", ")}
          </div>
          <p className="muted">Scope: {demo.repository.scope}</p>
        </div>
      </div>
      <div className="card">
        <h2>Analysis Limitations</h2>
        <ul>
          {demo.limitations.map((item) => (
            <li key={item}>{item}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function GraveyardPage({ demo }: { demo: DemoInvestigation }) {
  const [query, setQuery] = useState("");
  const [framework, setFramework] = useState("all");

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return demo.graveyard.filter((g) => {
      if (framework !== "all" && g.framework !== framework) return false;
      if (!q) return true;
      return (
        g.name.toLowerCase().includes(q) ||
        g.category.toLowerCase().includes(q) ||
        g.commitSubject.toLowerCase().includes(q)
      );
    });
  }, [demo.graveyard, query, framework]);

  return (
    <div>
      <h1>Test Graveyard</h1>
      <p className="muted">Confirmed deleted historical tests with documentary context.</p>
      <div className="toolbar">
        <input
          aria-label="Filter graveyard"
          className="input"
          placeholder="Search test name, category, commit..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <select
          aria-label="Filter by framework"
          className="select"
          value={framework}
          onChange={(e) => setFramework(e.target.value)}
        >
          <option value="all">All frameworks</option>
          <option value="pytest">pytest</option>
          <option value="vitest">vitest</option>
        </select>
      </div>
      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Test</th>
              <th>Framework</th>
              <th>Deletion Context</th>
              <th>Replacement</th>
              <th>Assertions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((item) => (
              <tr key={item.id}>
                <td>
                  <code>{item.name}</code>
                  <div className="muted">
                    {item.introducedCommit} → {item.deletedCommit}
                  </div>
                </td>
                <td>
                  <span className="badge">{item.framework}</span>
                </td>
                <td>
                  <span className="badge">{item.category}</span>
                  <div className="muted">
                    {item.commitSubject || "(no commit message)"} · {item.evidenceClass}
                  </div>
                </td>
                <td>
                  <span className="badge">{item.replacementStatus}</span>
                </td>
                <td>
                  {item.assertions.map((a) => (
                    <div key={a}>
                      <code>{a}</code>
                    </div>
                  ))}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function GenealogyPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <h1>Test Genealogy Explorer</h1>
      <p className="muted">Directed historical lineages preserving ambiguity.</p>
      {demo.lineages.map((lin) => (
        <div key={lin.id} className="card">
          <h2>
            {lin.name} <span className="badge">{lin.status}</span>
          </h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>From</th>
                  <th>Relation</th>
                  <th>To</th>
                  <th>Signals</th>
                  <th>Ambiguous</th>
                </tr>
              </thead>
              <tbody>
                {lin.edges.map((e, i) => (
                  <tr key={i}>
                    <td>
                      <code>{e.from}</code>
                    </td>
                    <td>
                      <span className="badge">{e.relation}</span>
                    </td>
                    <td>
                      <code>{e.to}</code>
                    </td>
                    <td>{e.signals.join(", ")}</td>
                    <td>{e.ambiguous ? "Yes (preserved)" : "No"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </div>
  );
}

function AssertionsPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <h1>Assertion Archaeology</h1>
      <p className="muted">
        Conservative predicate comparisons within supported deterministic domains.
      </p>
      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Test</th>
              <th>Before</th>
              <th>After</th>
              <th>Classification</th>
              <th>Rationale</th>
            </tr>
          </thead>
          <tbody>
            {demo.assertions.map((a) => (
              <tr key={a.id}>
                <td>
                  <code>{a.testName}</code>
                  <div className="muted">{a.revisionRange}</div>
                </td>
                <td>
                  <code>{a.before}</code>
                </td>
                <td>
                  <code>{a.after}</code>
                </td>
                <td>
                  <span className="badge">{a.classification}</span>
                  <div className="muted">{a.domain}</div>
                </td>
                <td>{a.rationale}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function SurvivalMatrixPage({ demo }: { demo: DemoInvestigation }) {
  const [selected, setSelected] = useState<{
    testName: string;
    rev: string;
    status: SurvivalCellStatus;
  } | null>(null);

  return (
    <div>
      <h1>Behavioural Survival Matrix</h1>
      <p className="muted">
        Observed execution outcomes across sampled revisions. Untested cells are never
        interpolated.
      </p>
      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Historical Test</th>
              {demo.revisions.map((rev) => (
                <th key={rev}>{rev}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {demo.survivalRows.map((row) => (
              <tr key={row.lineageId}>
                <td>
                  <strong>{row.testName}</strong>
                </td>
                {demo.revisions.map((rev) => {
                  const status = row.cells[rev] ?? "NOT_EXECUTED";
                  return (
                    <td key={rev}>
                      <button
                        type="button"
                        className={`cell-btn cell-${status}`}
                        onClick={() => setSelected({ testName: row.testName, rev, status })}
                      >
                        {CELL_LABEL[status]}
                      </button>
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {selected && (
        <div className="card">
          <h2>Cell Evidence Inspection</h2>
          <p>
            <strong>{selected.testName}</strong> at revision <code>{selected.rev}</code>:{" "}
            <span className="badge">{selected.status}</span>
          </p>
          <p className="muted" style={{ marginBottom: 0 }}>
            An assertion failure is an observed mismatch requiring investigation, not automatic
            proof of a regression. Sampled observations do not imply intermediate revisions were
            tested.
          </p>
        </div>
      )}
    </div>
  );
}

function LibraryPage({
  demo,
  onImportError,
  importMessage,
  setImportMessage,
}: {
  demo: DemoInvestigation;
  onImportError: (msg: string) => void;
  importMessage: string;
  setImportMessage: (msg: string) => void;
}) {
  const handleFile = async (file: File | undefined) => {
    if (!file) return;
    try {
      const text = await file.text();
      const parsed = JSON.parse(text) as { schema_version?: string; title?: string };
      if (parsed.schema_version !== "v1") {
        onImportError("Rejected: unsupported or missing schema_version (expected 'v1').");
        return;
      }
      setImportMessage(`Validated v1 investigation artifact: ${parsed.title ?? file.name}`);
    } catch {
      onImportError("Rejected: invalid JSON investigation artifact.");
    }
  };

  const handleExport = () => {
    const blob = new Blob([JSON.stringify({ schema_version: "v1", ...demo }, null, 2)], {
      type: "application/json",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${demo.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      <h1>Investigation Library</h1>
      <p className="muted">Export or validate portable versioned (v1) investigation artifacts.</p>
      <div className="card">
        <h2>{demo.title}</h2>
        <div className="toolbar">
          <button type="button" className="btn btn-primary" onClick={handleExport}>
            Export Demo JSON (v1)
          </button>
          <label className="btn">
            Validate Import JSON
            <input
              type="file"
              accept="application/json"
              style={{ display: "none" }}
              onChange={(e) => void handleFile(e.target.files?.[0])}
            />
          </label>
        </div>
        {importMessage && <p className="muted">{importMessage}</p>}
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
      <h1>Resurrection Laboratory</h1>
      <p className="muted">
        Plan controlled historical test transplantation. Execution requires the local engine and
        explicit human approval of an immutable SHA-256 plan digest.
      </p>
      <div className="card">
        <div className="toolbar">
          <select
            aria-label="Select historical test"
            className="select"
            value={selectedId}
            onChange={(e) => setSelectedId(e.target.value)}
          >
            {demo.graveyard.map((g) => (
              <option key={g.id} value={g.id}>
                {g.name}
              </option>
            ))}
          </select>
          <select
            aria-label="Select target revision"
            className="select"
            value={targetRev}
            onChange={(e) => setTargetRev(e.target.value)}
          >
            {demo.revisions.map((r) => (
              <option key={r} value={r}>
                Target: {r}
              </option>
            ))}
          </select>
          <select
            aria-label="Transplantation mode"
            className="select"
            value={mode}
            onChange={(e) => setMode(e.target.value as "exact" | "mechanical" | "assisted")}
          >
            <option value="exact">Exact (unmodified assertions)</option>
            <option value="mechanical">Mechanical (import path map)</option>
            <option value="assisted">Assisted (requires diff approval)</option>
          </select>
        </div>
        {test && (
          <div>
            <p>
              <strong>Selected:</strong> <code>{test.name}</code> ({test.framework})
            </p>
            <p className="muted">
              Source commit: <code>{test.introducedCommit}</code> → Target:{" "}
              <code>{targetRev}</code> · Mode: <span className="badge">{mode}</span>
            </p>
            <pre>{`# Static Mode Preview — no container executed in browser
# Network policy: none | User: 65534:65534 | Cap drop: ALL | Read-only rootfs
${test.assertions.join("\n")}`}</pre>
          </div>
        )}
      </div>
    </div>
  );
}

function RecommendationsPage({ demo }: { demo: DemoInvestigation }) {
  const recs = [
    {
      name: demo.graveyard[0].name,
      cls: "INVESTIGATE_BEHAVIOURAL_CHANGE",
      pos: ["historical_baseline_verified", "no_replacement_candidate_found", "observed_behavioural_mismatch"],
      neg: [],
    },
    {
      name: demo.graveyard[1].name,
      cls: "LIKELY_OBSOLETE_WITH_EVIDENCE",
      pos: [],
      neg: ["documented_feature_removed"],
    },
    {
      name: demo.graveyard[2].name,
      cls: "RESTORATION_CANDIDATE",
      pos: ["historical_baseline_verified", "adds_measured_coverage"],
      neg: ["historically_flaky"],
    },
  ];
  const downloadPatch = (name: string) => {
    const content = `# TestAfterlife Proposed Restoration Patch (DO NOT AUTO-APPLY)\n# Test: ${name}\n`;
    const blob = new Blob([content], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "restoration-proposal.patch";
    a.click();
    URL.revokeObjectURL(url);
  };
  return (
    <div>
      <h1>Restoration Recommendations</h1>
      <p className="muted">
        Transparent rule-based signals. Proposed patches never auto-modify external repositories.
      </p>
      <div className="card table-wrap">
        <table>
          <thead>
            <tr>
              <th>Test</th>
              <th>Classification</th>
              <th>Positive Signals</th>
              <th>Negative Signals</th>
              <th>Export</th>
            </tr>
          </thead>
          <tbody>
            {recs.map((r) => (
              <tr key={r.name}>
                <td>
                  <code>{r.name}</code>
                </td>
                <td>
                  <span className="badge">{r.cls}</span>
                </td>
                <td>{r.pos.join(", ") || "—"}</td>
                <td>{r.neg.join(", ") || "—"}</td>
                <td>
                  <button
                    type="button"
                    className="btn"
                    onClick={() => downloadPatch(r.name)}
                  >
                    Export Patch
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

function AIWorkspacePage({ demo }: { demo: DemoInvestigation }) {
  const [cutoff, setCutoff] = useState("2026-12-31");
  const [question, setQuestion] = useState("");
  const [preview, setPreview] = useState<string | null>(null);

  const runPreview = (q: string) => {
    setQuestion(q);
    setPreview(
      `Local Ollama engine is not connected in Static Mode. ` +
        `In Connected Mode this query runs through the bounded workflow ` +
        `(scope: ${demo.repository.name}, historical cutoff: ${cutoff}) ` +
        `with strict citation validation and PAUSED_FOR_APPROVAL gating before any execution.`,
    );
  };

  return (
    <div>
      <h1>AI Investigation Assistant (Optional)</h1>
      <p className="muted">
        Evidence-grounded local AI workspace powered by Ollama, hybrid RAG (SQLite FTS5 + vector
        RRF), strict citation validation, and bounded workflows. Deterministic features never require
        AI.
      </p>
      <div className="card">
        <div className="mode-banner" style={{ marginBottom: "0.75rem" }}>
          <div>
            <strong>Status:</strong> Local Ollama unavailable in Static Mode
          </div>
          <span className="badge">No Cloud Fallback</span>
        </div>
        <div className="toolbar">
          <label className="muted" style={{ display: "flex", alignItems: "center", gap: "0.4rem" }}>
            Historical cutoff
            <input
              aria-label="Historical cutoff date"
              className="input"
              type="date"
              value={cutoff}
              onChange={(e) => setCutoff(e.target.value)}
            />
          </label>
        </div>
        <div className="toolbar">
          <button
            type="button"
            className="btn"
            onClick={() => runPreview("Why was test_session_expiration deleted?")}
          >
            Explain deletion
          </button>
          <button
            type="button"
            className="btn"
            onClick={() => runPreview("Explain the status_code == 201 -> < 400 assertion change")}
          >
            Investigate assertion change
          </button>
          <button
            type="button"
            className="btn"
            onClick={() => runPreview("Resurrect and execute test_session_expiration")}
          >
            Propose experiment (approval-gated)
          </button>
        </div>
        <div className="toolbar">
          <input
            aria-label="AI investigation question"
            className="input"
            style={{ flex: 1, minWidth: "220px" }}
            placeholder="Ask an evidence-grounded question..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => runPreview(question || "Summarize deleted tests")}
          >
            Preview Workflow
          </button>
        </div>
        {preview && (
          <div className="card" style={{ marginBottom: 0 }}>
            <h2>Workflow Preview</h2>
            <p className="muted" style={{ marginBottom: 0 }}>
              {preview}
            </p>
          </div>
        )}
      </div>
      <div className="card">
        <h2>Offline Local Setup (Optional)</h2>
        <pre>{`ollama serve
ollama list
# Install optional Python AI dependencies only when desired:
cd engine && uv sync --extra ai`}</pre>
      </div>
    </div>
  );
}

function SettingsPage() {
  return (
    <div>
      <h1>Settings &amp; Capabilities</h1>
      <p className="muted">
        TestAfterlife operates local-first with zero mandatory recurring paid infrastructure.
      </p>
      <div className="card">
        <h2>Connected Engine (Optional)</h2>
        <p className="muted">
          Loopback-only FastAPI server binding to <code>127.0.0.1</code> with ephemeral Bearer
          token auth. Session tokens are never stored in browser storage.
        </p>
        <pre>{`cd engine\nuv run testafterlife doctor`}</pre>
      </div>
      <div className="card">
        <h2>Optional Local AI</h2>
        <p className="muted">
          Deterministic analysis requires no AI. Optional Ollama / hybrid RAG / LangChain /
          LangGraph modules are planned for milestones M18–M22.
        </p>
      </div>
    </div>
  );
}

export function App() {
  const [importMessage, setImportMessage] = useState("");
  const demo = SYNTHETIC_DEMO;

  return (
    <HashRouter>
      <div className="layout">
        <aside className="sidebar" aria-label="Primary navigation">
          <div>
            <div className="brand">TestAfterlife</div>
            <div className="brand-sub">Historical Test Laboratory</div>
          </div>
          <nav>
            <ul className="nav-list">
              <li>
                <NavLink to="/" end className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Overview
                </NavLink>
              </li>
              <li>
                <NavLink to="/observatory" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Observatory
                </NavLink>
              </li>
              <li>
                <NavLink to="/graveyard" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Test Graveyard
                </NavLink>
              </li>
              <li>
                <NavLink to="/genealogy" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Genealogy
                </NavLink>
              </li>
              <li>
                <NavLink to="/assertions" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Assertions
                </NavLink>
              </li>
              <li>
                <NavLink to="/survival" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Survival Matrix
                </NavLink>
              </li>
              <li>
                <NavLink to="/resurrection" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Resurrection Lab
                </NavLink>
              </li>
              <li>
                <NavLink to="/recommendations" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Recommendations
                </NavLink>
              </li>
              <li>
                <NavLink to="/library" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Library
                </NavLink>
              </li>
              <li>
                <NavLink to="/ai" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  AI Assistant
                </NavLink>
              </li>
              <li>
                <NavLink to="/settings" className={({ isActive }) => `nav-link${isActive ? " active" : ""}`}>
                  Settings
                </NavLink>
              </li>
            </ul>
          </nav>
          <div className="muted" style={{ marginTop: "auto", fontSize: "0.76rem" }}>
            Aditya Raj · MIT License
            <br />
            <a
              href="https://github.com/adityadivine/TestAfterlife"
              target="_blank"
              rel="noreferrer"
              style={{ color: "inherit" }}
            >
              GitHub Repository
            </a>
          </div>
        </aside>

        <main className="main">
          <div className="mode-banner">
            <div>
              <strong>Static Mode</strong> — running locally in browser without a connected engine.
            </div>
            <span className="badge badge-synthetic">Synthetic Demo Data</span>
          </div>

          <Routes>
            <Route path="/" element={<LandingPage demo={demo} />} />
            <Route path="/observatory" element={<ObservatoryPage demo={demo} />} />
            <Route path="/graveyard" element={<GraveyardPage demo={demo} />} />
            <Route path="/genealogy" element={<GenealogyPage demo={demo} />} />
            <Route path="/assertions" element={<AssertionsPage demo={demo} />} />
            <Route path="/survival" element={<SurvivalMatrixPage demo={demo} />} />
            <Route path="/resurrection" element={<ResurrectionLabPage demo={demo} />} />
            <Route path="/recommendations" element={<RecommendationsPage demo={demo} />} />
            <Route path="/ai" element={<AIWorkspacePage demo={demo} />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route
              path="/library"
              element={
                <LibraryPage
                  demo={demo}
                  importMessage={importMessage}
                  setImportMessage={setImportMessage}
                  onImportError={setImportMessage}
                />
              }
            />
          </Routes>
        </main>
      </div>
    </HashRouter>
  );
}

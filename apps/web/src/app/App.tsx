import { useMemo, useState } from "react";
import { HashRouter, NavLink, Outlet, Route, Routes } from "react-router-dom";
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
    label: "Assert fail",
    symbol: "✕",
    summary: "Observed mismatch against the historical assertion; requires investigation before calling it a regression.",
  },
  TARGET_API_UNAVAILABLE: {
    label: "API removed",
    symbol: "⊘",
    summary: "Target revision no longer exposes the historical symbol or API. Not a behavioural failure.",
  },
  FIXTURE_FAILURE: {
    label: "Fixture error",
    symbol: "△",
    summary: "Supporting historical fixture was unavailable or incompatible in the target revision.",
  },
  NOT_EXECUTED: {
    label: "Untested",
    symbol: "·",
    summary: "Revision was not executed. Never interpolated from neighboring revisions.",
  },
  SKIPPED: {
    label: "Skipped",
    symbol: "–",
    summary: "Execution skipped due to explicit marker or conditional exclusion.",
  },
};

function LandingPage({ demo }: { demo: DemoInvestigation }) {
  const sampleRow = demo.survivalRows[0];
  return (
    <div className="landing-shell">
      <header className="landing-nav">
        <NavLink to="/" className="brand-link" style={{ padding: 0 }}>
          <BrandMark size={28} />
          <div>
            <div className="brand-name">TestAfterlife</div>
          </div>
        </NavLink>
        <div className="toolbar" style={{ margin: 0 }}>
          <NavLink to="/docs" className="btn">
            Docs
          </NavLink>
          <a
            href="https://github.com/adityadivine/TestAfterlife"
            target="_blank"
            rel="noreferrer"
            className="btn"
          >
            GitHub
          </a>
          <NavLink to="/survival" className="btn btn-primary">
            Open Workspace
          </NavLink>
        </div>
      </header>

      <main className="landing-inner">
        <section className="hero-grid">
          <div>
            <span className="badge badge-amber">Open-Source Software Archaeology</span>
            <h1 className="hero-title">Deleted tests still have something to say.</h1>
            <p className="hero-lead">
              Recover forgotten test intent, trace how assertions weakened or evolved across Git
              history, and execute historical tests inside approval-gated, network-disabled
              containers to see what your suite stopped protecting.
            </p>
            <div className="toolbar">
              <NavLink to="/overview" className="btn btn-primary">
                Explore Demo Investigation
              </NavLink>
              <NavLink to="/survival" className="btn">
                Open Survival Matrix
              </NavLink>
              <NavLink to="/library" className="btn">
                Import Investigation JSON
              </NavLink>
            </div>
          </div>

          <div className="panel" aria-label="Interactive historical test preview">
            <div className="kpi-label" style={{ marginBottom: "0.4rem" }}>
              Illustrative Historical Trace · Synthetic Demo
            </div>
            <div className="mono" style={{ fontSize: "13.5px", fontWeight: 600, marginBottom: "1rem" }}>
              {sampleRow.testName}
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "0.5rem" }}>
              {demo.revisions.map((rev) => {
                const st = sampleRow.cells[rev] ?? "NOT_EXECUTED";
                const m = STATUS_META[st];
                return (
                  <div
                    key={rev}
                    className={`st-${st}`}
                    style={{
                      border: "1px solid",
                      borderRadius: "8px",
                      padding: "0.7rem 0.5rem",
                      textAlign: "center",
                    }}
                  >
                    <div className="mono" style={{ fontSize: "12px", opacity: 0.85 }}>
                      {rev}
                    </div>
                    <div style={{ fontSize: "18px", margin: "0.2rem 0" }}>{m.symbol}</div>
                    <div style={{ fontSize: "12px", fontWeight: 600 }}>{m.label}</div>
                  </div>
                );
              })}
            </div>
            <p className="muted" style={{ fontSize: "13px", margin: "1rem 0 0" }}>
              Distinguishes observed assertion failures from removed APIs, missing fixtures, and
              untested revisions. Zero code is executed in Static Mode.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}

function OverviewPage({ demo }: { demo: DemoInvestigation }) {
  const totalCells = demo.survivalRows.length * demo.revisions.length;
  const testedCells = demo.survivalRows.reduce(
    (acc, r) => acc + demo.revisions.filter((rev) => r.cells[rev] !== "NOT_EXECUTED").length,
    0,
  );
  const failingCells = demo.survivalRows.reduce(
    (acc, r) => acc + demo.revisions.filter((rev) => r.cells[rev] === "ASSERTION_FAILURE").length,
    0,
  );

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Investigation Overview</h1>
          <p className="page-subtitle">
            Summary of historical test coverage, deleted expectations, assertion changes, and
            observed behavioural transitions for <code className="mono">{demo.repository.name}</code>.
          </p>
        </div>
        <NavLink to="/survival" className="btn btn-primary">
          Inspect Survival Matrix
        </NavLink>
      </div>

      <div className="kpi-grid">
        <div className="panel">
          <div className="kpi-label">Commits Scanned</div>
          <div className="kpi-value">{demo.repository.commitsScanned}</div>
          <div className="kpi-note">{demo.repository.scope}</div>
        </div>
        <div className="panel">
          <div className="kpi-label">Deleted Tests</div>
          <div className="kpi-value">{demo.graveyard.length}</div>
          <div className="kpi-note">Separated from renames &amp; moves</div>
        </div>
        <div className="panel">
          <div className="kpi-label">Assertion Changes</div>
          <div className="kpi-value">{demo.assertions.length}</div>
          <div className="kpi-note">Conservative domain analysis</div>
        </div>
        <div className="panel">
          <div className="kpi-label">Matrix Observations</div>
          <div className="kpi-value">
            {testedCells}/{totalCells}
          </div>
          <div className="kpi-note">{failingCells} observed assertion mismatches</div>
        </div>
      </div>

      <div className="split-layout">
        <div className="panel">
          <h2 className="section-title">Sampled Behavioural Survival Summary</h2>
          <p className="muted" style={{ fontSize: "13.5px", marginTop: 0 }}>
            Snapshot across {demo.revisions.join(", ")}. Untested revisions are preserved explicitly.
          </p>
          <div style={{ display: "grid", gap: "0.7rem" }}>
            {demo.survivalRows.map((row) => (
              <div
                key={row.lineageId}
                style={{
                  display: "grid",
                  gridTemplateColumns: "190px 1fr",
                  gap: "0.75rem",
                  alignItems: "center",
                }}
              >
                <div style={{ fontSize: "13.5px", fontWeight: 500 }}>{row.testName}</div>
                <div style={{ display: "grid", gridTemplateColumns: `repeat(${demo.revisions.length}, 1fr)`, gap: "0.35rem" }}>
                  {demo.revisions.map((rev) => {
                    const st = row.cells[rev] ?? "NOT_EXECUTED";
                    const m = STATUS_META[st];
                    return (
                      <div
                        key={rev}
                        className={`st-${st}`}
                        title={`${rev}: ${m.label}`}
                        style={{
                          border: "1px solid",
                          borderRadius: "5px",
                          padding: "0.28rem 0.4rem",
                          fontSize: "12px",
                          fontWeight: 600,
                          textAlign: "center",
                        }}
                      >
                        {m.symbol} {m.label}
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="panel">
          <h2 className="section-title">Next Investigation Steps</h2>
          <div style={{ display: "grid", gap: "0.65rem" }}>
            <NavLink to="/graveyard" className="btn" style={{ justifyContent: "flex-start" }}>
              Review {demo.graveyard.length} deleted historical tests
            </NavLink>
            <NavLink to="/genealogy" className="btn" style={{ justifyContent: "flex-start" }}>
              Inspect lineage splits &amp; ambiguity
            </NavLink>
            <NavLink to="/assertions" className="btn" style={{ justifyContent: "flex-start" }}>
              Compare weakened assertions
            </NavLink>
            <NavLink to="/recommendations" className="btn" style={{ justifyContent: "flex-start" }}>
              Export restoration patch proposals
            </NavLink>
          </div>
        </div>
      </div>
    </div>
  );
}

function ObservatoryPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Repository Observatory</h1>
          <p className="page-subtitle">
            History traversal scope, detected test frameworks, and explicit analysis limitations.
          </p>
        </div>
      </div>
      <div className="kpi-grid">
        <div className="panel">
          <div className="kpi-label">Repository</div>
          <div className="kpi-value mono" style={{ fontSize: "18px" }}>
            {demo.repository.name}
          </div>
          <div className="kpi-note">Default branch: {demo.repository.defaultBranch}</div>
        </div>
        <div className="panel">
          <div className="kpi-label">Frameworks Detected</div>
          <div className="kpi-value mono" style={{ fontSize: "18px" }}>
            {demo.repository.frameworks.join(", ")}
          </div>
          <div className="kpi-note">Syntax-aware static discovery</div>
        </div>
      </div>
      <div className="panel">
        <h2 className="section-title">Explicit Analysis Limitations</h2>
        <ul style={{ margin: 0, paddingLeft: "1.25rem", color: "var(--text-secondary)" }}>
          {demo.limitations.map((item) => (
            <li key={item} style={{ marginBottom: "0.4rem" }}>
              {item}
            </li>
          ))}
        </ul>
      </div>
    </div>
  );
}

function SurvivalMatrixPage({ demo }: { demo: DemoInvestigation }) {
  const [query, setQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<string>("all");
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
      if (statusFilter !== "all") {
        return demo.revisions.some((rev) => r.cells[rev] === statusFilter);
      }
      return true;
    });
  }, [demo.revisions, demo.survivalRows, query, statusFilter]);

  const meta = STATUS_META[selected.status];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Behavioural Survival Matrix</h1>
          <p className="page-subtitle">
            Observed outcomes of historical tests across sampled revisions. Click any cell to
            inspect classification rationale and evidence boundaries.
          </p>
        </div>
      </div>

      <div className="toolbar">
        <input
          aria-label="Search matrix tests"
          className="input"
          style={{ minWidth: "240px" }}
          placeholder="Search historical tests..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <select
          aria-label="Filter by outcome"
          className="select"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="all">All outcomes</option>
          <option value="PASS">Pass</option>
          <option value="ASSERTION_FAILURE">Assertion failure</option>
          <option value="TARGET_API_UNAVAILABLE">API removed</option>
          <option value="FIXTURE_FAILURE">Fixture error</option>
          <option value="NOT_EXECUTED">Untested</option>
        </select>
        <div style={{ display: "flex", flexWrap: "wrap", gap: "0.45rem", marginLeft: "auto" }}>
          {(["PASS", "ASSERTION_FAILURE", "TARGET_API_UNAVAILABLE", "FIXTURE_FAILURE", "NOT_EXECUTED"] as SurvivalCellStatus[]).map(
            (st) => (
              <span key={st} className={`badge st-${st}`}>
                {STATUS_META[st].symbol} {STATUS_META[st].label}
              </span>
            ),
          )}
        </div>
      </div>

      <div className="split-layout">
        <div className="table-wrap">
          <table className="matrix-table">
            <thead>
              <tr>
                <th className="matrix-sticky">Historical Test</th>
                {demo.revisions.map((rev) => (
                  <th key={rev} className="mono" style={{ textAlign: "center" }}>
                    {rev}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.lineageId}>
                  <td className="matrix-sticky">
                    <div style={{ fontWeight: 600 }}>{row.testName}</div>
                    <div className="mono muted" style={{ fontSize: "11.5px" }}>
                      {row.lineageId}
                    </div>
                  </td>
                  {demo.revisions.map((rev) => {
                    const status = row.cells[rev] ?? "NOT_EXECUTED";
                    const m = STATUS_META[status];
                    const isSel =
                      selected.lineageId === row.lineageId && selected.rev === rev;
                    return (
                      <td key={rev}>
                        <button
                          type="button"
                          aria-label={`${row.testName} at ${rev}: ${m.label}`}
                          className={`matrix-cell-btn st-${status}${isSel ? " selected" : ""}`}
                          onClick={() =>
                            setSelected({
                              lineageId: row.lineageId,
                              testName: row.testName,
                              rev,
                              status,
                            })
                          }
                        >
                          <span aria-hidden="true">{m.symbol}</span>
                          <span>{m.label}</span>
                        </button>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <aside className="panel" aria-label="Cell Evidence Inspector">
          <div className="kpi-label">Evidence Inspector</div>
          <h2 className="section-title" style={{ marginTop: "0.25rem" }}>
            {selected.testName}
          </h2>
          <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap", marginBottom: "1rem" }}>
            <span className="badge mono">Revision: {selected.rev}</span>
            <span className={`badge st-${selected.status}`}>
              {meta.symbol} {meta.label}
            </span>
          </div>
          <p style={{ fontSize: "14px", color: "var(--text-secondary)", marginTop: 0 }}>
            {meta.summary}
          </p>
          <div style={{ borderTop: "1px solid var(--border)", paddingTop: "0.9rem", fontSize: "13px" }}>
            <div className="muted" style={{ marginBottom: "0.3rem" }}>
              Lineage ID: <code className="mono">{selected.lineageId}</code>
            </div>
            <div className="muted" style={{ marginBottom: "0.3rem" }}>
              Provenance: <span className="badge badge-amber">Synthetic Demo</span>
            </div>
            <div className="muted">
              Interpolation: <strong>Disabled</strong> (sampled revisions only)
            </div>
          </div>
        </aside>
      </div>
    </div>
  );
}

function GraveyardPage({ demo }: { demo: DemoInvestigation }) {
  const [query, setQuery] = useState("");
  const [framework, setFramework] = useState("all");
  const [selectedId, setSelectedId] = useState(demo.graveyard[0]?.id ?? "");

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

  const active = filtered.find((g) => g.id === selectedId) ?? filtered[0] ?? null;

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Test Graveyard</h1>
          <p className="page-subtitle">
            Searchable catalogue of confirmed deleted historical tests, separated from renames and
            relocations.
          </p>
        </div>
      </div>

      <div className="toolbar">
        <input
          aria-label="Filter graveyard"
          className="input"
          style={{ minWidth: "260px" }}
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

      <div className="split-layout">
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Historical Test</th>
                <th>Framework</th>
                <th>Deletion Category</th>
                <th>Replacement</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((item) => (
                <tr
                  key={item.id}
                  className={`row-selectable${active?.id === item.id ? " row-selected" : ""}`}
                  onClick={() => setSelectedId(item.id)}
                >
                  <td>
                    <div className="mono" style={{ fontSize: "13px", fontWeight: 600 }}>
                      {item.name}
                    </div>
                    <div className="muted mono" style={{ fontSize: "12px" }}>
                      {item.introducedCommit} → {item.deletedCommit}
                    </div>
                  </td>
                  <td>
                    <span className="badge mono">{item.framework}</span>
                  </td>
                  <td>
                    <span className="badge">{item.category}</span>
                  </td>
                  <td>
                    <span className="badge">{item.replacementStatus}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {active && (
          <aside className="panel">
            <div className="kpi-label">Deleted Test Inspector</div>
            <h2 className="section-title mono" style={{ fontSize: "14.5px", marginTop: "0.35rem", wordBreak: "break-word" }}>
              {active.name}
            </h2>
            <p className="muted" style={{ fontSize: "13.5px" }}>
              Commit: <code className="mono">{active.deletedCommit}</code> —{" "}
              {active.commitSubject || "(no commit message)"}
            </p>
            <div className="kpi-label" style={{ marginTop: "1rem" }}>
              Historical Assertions
            </div>
            <pre>{active.assertions.join("\n")}</pre>
            <p className="muted" style={{ fontSize: "12.5px", marginBottom: 0 }}>
              Evidence class: <span className="badge">{active.evidenceClass}</span>
            </p>
          </aside>
        )}
      </div>
    </div>
  );
}

function LineageSvgGraph({ lineage }: { lineage: DemoInvestigation["lineages"][number] }) {
  const nodes = Array.from(new Set(lineage.edges.flatMap((e) => [e.from, e.to])));
  const width = 760;
  const colGap = nodes.length > 1 ? Math.max(190, Math.floor((width - 140) / Math.max(nodes.length - 1, 1))) : 0;
  const height = lineage.edges.length > 1 ? 156 : 112;
  const pos: Record<string, { x: number; y: number }> = {};
  nodes.forEach((id, i) => {
    const isSplit = nodes.length >= 3 && i >= 1;
    pos[id] = {
      x: 70 + (isSplit && i === 2 ? colGap : i * colGap),
      y: isSplit ? (i === 1 ? 44 : 112) : height / 2,
    };
  });

  return (
    <div style={{ overflowX: "auto", marginBottom: "1rem" }}>
      <svg
        role="img"
        aria-label={`Lineage diagram for ${lineage.name}`}
        viewBox={`0 0 ${Math.max(width, 200 + nodes.length * 160)} ${height}`}
        style={{ width: "100%", maxWidth: "820px", height: `${height}px`, display: "block" }}
      >
        {lineage.edges.map((e, i) => {
          const a = pos[e.from];
          const b = pos[e.to];
          if (!a || !b) return null;
          return (
            <g key={i}>
              <line
                x1={a.x + 10}
                y1={a.y}
                x2={b.x - 10}
                y2={b.y}
                stroke={e.ambiguous ? "var(--accent)" : "var(--pass-fg)"}
                strokeWidth="2"
                strokeDasharray={e.ambiguous ? "5 4" : undefined}
              />
              <text
                x={(a.x + b.x) / 2}
                y={(a.y + b.y) / 2 - 8}
                textAnchor="middle"
                fill="var(--muted)"
                fontSize="11.5"
                fontFamily="var(--mono)"
              >
                {e.relation}
              </text>
            </g>
          );
        })}
        {nodes.map((id) => {
          const p = pos[id];
          return (
            <g key={id}>
              <circle
                cx={p.x}
                cy={p.y}
                r="8"
                fill="var(--surface)"
                stroke={lineage.status === "ambiguous" ? "var(--accent)" : "var(--pass-fg)"}
                strokeWidth="2.5"
              />
              <text
                x={p.x}
                y={p.y + 24}
                textAnchor="middle"
                fill="var(--text)"
                fontSize="12"
                fontFamily="var(--mono)"
              >
                {id}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

function GenealogyPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Test Genealogy Explorer</h1>
          <p className="page-subtitle">
            Directed historical lineages across renames, splits, and ambiguous candidates. Solid
            green edges indicate deterministic matches; dashed amber edges preserve ambiguity.
          </p>
        </div>
      </div>
      <div style={{ display: "grid", gap: "1.25rem" }}>
        {demo.lineages.map((lin) => (
          <div key={lin.id} className="panel">
            <div style={{ display: "flex", alignItems: "center", gap: "0.75rem", marginBottom: "1rem" }}>
              <h2 className="section-title mono" style={{ margin: 0 }}>
                {lin.name}
              </h2>
              <span className={`badge${lin.status === "ambiguous" ? " badge-amber" : ""}`}>
                {lin.status}
              </span>
            </div>
            <LineageSvgGraph lineage={lin} />
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>From Version</th>
                    <th>Relation</th>
                    <th>To Version</th>
                    <th>Signals</th>
                    <th>Ambiguity</th>
                  </tr>
                </thead>
                <tbody>
                  {lin.edges.map((e, i) => (
                    <tr key={i}>
                      <td className="mono">{e.from}</td>
                      <td>
                        <span className={`badge${e.ambiguous ? " badge-amber" : ""}`}>
                          {e.relation}
                        </span>
                      </td>
                      <td className="mono">{e.to}</td>
                      <td>{e.signals.join(", ")}</td>
                      <td>{e.ambiguous ? "Preserved (uncertain)" : "Confirmed"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function AssertionsPage({ demo }: { demo: DemoInvestigation }) {
  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Assertion Archaeology</h1>
          <p className="page-subtitle">
            Side-by-side historical assertion comparisons within supported conservative domains.
          </p>
        </div>
      </div>
      <div style={{ display: "grid", gap: "1rem" }}>
        {demo.assertions.map((a) => (
          <div key={a.id} className="panel">
            <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.5rem" }}>
              <div>
                <div className="mono" style={{ fontSize: "14px", fontWeight: 600 }}>
                  {a.testName}
                </div>
                <div className="muted mono" style={{ fontSize: "12px" }}>
                  {a.revisionRange} · domain: {a.domain}
                </div>
              </div>
              <span className="badge badge-amber">{a.classification}</span>
            </div>
            <div className="diff-grid">
              <div className="diff-box diff-before">- {a.before}</div>
              <div className="diff-box diff-after">+ {a.after}</div>
            </div>
            <p className="muted" style={{ fontSize: "13.5px", margin: 0 }}>
              {a.rationale}
            </p>
          </div>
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
      <div className="page-header">
        <div>
          <h1 className="page-title">Resurrection Laboratory</h1>
          <p className="page-subtitle">
            Controlled transplantation planning. Execution requires the connected local engine and
            explicit human approval of an immutable SHA-256 plan digest.
          </p>
        </div>
      </div>
      <div className="panel">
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
          <pre>{`# Static Mode Plan Preview — zero container executed in browser
# Isolation: --network=none --cap-drop=ALL --user=65534:65534 --read-only
# Source: ${test.introducedCommit} -> Target: ${targetRev} | Mode: ${mode}
${test.assertions.join("\n")}`}</pre>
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
      <div className="page-header">
        <div>
          <h1 className="page-title">Restoration Recommendations</h1>
          <p className="page-subtitle">
            Rule-based recommendations with inspectable signals. Patches never auto-modify external
            repositories.
          </p>
        </div>
      </div>
      <div className="table-wrap">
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
                <td className="mono">{r.name}</td>
                <td>
                  <span className="badge">{r.cls}</span>
                </td>
                <td>{r.pos.join(", ") || "—"}</td>
                <td>{r.neg.join(", ") || "—"}</td>
                <td>
                  <button type="button" className="btn" onClick={() => downloadPatch(r.name)}>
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
      <div className="page-header">
        <div>
          <h1 className="page-title">Investigation Library</h1>
          <p className="page-subtitle">
            Export or validate portable versioned (v1) investigation artifacts.
          </p>
        </div>
      </div>
      <div className="panel">
        <h2 className="section-title">{demo.title}</h2>
        <div className="toolbar" style={{ marginBottom: msg ? "0.75rem" : 0 }}>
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
        {msg && <p className="muted" style={{ margin: 0 }}>{msg}</p>}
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
      `Local Ollama unavailable in Static Mode. In Connected Mode this runs through the bounded ` +
        `workflow (scope: ${demo.repository.name}, cutoff: ${cutoff}) with strict citation validation ` +
        `and PAUSED_FOR_APPROVAL gating.`,
    );
  };
  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">AI Investigation Assistant (Optional)</h1>
          <p className="page-subtitle">
            Evidence-grounded local AI assistant. Deterministic features never require AI or paid
            APIs.
          </p>
        </div>
        <span className="badge">No Cloud Fallback</span>
      </div>
      <div className="panel">
        <div className="toolbar">
          <label className="muted" style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
            Historical cutoff
            <input
              aria-label="Historical cutoff date"
              className="input"
              type="date"
              value={cutoff}
              onChange={(e) => setCutoff(e.target.value)}
            />
          </label>
          <button type="button" className="btn" onClick={() => runPreview("Why was test_session_expiration deleted?")}>
            Explain deletion
          </button>
          <button type="button" className="btn" onClick={() => runPreview("Compare assertion status_code == 201 vs < 400")}>
            Explain assertion change
          </button>
        </div>
        <div className="toolbar">
          <input
            aria-label="AI investigation question"
            className="input"
            style={{ flex: 1, minWidth: "240px" }}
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
        {preview && <p className="muted" style={{ marginBottom: 0 }}>{preview}</p>}
      </div>
    </div>
  );
}

function DocsPage() {
  const sections = [
    {
      title: "Overview",
      route: "/overview",
      what: "Summarizes the active investigation: commits scanned, confirmed deleted tests, conservative assertion changes, and sampled matrix observations.",
      how: "Use the breakdown strip and Next Investigation Steps panel to jump straight into deleted tests, ambiguous lineages, weakened assertions, or patch proposals.",
      note: "All metrics come directly from the active investigation bundle — no fabricated statistics.",
    },
    {
      title: "Repository Observatory",
      route: "/observatory",
      what: "Documents repository identity, traversal scope (e.g., first-parent main), detected test frameworks, and explicit analysis limitations.",
      how: "Check this page before interpreting any deletion count so you know whether abandoned branches or shallow history affect scope.",
      note: "A test deleted on an abandoned branch is not automatically counted as deleted from main.",
    },
    {
      title: "Behavioural Survival Matrix",
      route: "/survival",
      what: "Compares historical tests (rows) against sampled software revisions (columns) with explicit status labels and symbols.",
      how: "Filter by test name or outcome, then click any cell to open the right-hand Evidence Inspector showing lineage ID, revision, provenance, and classification rationale.",
      note: "Untested revisions remain Untested and are never interpolated. An assertion failure is an observed mismatch requiring investigation, not automatic proof of a regression.",
    },
    {
      title: "Test Graveyard",
      route: "/graveyard",
      what: "Searchable catalogue of confirmed deleted historical tests separated from renames, relocations, and disabled tests.",
      how: "Filter by text or framework (pytest / vitest), then click any row to inspect the deletion commit, commit message, historical assertions, and evidence class in the side panel.",
      note: "Generic commit messages like 'chore: cleanup tests' are classified DOCUMENTED_UNCATEGORIZED and never claimed as redundant.",
    },
    {
      title: "Test Genealogy Explorer",
      route: "/genealogy",
      what: "Reconstructs directed historical test lineages across renames, moves, splits, consolidations, and reintroductions.",
      how: "Read the SVG lineage flow diagram alongside the structured edge table below it. Solid green edges mark deterministic matches; dashed amber edges preserve ambiguous candidates.",
      note: "Heuristic similarity is never silently upgraded into confirmed logical identity.",
    },
    {
      title: "Assertion Archaeology",
      route: "/assertions",
      what: "Tracks historical assertion changes independently of test names with side-by-side monospace diffs.",
      how: "Compare the before (- red) and after (+ green) expressions alongside the conservative domain classification (numeric interval, collection length, exception hierarchy, string containment, or floating-point/JS equality semantics).",
      note: "JavaScript loose (==) vs strict (===) equality, NaN, and pytest.approx comparisons are conservatively marked INCOMPARABLE.",
    },
    {
      title: "Resurrection Laboratory",
      route: "/resurrection",
      what: "Prepares controlled transplantation plans across Exact, Mechanical (logged import path rewrites), and Assisted (approval-gated diff) modes.",
      how: "Choose a historical test, target revision, and mode to preview the container isolation policy. Live execution requires the local engine and explicit human approval of an immutable SHA-256 plan digest.",
      note: "Static Mode on GitHub Pages never executes external repository code or simulates container output.",
    },
    {
      title: "Restoration Recommendations",
      route: "/recommendations",
      what: "Lists transparent, rule-based recommendations with inspectable positive and negative signals.",
      how: "Review why a test is classified as INVESTIGATE_BEHAVIOURAL_CHANGE, LIKELY_OBSOLETE_WITH_EVIDENCE, or RESTORATION_CANDIDATE, and click Export Patch to download a proposal file.",
      note: "Exported patches are marked DO NOT AUTO-APPLY and never modify external repositories.",
    },
    {
      title: "Investigation Library",
      route: "/library",
      what: "Exports and validates portable versioned (v1) investigation JSON bundles.",
      how: "Click Export Demo JSON (v1) to download the active investigation, or Validate Import JSON to check a local file's schema_version before loading.",
      note: "Strictly rejects unsupported or missing schema_version fields.",
    },
    {
      title: "AI Assistant (Optional)",
      route: "/ai",
      what: "Optional local-only investigation assistant powered by Ollama, hybrid RAG (SQLite FTS5 + vector RRF), strict citation validation, and bounded checkpointed workflows.",
      how: "Choose a historical cutoff date and click a quick action or enter a question. In Static Mode, this shows a workflow preview; in Connected Mode it enforces citation checks and PAUSED_FOR_APPROVAL gating.",
      note: "Zero mandatory paid APIs and zero silent cloud fallbacks. Deterministic features work completely without AI.",
    },
    {
      title: "Engine & Settings",
      route: "/settings",
      what: "Provides local Python engine CLI commands and Light/Dark theme switching.",
      how: "Run `uv run testafterlife doctor`, `uv run testafterlife scan <path>`, or `uv run testafterlife serve --port 8000` in the `engine/` directory to start the authenticated loopback API.",
      note: "Session tokens are kept strictly in memory and never persisted in browser storage.",
    },
  ];

  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Documentation</h1>
          <p className="page-subtitle">
            Complete guide to every TestAfterlife workspace, how to use each feature, and the
            scientific and security boundaries enforced across the platform.
          </p>
        </div>
        <NavLink to="/survival" className="btn btn-primary">
          Open Survival Matrix
        </NavLink>
      </div>

      <div className="panel" style={{ marginBottom: "1.25rem" }}>
        <h2 className="section-title">Static Mode vs Connected Mode</h2>
        <p className="muted" style={{ margin: 0 }}>
          <strong>Static Mode (GitHub Pages):</strong> runs completely in your browser using the
          clearly labeled Synthetic Demo dataset and v1 JSON artifact validation. Executes zero
          external repository code.
          <br />
          <strong>Connected Mode (Local Engine):</strong> connects to your loopback-only FastAPI
          server (<code>127.0.0.1</code>) with ephemeral Bearer token auth for real Git scanning,
          fail-closed Docker container resurrection, and optional local Ollama AI workflows.
        </p>
      </div>

      <div style={{ display: "grid", gap: "1rem" }}>
        {sections.map((s) => (
          <section key={s.route} className="panel">
            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                alignItems: "center",
                justifyContent: "space-between",
                gap: "0.5rem",
                marginBottom: "0.5rem",
              }}
            >
              <h2 className="section-title" style={{ margin: 0 }}>
                {s.title}
              </h2>
              <NavLink to={s.route} className="btn">
                Open {s.title}
              </NavLink>
            </div>
            <p style={{ margin: "0 0 0.45rem", color: "var(--text)" }}>
              <strong>What it does:</strong> {s.what}
            </p>
            <p style={{ margin: "0 0 0.45rem", color: "var(--text-secondary)" }}>
              <strong>How to use it:</strong> {s.how}
            </p>
            <p className="muted" style={{ margin: 0, fontSize: "13px" }}>
              <strong>Boundary:</strong> {s.note}
            </p>
          </section>
        ))}
      </div>
    </div>
  );
}

function SettingsPage() {
  return (
    <div>
      <div className="page-header">
        <div>
          <h1 className="page-title">Engine &amp; Settings</h1>
          <p className="page-subtitle">
            Local CLI setup, loopback API configuration, and optional AI runtime diagnostics.
          </p>
        </div>
      </div>
      <div className="panel">
        <h2 className="section-title">Local Engine CLI Quick-Start</h2>
        <pre>{`cd engine
uv sync --extra dev
uv run testafterlife doctor
uv run testafterlife serve --port 8000`}</pre>
      </div>
    </div>
  );
}

function WorkspaceShell({
  theme,
  toggleTheme,
  demo,
}: {
  theme: "dark" | "light";
  toggleTheme: () => void;
  demo: DemoInvestigation;
}) {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `nav-link${isActive ? " active" : ""}`;
  return (
    <div className="app-layout">
      <aside className="sidebar" aria-label="Primary navigation">
        <NavLink to="/" className="brand-link">
          <BrandMark size={26} />
          <div>
            <div className="brand-name">TestAfterlife</div>
            <div className="brand-tag">Test Archaeology Lab</div>
          </div>
        </NavLink>

        <nav style={{ display: "grid", gap: "1.1rem" }}>
          <div className="nav-group">
            <div className="nav-group-label">Investigation</div>
            <NavLink to="/overview" className={linkClass}>Overview</NavLink>
            <NavLink to="/observatory" className={linkClass}>Observatory</NavLink>
          </div>
          <div className="nav-group">
            <div className="nav-group-label">Historical Analysis</div>
            <NavLink to="/survival" className={linkClass}>Survival Matrix</NavLink>
            <NavLink to="/graveyard" className={linkClass}>Test Graveyard</NavLink>
            <NavLink to="/genealogy" className={linkClass}>Genealogy</NavLink>
            <NavLink to="/assertions" className={linkClass}>Assertions</NavLink>
          </div>
          <div className="nav-group">
            <div className="nav-group-label">Experimentation</div>
            <NavLink to="/resurrection" className={linkClass}>Resurrection Lab</NavLink>
            <NavLink to="/recommendations" className={linkClass}>Recommendations</NavLink>
          </div>
          <div className="nav-group">
            <div className="nav-group-label">Workspace</div>
            <NavLink to="/library" className={linkClass}>Library</NavLink>
            <NavLink to="/ai" className={linkClass}>AI Assistant</NavLink>
            <NavLink to="/docs" className={linkClass}>Documentation</NavLink>
            <NavLink to="/settings" className={linkClass}>Settings</NavLink>
          </div>
        </nav>

        <div className="sidebar-footer">
          <button type="button" className="btn" onClick={toggleTheme}>
            Theme: {theme === "dark" ? "Dark" : "Light"}
          </button>
          <div>
            Aditya Raj · MIT License
            <br />
            <a href="https://github.com/adityadivine/TestAfterlife" target="_blank" rel="noreferrer">
              GitHub Repository
            </a>
          </div>
        </div>
      </aside>

      <div className="main-area">
        <header className="topbar">
          <div className="topbar-meta">
            <span>
              <strong>Static Mode</strong> · Repository:{" "}
              <code className="mono">{demo.repository.name}</code>
            </span>
          </div>
          <span className="badge badge-amber">Synthetic Demo Data</span>
        </header>
        <main className="workspace">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

export function App() {
  const [theme, setTheme] = useState<"dark" | "light">("dark");
  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.setAttribute("data-theme", next);
  };
  const demo = SYNTHETIC_DEMO;

  return (
    <HashRouter>
      <Routes>
        <Route path="/" element={<LandingPage demo={demo} />} />
        <Route element={<WorkspaceShell theme={theme} toggleTheme={toggleTheme} demo={demo} />}>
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
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
      </Routes>
    </HashRouter>
  );
}

"use client";

import { Fragment, useEffect, useState } from "react";
import { fetchPanels, fetchSamples } from "../../lib/api";

const dash = (v) =>
  v === null || v === undefined || v === "" ? <span className="muted">—</span> : v;

export default function SamplesPage() {
  const [panels, setPanels] = useState([]);       // for the type dropdown
  const [sampleType, setSampleType] = useState(""); // "" = all types
  const [search, setSearch] = useState("");
  const [samples, setSamples] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [expanded, setExpanded] = useState(null);   // sample_id whose history is open

  // Populate the dropdown once, on first render.
  useEffect(() => {
    fetchPanels().then(({ ok, data }) => ok && setPanels(data.panels));
  }, []);

  // Refetch whenever a filter changes.
  useEffect(() => {
    let cancelled = false;
    setLoading(true);

    // Debounce: wait 250ms after the last keystroke before calling the API.
    const timer = setTimeout(async () => {
      const { ok, data } = await fetchSamples({ sampleType, search: search.trim() });
      if (cancelled) return; // a newer search has started: ignore this stale response
      if (ok) {
        setSamples(data.samples);
        setError("");
      } else {
        setError(data.error || "Could not load samples.");
      }
      setLoading(false);
    }, 250);

    // Cleanup runs before the next effect run (and on unmount).
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [sampleType, search]);

  return (
    <div>
      <h1>Samples</h1>

      <div className="filters">
        <div>
          <label htmlFor="type">Sample type</label>
          <select id="type" value={sampleType} onChange={(e) => setSampleType(e.target.value)}>
            <option value="">All types</option>
            {panels.map((p) => (
              <option key={p.sample_type} value={p.sample_type}>
                {p.sample_type}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="search">Search (sample ID or name)</label>
          <input
            id="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="e.g. BLD or stark"
          />
        </div>
      </div>

      {error && <div className="banner-error">{error}</div>}

      <table>
        <thead>
          <tr>
            <th>Sample ID</th>
            <th>Type</th>
            <th>Name</th>
            <th>DOB</th>
            <th>Collected</th>
            <th>Volume</th>
            <th>Priority</th>
            <th>Notes</th>
            <th>Submissions</th>
          </tr>
        </thead>
        <tbody>
          {samples.map((s) => (
            <Fragment key={s.sample_id}>
              <tr>
                <td>{s.sample_id}</td>
                <td>{s.sample_type}</td>
                <td>{s.name}</td>
                <td>{s.date_of_birth}</td>
                <td>{dash(s.collection_date)}</td>
                <td>{dash(s.volume)}</td>
                <td>{dash(s.priority)}</td>
                <td>{dash(s.notes)}</td>
                <td>
                  {s.submissions.length === 0 ? (
                    <span className="muted">0</span>
                  ) : (
                    <a
                      href="#"
                      onClick={(e) => {
                        e.preventDefault();
                        setExpanded(expanded === s.sample_id ? null : s.sample_id);
                      }}
                    >
                      {s.submissions.length} {expanded === s.sample_id ? "▲" : "▼"}
                    </a>
                  )}
                </td>
              </tr>
              {expanded === s.sample_id && (
                <tr>
                  <td colSpan={9}>
                    {s.submissions.map((sub) => (
                      <div key={sub.number}>
                        <strong>#{sub.number}</strong> · collected {sub.collection_date} · volume{" "}
                        {sub.volume ?? "—"} · priority {sub.priority ?? "—"} · notes{" "}
                        {sub.notes ?? "—"} · submitted {sub.submitted_at}
                      </div>
                    ))}
                  </td>
                </tr>
              )}
            </Fragment>
          ))}
          {!loading && samples.length === 0 && (
            <tr>
              <td colSpan={9} className="muted">No samples found.</td>
            </tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
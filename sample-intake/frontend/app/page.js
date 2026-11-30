"use client";

import Link from "next/link";
import { useState } from "react";
import { lookupSample, submitSample } from "../lib/api";

const EMPTY_FORM = { collection_date: "", notes: "", volume: "", priority: "" };

// 'en-CA' formats as YYYY-MM-DD in the user's local timezone (used as the date input's max).
const todayLocal = () => new Date().toLocaleDateString("en-CA");

export default function SubmitWizard() {
  // stage: "lookup" (step 1: find + confirm) -> "form" (step 2) -> "done"
  const [stage, setStage] = useState("lookup");
  const [sampleId, setSampleId] = useState("");
  const [sample, setSample] = useState(null);
  const [lookupError, setLookupError] = useState("");
  const [loading, setLoading] = useState(false);

  const [form, setForm] = useState(EMPTY_FORM);
  const [fieldErrors, setFieldErrors] = useState({}); // { field: message }
  const [formError, setFormError] = useState("");     // non-field errors (409, network)
  const [result, setResult] = useState(null);         // backend's success response

  function reset() {
    setStage("lookup");
    setSampleId("");
    setSample(null);
    setLookupError("");
    setForm(EMPTY_FORM);
    setFieldErrors({});
    setFormError("");
    setResult(null);
  }

  async function handleLookup(e) {
    e.preventDefault();
    setLookupError("");
    setSample(null);
    if (!sampleId.trim()) {
      setLookupError("Please enter a sample ID.");
      return;
    }
    setLoading(true);
    const { ok, status, data } = await lookupSample(sampleId);
    setLoading(false);
    if (ok) setSample(data);
    else setLookupError(status === 404 ? "Sample NOT Found" : data.error || "Lookup failed.");
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setFormError("");

    // Quick client-side checks for instant feedback. The backend is the source of truth.
    const errors = {};
    if (!form.collection_date) errors.collection_date = "Collection date is required.";
    if (sample.requires_priority && !form.priority) errors.priority = "Priority is required.";
    if (sample.requires_volume && !form.volume) errors.volume = "Volume is required.";
    setFieldErrors(errors);
    if (Object.keys(errors).length) return;

    // Only send the fields this panel type uses.
    const payload = {
      sample_id: sample.sample_id,
      collection_date: form.collection_date,
      notes: form.notes,
    };
    if (sample.requires_priority) payload.priority = form.priority;
    if (sample.requires_volume) payload.volume = Number(form.volume);

    setLoading(true); // disables the Submit button while the request is in flight
    const { ok, status, data } = await submitSample(payload);
    setLoading(false);

    if (ok) {
      setResult(data);
      setStage("done"); // the form is gone, so it can't be submitted twice from here
    } else if (status === 400 && data.errors) {
      setFieldErrors(data.errors); // field-specific messages from the backend
    } else {
      setFormError(data.error || "Submission failed."); // 409 duplicate, 500, network...
    }
  }

  const setField = (name) => (e) => setForm({ ...form, [name]: e.target.value });
  const fieldError = (name) => fieldErrors[name] && <p className="error">{fieldErrors[name]}</p>;

  // ---------- Step 1: lookup + confirm ----------
  if (stage === "lookup") {
    return (
      <div className="card">
        <h1>Step 1: Find sample</h1>
        <form onSubmit={handleLookup}>
          <label htmlFor="sample_id">Sample ID</label>
          <input
            id="sample_id"
            value={sampleId}
            onChange={(e) => setSampleId(e.target.value)}
            placeholder="e.g. BLD-1001"
            autoFocus
          />
          <button type="submit" disabled={loading}>
            {loading ? "Looking up…" : "Look up"}
          </button>
        </form>

        {lookupError && <div className="banner-error">{lookupError}</div>}

        {sample && (
          <div style={{ marginTop: "1.5rem" }}>
            <dl className="details">
              <dt>Patient name</dt><dd>{sample.name}</dd>
              <dt>Date of birth</dt><dd>{sample.date_of_birth}</dd>
              <dt>Sample type</dt><dd>{sample.sample_type}</dd>
            </dl>
            {sample.submission_count > 0 && (
              <div className="banner-warn">
                This sample already has {sample.submission_count} submission(s). A new one will be
                added if the values differ.
              </div>
            )}
            <button onClick={() => setStage("form")}>Confirm</button>
          </div>
        )}
      </div>
    );
  }

  // ---------- Step 2: data entry ----------
  if (stage === "form") {
    return (
      <div className="card">
        <h1>Step 2: Collection details</h1>
        <p className="muted">
          {sample.sample_id} · {sample.name} · {sample.sample_type}
        </p>
        <form onSubmit={handleSubmit} noValidate>
          <label htmlFor="collection_date">Sample collection date *</label>
          <input
            id="collection_date"
            type="date"
            max={todayLocal()}
            value={form.collection_date}
            onChange={setField("collection_date")}
            className={fieldErrors.collection_date ? "invalid" : ""}
          />
          {fieldError("collection_date")}

          {sample.requires_priority && (
            <>
              <label htmlFor="priority">Priority *</label>
              <select
                id="priority"
                value={form.priority}
                onChange={setField("priority")}
                className={fieldErrors.priority ? "invalid" : ""}
              >
                <option value="">Select…</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
              {fieldError("priority")}
            </>
          )}

          {sample.requires_volume && (
            <>
              <label htmlFor="volume">Volume *</label>
              <input
                id="volume"
                type="number"
                min="1"
                step="1"
                value={form.volume}
                onChange={setField("volume")}
                className={fieldErrors.volume ? "invalid" : ""}
              />
              {fieldError("volume")}
            </>
          )}

          <label htmlFor="notes">Notes (optional)</label>
          <textarea id="notes" rows={3} value={form.notes} onChange={setField("notes")} />
          {fieldError("notes")}

          {formError && <div className="banner-error">{formError}</div>}

          <button type="submit" disabled={loading}>
            {loading ? "Submitting…" : "Submit"}
          </button>
          <button type="button" className="secondary" onClick={reset}>
            Cancel
          </button>
        </form>
      </div>
    );
  }

  // ---------- Done ----------
  return (
    <div className="card">
      <div className="banner-ok">{result.message}</div>
      {result.resubmission && (
        <div className="banner-warn">
          This was a resubmission: the earlier submission(s) are kept in the sample's history.
        </div>
      )}
      <button onClick={reset}>Submit another sample</button>
      <Link href="/samples">
        <button type="button" className="secondary">View all samples</button>
      </Link>
    </div>
  );
}
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api";

const ALLOWED = [".pdf", ".png", ".jpg", ".jpeg"];
const MAX_BYTES = 20 * 1024 * 1024;

export default function JobNew() {
  const nav = useNavigate();
  const [assignments, setAssignments] = useState([]);
  const [mode, setMode] = useState("answer_key");
  const [assignmentId, setAssignmentId] = useState("");
  const [label, setLabel] = useState("Period 3 stack");
  const [files, setFiles] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [drag, setDrag] = useState(false);
  const [keyFile, setKeyFile] = useState(null);
  const [keyProblems, setKeyProblems] = useState([]);

  const keyed = assignments.filter((a) => a.status !== "ai_solve" && (a.problem_count || 0) > 0);

  useEffect(() => {
    api
      .assignments()
      .then((r) => {
        const rows = r.data || [];
        setAssignments(rows);
        const first = rows.find((a) => a.status !== "ai_solve" && (a.problem_count || 0) > 0);
        if (first) setAssignmentId(first.id);
      })
      .catch((e) => setError(e.message));
  }, []);

  function validate(list) {
    for (const f of list) {
      const ext = `.${(f.name.split(".").pop() || "").toLowerCase()}`;
      if (!ALLOWED.includes(ext)) {
        throw new Error(`Unsupported file type: ${f.name}. Use PDF, JPG, or PNG.`);
      }
      if (f.size > MAX_BYTES) {
        throw new Error(`${f.name} exceeds 20 MB.`);
      }
    }
  }

  function takeFiles(list) {
    setError("");
    try {
      const next = Array.from(list);
      validate(next);
      setFiles(next);
    } catch (e) {
      setError(e.message);
    }
  }

  async function submit(e) {
    e.preventDefault();
    setError("");
    if (!files.length) {
      setError("Choose a PDF or image of the student work.");
      return;
    }
    if (mode === "answer_key" && !assignmentId && !keyFile) {
      setError("Upload an answer-key image or pick a saved assignment.");
      return;
    }
    setBusy(true);
    try {
      let id = assignmentId;
      if (mode === "answer_key" && keyFile) {
        const created = await api.createAssignment({
          title: label || "Answer key from image",
          problems: (keyProblems.length
            ? keyProblems
            : (await api.extractKey(keyFile)).problems
          ).map((p, i) => ({
            number: Number(p.number || i + 1),
            prompt: p.prompt || "",
            answer_key: p.answer_key,
            points: Number(p.points || 5),
          })),
        });
        id = created.id;
      }
      const job = await api.createJob({
        assignment_id: mode === "answer_key" ? id : null,
        label,
        grade_mode: mode,
      });
      await api.upload(job.id, files, true);
      nav(`/jobs/${job.id}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const canSubmit = Boolean(files.length) && (mode !== "answer_key" || assignmentId || keyFile);

  return (
    <form className="card" onSubmit={submit}>
      <h1>New grading job</h1>
      <p className="lead">Upload a PDF or page images. Processing starts when you submit.</p>

      <label>How should GradeSnap score this?</label>
      <select value={mode} onChange={(e) => setMode(e.target.value)}>
        <option value="answer_key">Use a teacher answer key</option>
        <option value="ai_solve">AI reads and solves the paper (needs OpenAI credits)</option>
      </select>

      {mode === "ai_solve" && (
        <p className="lead">
          Requires OpenAI billing. Your last run failed because the account has no credits remaining.
        </p>
      )}

      {mode === "answer_key" && (
        <>
          <p className="lead">
            Upload a photo of the official answer key, then fix any line OCR got wrong before you start the job.
          </p>
          <label>Answer key image</label>
          <div className="dropzone">
            <p>JPG / PNG of the teacher key</p>
            <input
              type="file"
              accept=".png,.jpg,.jpeg"
              onChange={async (e) => {
                const file = e.target.files?.[0] || null;
                setKeyFile(file);
                setKeyProblems([]);
                if (!file) return;
                setBusy(true);
                setError("");
                try {
                  const extracted = await api.extractKey(file);
                  setKeyProblems(extracted.problems || []);
                } catch (err) {
                  setError(err.message);
                } finally {
                  setBusy(false);
                }
              }}
            />
            {keyFile && <p className="lead">{keyFile.name}</p>}
          </div>
          {keyProblems.length > 0 && (
            <div>
              <p className="lead">Edit answers 5 and 6 (and anything else that looks off) before uploading student work.</p>
              {keyProblems.map((p, i) => (
                <div key={p.number} className="row" style={{ marginBottom: 8 }}>
                  <strong style={{ minWidth: 28 }}>Q{p.number}</strong>
                  <input
                    value={p.answer_key}
                    onChange={(e) => {
                      const next = [...keyProblems];
                      next[i] = { ...next[i], answer_key: e.target.value };
                      setKeyProblems(next);
                    }}
                  />
                </div>
              ))}
            </div>
          )}
          <p className="lead">
            Or type/edit a key on the{" "}
            <Link to="/assignments/new">New assignment</Link> page (you can keep the photo on screen there).
          </p>
          <label>Saved assignment (optional if you uploaded a key image)</label>
          {keyed.length === 0 ? (
            <p className="lead">No saved assignments yet.</p>
          ) : (
            <select value={assignmentId} onChange={(e) => setAssignmentId(e.target.value)}>
              <option value="">None — use the key image</option>
              {keyed.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.title} ({a.problem_count} problems)
                </option>
              ))}
            </select>
          )}
        </>
      )}

      <label>Label</label>
      <input value={label} onChange={(e) => setLabel(e.target.value)} />
      <label>PDF or images</label>
      <div
        className={`dropzone ${drag ? "active" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDrag(true);
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDrag(false);
          takeFiles(e.dataTransfer.files);
        }}
      >
        <p>Drag and drop PDF / JPG / PNG here, or choose files</p>
        <input type="file" multiple accept=".pdf,.png,.jpg,.jpeg" onChange={(e) => takeFiles(e.target.files)} />
        {files.length > 0 && <p className="lead">{files.length} file(s) selected</p>}
      </div>
      {error && <p className="error">{error}</p>}
      <button type="submit" className="accent" disabled={busy || !canSubmit} style={{ marginTop: 16 }}>
        {busy ? "Uploading…" : "Upload & start"}
      </button>
    </form>
  );
}

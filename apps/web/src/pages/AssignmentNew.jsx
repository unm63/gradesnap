import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";

function emptyProblem(n) {
  return {
    number: n,
    prompt: "",
    answer_key: "",
    points: 5,
    allow_equiv: true,
  };
}

export default function AssignmentNew() {
  const nav = useNavigate();
  const [title, setTitle] = useState("Chapter 4 Problem Set");
  const [classId, setClassId] = useState("");
  const [classes, setClasses] = useState([]);
  const [problems, setProblems] = useState([emptyProblem(1), emptyProblem(2)]);
  const [error, setError] = useState("");
  const [keyFile, setKeyFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.classes().then((r) => setClasses(r.data));
  }, []);

  useEffect(() => {
    if (!keyFile) {
      setPreview("");
      return undefined;
    }
    const url = URL.createObjectURL(keyFile);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [keyFile]);

  async function readKeyImage() {
    if (!keyFile) {
      setError("Choose an answer-key image first.");
      return;
    }
    setError("");
    setBusy(true);
    try {
      const extracted = await api.extractKey(keyFile);
      if (extracted.title) setTitle(extracted.title);
      setProblems(
        (extracted.problems || []).map((p) => ({
          number: p.number,
          prompt: p.prompt || "",
          answer_key: p.answer_key || "",
          points: p.points || 5,
          allow_equiv: true,
        }))
      );
      setError("Check every answer, especially later items. Fix anything OCR got wrong, then save.");
    } catch (err) {
      setError(
        `${err.message} You can still type the answers below while looking at the photo.`
      );
    } finally {
      setBusy(false);
    }
  }

  async function save(e) {
    e.preventDefault();
    setError("");
    try {
      await api.createAssignment({
        title,
        class_id: classId || null,
        problems: problems.map((p) => ({
          number: Number(p.number),
          prompt: p.prompt,
          answer_key: p.answer_key,
          points: Number(p.points),
          equivalence_rules: { allow_fraction_decimal: p.allow_equiv, allow_symbolic: false },
          rubric: {
            type: "tiered",
            tiers: [
              { id: "full", label: "Full credit", points: Number(p.points), criteria: "Correct answer" },
              { id: "method", label: "Method only", points: Math.max(Math.floor(Number(p.points) / 2), 0), criteria: "Correct method" },
              { id: "zero", label: "No credit", points: 0, criteria: "Incorrect or blank" },
            ],
          },
        })),
      });
      nav("/jobs/new");
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <form onSubmit={save}>
      <h1>New assignment</h1>
      <div className="card">
        <label>Answer key image</label>
        <p className="lead">
          Upload a photo of the official key. If OpenAI has credits, GradeSnap can read it. Otherwise type the
          answers while looking at the preview.
        </p>
        <div className="dropzone">
          <p>PDF / JPG / PNG of the answer key</p>
          <input
            type="file"
            accept=".pdf,.png,.jpg,.jpeg"
            onChange={(e) => setKeyFile(e.target.files?.[0] || null)}
          />
          {keyFile && <p className="lead">{keyFile.name}</p>}
        </div>
        {preview && <img className="key-preview" src={preview} alt="Answer key" />}
        <button type="button" className="accent" onClick={readKeyImage} disabled={busy || !keyFile} style={{ marginTop: 12 }}>
          {busy ? "Reading key…" : "Read key from image"}
        </button>
        <label>Title</label>
        <input value={title} onChange={(e) => setTitle(e.target.value)} required />
        <label>Class (optional)</label>
        <select value={classId} onChange={(e) => setClassId(e.target.value)}>
          <option value="">None</option>
          {classes.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </div>
      {problems.map((p, i) => (
        <div className="card" key={i}>
          <h2>Problem {p.number}</h2>
          <label>Prompt</label>
          <input value={p.prompt} onChange={(e) => {
            const next = [...problems];
            next[i].prompt = e.target.value;
            setProblems(next);
          }} />
          <label>Answer key</label>
          <input value={p.answer_key} onChange={(e) => {
            const next = [...problems];
            next[i].answer_key = e.target.value;
            setProblems(next);
          }} required />
          <label>Points</label>
          <input type="number" min="1" value={p.points} onChange={(e) => {
            const next = [...problems];
            next[i].points = e.target.value;
            setProblems(next);
          }} />
          <label className="row">
            <input
              type="checkbox"
              checked={p.allow_equiv}
              onChange={(e) => {
                const next = [...problems];
                next[i].allow_equiv = e.target.checked;
                setProblems(next);
              }}
              style={{ width: "auto" }}
            />
            Allow equivalent forms (½ vs 0.5)
          </label>
        </div>
      ))}
      <div className="row">
        <button
          type="button"
          className="secondary"
          onClick={() => setProblems([...problems, emptyProblem(problems.length + 1)])}
        >
          Add problem
        </button>
        <button type="submit" className="accent">
          Save assignment
        </button>
      </div>
      {error && <p className="error">{error}</p>}
    </form>
  );
}

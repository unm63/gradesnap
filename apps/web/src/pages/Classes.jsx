import { useEffect, useState } from "react";
import { api } from "../api";

function ClassCard({ classroom, onChanged }) {
  const [extra, setExtra] = useState("");
  const [error, setError] = useState("");

  async function add(e) {
    e.preventDefault();
    setError("");
    try {
      const students = extra
        .split("\n")
        .map((n) => n.trim())
        .filter(Boolean)
        .map((display_name) => ({ display_name }));
      if (!students.length) return;
      await api.addStudents(classroom.id, students);
      setExtra("");
      await onChanged();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <div className="card">
      <h2>{classroom.name}</h2>
      <p className="lead">{classroom.student_count} students</p>
      <form onSubmit={add}>
        <label>Add names (one per line)</label>
        <textarea rows={3} value={extra} onChange={(e) => setExtra(e.target.value)} />
        {error && <p className="error">{error}</p>}
        <button type="submit" className="secondary" style={{ marginTop: 8 }}>
          Add students
        </button>
      </form>
    </div>
  );
}

export default function Classes() {
  const [classes, setClasses] = useState([]);
  const [name, setName] = useState("");
  const [names, setNames] = useState("Alex Johnson\nSam Rivera");
  const [error, setError] = useState("");

  async function load() {
    const r = await api.classes();
    setClasses(r.data);
  }

  useEffect(() => {
    load().catch((e) => setError(e.message));
  }, []);

  async function create(e) {
    e.preventDefault();
    setError("");
    try {
      const students = names
        .split("\n")
        .map((n) => n.trim())
        .filter(Boolean)
        .map((display_name) => ({ display_name }));
      await api.createClass({ name, students });
      setName("");
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <>
      <h1>Classes</h1>
      <p className="lead">Optional roster so papers can be matched to students faster.</p>
      <div className="grid two">
        <form className="card" onSubmit={create}>
          <h2>New class</h2>
          <label>Class name</label>
          <input value={name} onChange={(e) => setName(e.target.value)} required />
          <label>Student names (one per line)</label>
          <textarea rows={8} value={names} onChange={(e) => setNames(e.target.value)} />
          {error && <p className="error">{error}</p>}
          <button type="submit" style={{ marginTop: 12 }}>
            Save class
          </button>
        </form>
        <div>
          {classes.map((c) => (
            <ClassCard key={c.id} classroom={c} onChanged={load} />
          ))}
        </div>
      </div>
    </>
  );
}

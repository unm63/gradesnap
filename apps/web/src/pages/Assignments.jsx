import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

export default function Assignments() {
  const [rows, setRows] = useState([]);
  useEffect(() => {
    api.assignments().then((r) => setRows(r.data));
  }, []);
  return (
    <>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <h1>Assignments</h1>
          <p className="lead">Problems, answer keys, and partial-credit tiers.</p>
        </div>
        <Link to="/assignments/new">
          <button className="accent">New assignment</button>
        </Link>
      </div>
      {rows.map((a) => (
        <div className="card" key={a.id}>
          <h2>{a.title}</h2>
          <p className="lead">
            {a.problem_count} problems · {a.total_points} points · {a.status}
          </p>
        </div>
      ))}
    </>
  );
}

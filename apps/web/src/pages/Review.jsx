import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api";

export default function Review() {
  const { jobId } = useParams();
  const [job, setJob] = useState(null);
  const [subs, setSubs] = useState([]);
  const [flaggedOnly, setFlaggedOnly] = useState(true);
  const [active, setActive] = useState(null);
  const [detail, setDetail] = useState(null);
  const [mapName, setMapName] = useState("");
  const [error, setError] = useState("");
  const [exportUrl, setExportUrl] = useState("");

  async function refreshJob() {
    const j = await api.getJob(jobId);
    setJob(j);
    return j;
  }

  async function loadSubs(flagged) {
    const r = await api.submissions(jobId, flagged);
    setSubs(r.data);
    if (r.data[0]) select(r.data[0].id);
    else setDetail(null);
  }

  async function select(id) {
    setActive(id);
    const d = await api.submission(jobId, id);
    setDetail(d);
    setMapName(d.student?.display_name || "");
  }

  useEffect(() => {
    let timer;
    (async () => {
      try {
        const j = await refreshJob();
        if (["ready_for_review", "approved", "exported"].includes(j.status)) {
          await loadSubs(true);
        } else if (j.status !== "failed") {
          timer = setInterval(async () => {
            const next = await refreshJob();
            if (["ready_for_review", "approved", "exported", "failed"].includes(next.status)) {
              clearInterval(timer);
              if (next.status !== "failed") await loadSubs(true);
            }
          }, 1500);
        }
      } catch (e) {
        setError(e.message);
      }
    })();
    return () => timer && clearInterval(timer);
  }, [jobId]);

  async function saveGrade(g) {
    const score = Number(document.getElementById(`score-${g.id}`).value);
    const feedback = document.getElementById(`fb-${g.id}`).value;
    await api.patchGrade(jobId, detail.id, g.id, { score, feedback, note: "Teacher override" });
    await select(detail.id);
    await refreshJob();
  }

  async function approve() {
    try {
      await api.approve(jobId, "Reviewed flagged submissions");
      await refreshJob();
    } catch (e) {
      setError(e.message);
    }
  }

  async function doExport() {
    try {
      const created = await api.exportCsv(jobId);
      const full = await api.getExport(jobId, created.id);
      setExportUrl(full.download_url);
      await refreshJob();
    } catch (e) {
      setError(e.message);
    }
  }

  if (!job) return <p>Loading job…</p>;

  const ready = ["ready_for_review", "approved", "exported"].includes(job.status);

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <h1>{job.label}</h1>
          <p className="lead">
            <span className={`badge ${job.status}`}>{job.status.replaceAll("_", " ")}</span>{" "}
            {job.progress?.percent_complete}% · {job.flagged_count} flagged
          </p>
        </div>
        <div className="row">
          <button className="secondary" onClick={approve} disabled={job.status !== "ready_for_review"}>
            Approve & lock
          </button>
          <button className="accent" onClick={doExport} disabled={!["approved", "exported"].includes(job.status)}>
            Export CSV
          </button>
        </div>
      </div>
      {error && <p className="error">{error}</p>}
      {exportUrl && (
        <p>
          <a href={exportUrl}>Download CSV</a>
        </p>
      )}
      {job.status === "failed" && (
        <div className="card">
          <p className="error">Grading failed: {job.progress?.stage || "unknown error"}</p>
        </div>
      )}
      {!ready && job.status !== "failed" && (
        <div className="card">Processing papers… AI is reading and scoring this scan. The page will refresh when drafts are ready.</div>
      )}
      {ready && (
        <div className="split">
          <div>
            <label className="row">
              <input
                type="checkbox"
                checked={flaggedOnly}
                style={{ width: "auto" }}
                onChange={async (e) => {
                  setFlaggedOnly(e.target.checked);
                  await loadSubs(e.target.checked);
                }}
              />
              Needs attention only
            </label>
            {subs.map((s) => (
              <div
                key={s.id}
                className="card"
                onClick={() => select(s.id)}
                style={{ cursor: "pointer", borderColor: active === s.id ? "var(--accent)" : undefined }}
              >
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <strong>{s.student?.display_name || "Unmapped"}</strong>
                  {s.flagged && <span className="badge flag">flagged</span>}
                </div>
                <p className="lead" style={{ margin: "8px 0 0" }}>
                  {s.total_score}/{s.max_score}
                </p>
              </div>
            ))}
          </div>
          <div className="card">
            {!detail && <p>Select a submission.</p>}
            {detail && (
              <>
                <h2>{detail.student?.display_name || "Unmapped student"}</h2>
                <div className="row">
                  {(job.roster || []).length > 0 && (
                    <select
                      value={detail.student?.id || ""}
                      onChange={async (e) => {
                        await api.mapStudent(jobId, detail.id, { student_id: e.target.value });
                        await select(detail.id);
                        await refreshJob();
                      }}
                    >
                      <option value="">Select roster student</option>
                      {job.roster.map((s) => (
                        <option key={s.id} value={s.id}>
                          {s.display_name}
                        </option>
                      ))}
                    </select>
                  )}
                  <input value={mapName} onChange={(e) => setMapName(e.target.value)} placeholder="Or type a name" />
                  <button
                    className="secondary"
                    type="button"
                    onClick={async () => {
                      await api.mapStudent(jobId, detail.id, { display_name: mapName });
                      await select(detail.id);
                    }}
                  >
                    Map name
                  </button>
                </div>
                <div className="scan" style={{ margin: "16px 0" }}>
                  {detail.page_refs?.[0]?.image_url ? (
                    <img src={detail.page_refs[0].image_url} alt="scan" />
                  ) : (
                    <p>No scan preview</p>
                  )}
                </div>
                {detail.grades?.map((g) => (
                  <div key={g.id} className="problem-block">
                    <strong>Problem {g.problem_number}</strong>
                    {g.prompt && <p className="lead">Prompt: {g.prompt}</p>}
                    <p className="lead">
                      AI solution: {g.answer_key || "—"} · Student: {g.extracted_math || "—"} · confidence{" "}
                      {(g.ocr_confidence * 100).toFixed(0)}%
                    </p>
                    {g.rationale && <p className="lead">{g.rationale}</p>}
                    {g.flags?.filter((f) => !f.resolved).map((f) => (
                      <p key={f.id} className="badge flag">
                        {f.type}: {f.message}{" "}
                        <button
                          className="secondary"
                          type="button"
                          onClick={async () => {
                            await api.resolveFlag(jobId, detail.id, f.id);
                            await select(detail.id);
                          }}
                        >
                          Resolve
                        </button>
                      </p>
                    ))}
                    <label>Score / {g.max_score}</label>
                    <input id={`score-${g.id}`} type="number" defaultValue={g.score} key={`s-${g.id}-${g.score}`} />
                    <label>Feedback</label>
                    <textarea id={`fb-${g.id}`} defaultValue={g.feedback} key={`f-${g.id}-${g.feedback}`} rows={2} />
                    <button type="button" style={{ marginTop: 8 }} onClick={() => saveGrade(g)}>
                      Save override
                    </button>
                  </div>
                ))}
              </>
            )}
          </div>
        </div>
      )}
    </>
  );
}

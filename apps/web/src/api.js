const API = "/api/v1";

function token() {
  return localStorage.getItem("gs_access");
}

export function setSession(data) {
  localStorage.setItem("gs_access", data.access_token);
  localStorage.setItem("gs_refresh", data.refresh_token);
  localStorage.setItem("gs_user", JSON.stringify(data.user));
}

export function clearSession() {
  localStorage.removeItem("gs_access");
  localStorage.removeItem("gs_refresh");
  localStorage.removeItem("gs_user");
}

export function currentUser() {
  const raw = localStorage.getItem("gs_user");
  return raw ? JSON.parse(raw) : null;
}

async function request(path, options = {}, retry = true) {
  const headers = { ...(options.headers || {}) };
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  if (token()) headers.Authorization = `Bearer ${token()}`;
  const res = await fetch(`${API}${path}`, { ...options, headers });
  if (res.status === 204) return null;
  const text = await res.text();
  const body = text ? JSON.parse(text) : {};
  if (res.status === 401 && retry && localStorage.getItem("gs_refresh") && path !== "/auth/refresh") {
    const refreshed = await fetch(`${API}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: localStorage.getItem("gs_refresh") }),
    });
    if (refreshed.ok) {
      const data = await refreshed.json();
      localStorage.setItem("gs_access", data.access_token);
      return request(path, options, false);
    }
    clearSession();
  }
  if (!res.ok) {
    const err = body.error || {};
    throw new Error(err.message || `Request failed (${res.status})`);
  }
  return body;
}

export const api = {
  register: (payload) => request("/auth/register", { method: "POST", body: JSON.stringify(payload) }),
  login: (payload) => request("/auth/login", { method: "POST", body: JSON.stringify(payload) }),
  me: () => request("/auth/me"),
  classes: () => request("/classes"),
  createClass: (payload) => request("/classes", { method: "POST", body: JSON.stringify(payload) }),
  addStudents: (classId, students) =>
    request(`/classes/${classId}/students`, { method: "POST", body: JSON.stringify({ students }) }),
  getClass: (id) => request(`/classes/${id}`),
  assignments: () => request("/assignments"),
  getAssignment: (id) => request(`/assignments/${id}`),
  createAssignment: (payload) => request("/assignments", { method: "POST", body: JSON.stringify(payload) }),
  assignmentFromImage: async (file, title) => {
    const form = new FormData();
    form.append("file", file);
    if (title) form.append("title", title);
    return request("/assignments/from-image", { method: "POST", body: form });
  },
  extractKey: async (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/assignments/extract-key", { method: "POST", body: form });
  },
  jobs: () => request("/grading-jobs"),
  getJob: (id) => request(`/grading-jobs/${id}`),
  createJob: (payload) => request("/grading-jobs", { method: "POST", body: JSON.stringify(payload) }),
  upload: async (jobId, files, finalize) => {
    const form = new FormData();
    for (const f of files) form.append("files", f);
    form.append("finalize", finalize ? "true" : "false");
    return request(`/grading-jobs/${jobId}/uploads`, { method: "POST", body: form });
  },
  submissions: (jobId, flagged) => request(`/grading-jobs/${jobId}/submissions${flagged ? "?flagged=true" : ""}`),
  submission: (jobId, subId) => request(`/grading-jobs/${jobId}/submissions/${subId}`),
  mapStudent: (jobId, subId, payload) =>
    request(`/grading-jobs/${jobId}/submissions/${subId}/student-mapping`, { method: "PUT", body: JSON.stringify(payload) }),
  patchGrade: (jobId, subId, gradeId, payload) =>
    request(`/grading-jobs/${jobId}/submissions/${subId}/grades/${gradeId}`, { method: "PATCH", body: JSON.stringify(payload) }),
  resolveFlag: (jobId, subId, flagId) =>
    request(`/grading-jobs/${jobId}/submissions/${subId}/flags/${flagId}/resolve`, {
      method: "POST",
      body: JSON.stringify({ resolution: "reviewed_accepted" }),
    }),
  approve: (jobId, note) => request(`/grading-jobs/${jobId}/approve`, { method: "POST", body: JSON.stringify({ confirm: true, note }) }),
  exportCsv: (jobId) => request(`/grading-jobs/${jobId}/exports`, { method: "POST", body: JSON.stringify({ format: "csv" }) }),
  getExport: (jobId, exportId) => request(`/grading-jobs/${jobId}/exports/${exportId}`),
};

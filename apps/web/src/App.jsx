import { NavLink, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import { clearSession, currentUser } from "./api";
import Login from "./pages/Login.jsx";
import Signup from "./pages/Signup.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Classes from "./pages/Classes.jsx";
import Assignments from "./pages/Assignments.jsx";
import AssignmentNew from "./pages/AssignmentNew.jsx";
import JobNew from "./pages/JobNew.jsx";
import Review from "./pages/Review.jsx";

function Layout({ children }) {
  const nav = useNavigate();
  const user = currentUser();
  return (
    <>
      <header className="topbar">
        <div className="brand">Grade<span>Snap</span></div>
        <nav>
          <NavLink to="/">Jobs</NavLink>
          <NavLink to="/assignments">Assignments</NavLink>
          <NavLink to="/classes">Classes</NavLink>
          <span className="linkish">{user?.display_name}</span>
          <button
            className="secondary"
            style={{ marginLeft: 12 }}
            onClick={() => {
              clearSession();
              nav("/login");
            }}
          >
            Log out
          </button>
        </nav>
      </header>
      <main className="shell">{children}</main>
    </>
  );
}

function Private({ children }) {
  if (!currentUser()) return <Navigate to="/login" replace />;
  return <Layout>{children}</Layout>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/" element={<Private><Dashboard /></Private>} />
      <Route path="/classes" element={<Private><Classes /></Private>} />
      <Route path="/assignments" element={<Private><Assignments /></Private>} />
      <Route path="/assignments/new" element={<Private><AssignmentNew /></Private>} />
      <Route path="/jobs/new" element={<Private><JobNew /></Private>} />
      <Route path="/jobs/:jobId" element={<Private><Review /></Private>} />
    </Routes>
  );
}

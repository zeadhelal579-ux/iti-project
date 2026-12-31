import { useNavigate } from "react-router-dom";

export default function NotFoundPage() {
  const navigate = useNavigate();
  return (
    <div className="page">
      <main className="main-content result-card">
        <h1>404</h1>
        <p>Page not found.</p>
        <button type="button" className="btn btn--secondary" onClick={() => navigate("/")}>
          Go home
        </button>
      </main>
    </div>
  );
}

import { useLocation, useNavigate } from "react-router-dom";
import { DISCLAIMER } from "../constants";
import type { ResultState } from "../types/prediction";
import { formatPrice } from "../utils/formatPrice";

export default function ResultPage() {
  const navigate = useNavigate();
  const state = useLocation().state as ResultState | null;

  // A direct visit, a new tab or a pasted link has no router state: show an empty state, not an error.
  if (!state) {
    return (
      <div className="page">
        <main className="main-content result-card">
          <h1>No prediction yet</h1>
          <p>Fill in the property details first.</p>
          <button type="button" className="btn btn--primary" onClick={() => navigate("/")}>
            Go to form
          </button>
        </main>
      </div>
    );
  }

  const { price, formData: f } = state;
  const details: [string, string][] = [
    ["Location", f.location],
    [f.area_type === "carpet" ? "Carpet area" : "Super area", `${f.area_sqft} sqft`],
    ["Floor", String(f.floor_num)],
    ["Total floors", String(f.total_floors ?? "Unknown")],
    ["Bedrooms", String(f.bedroom_count ?? "Unknown")],
    ["Bathrooms", String(f.bathroom)],
    ["Balconies", String(f.balcony ?? "Unknown")],
    ["Furnishing", f.furnishing],
    ["Transaction", f.transaction],
    ["Ownership", f.ownership],
    ["Facing", f.facing],
  ];

  return (
    <div className="page">
      <main className="main-content result-card">
        <h1>Estimated price</h1>
        <div className="price-display" data-testid="price">{formatPrice(price)}</div>
        <dl className="details-grid">
          {details.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <p className="disclaimer">{DISCLAIMER}</p>
        <button type="button" className="btn btn--secondary" onClick={() => navigate("/")}>
          Predict another property
        </button>
      </main>
    </div>
  );
}

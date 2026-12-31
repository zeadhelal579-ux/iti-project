import PredictionForm from "../components/PredictionForm";

export default function HomePage() {
  return (
    <div className="page">
      <header className="hero">
        <h1>House Price Prediction</h1>
        <p>Enter the property details to get an estimated price.</p>
      </header>
      <main className="main-content">
        <PredictionForm />
        <section className="model-report">
          <h2>Model performance</h2>
          <p>Original Random Forest · 120 trees · Indian apartment listings</p>
          <div className="report-metrics">
            <div><strong>65,089</strong><span>Train + holdout listings</span></div>
            <div><strong>0.611</strong><span>Holdout R²</span></div>
            <div><strong>₹ 26.70 Lac</strong><span>Holdout mean absolute error</span></div>
          </div>
          <img src="/model-report/figures/holdout-actual-vs-predicted.png" alt="Holdout actual versus predicted listing price chart" loading="lazy" />
          <a className="btn btn--secondary" href="/model-report/house-price-results.pdf" target="_blank" rel="noreferrer">View full evaluation report</a>
        </section>
      </main>
    </div>
  );
}

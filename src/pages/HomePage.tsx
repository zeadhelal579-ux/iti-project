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
      </main>
    </div>
  );
}

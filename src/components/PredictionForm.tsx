import { useEffect, useState, type ChangeEvent, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { fetchLocations, predictPrice } from "../api/predictionClient";
import localLocations from "../assets/locations.json";
import samples from "../model/samples.json";
import {
  BOUNDS, DEFAULT_FORM, DISCLAIMER, FACING_OPTIONS, FURNISHING_OPTIONS, OWNERSHIP_OPTIONS, TRANSACTION_OPTIONS,
} from "../constants";
import type { FieldErrors, FormState, ResultState } from "../types/prediction";
import { toRequest, validateForm } from "../utils/validateForm";

const FIELD_ORDER: (keyof FormState)[] = ["location", "area_sqft", "floor_num", "total_floors", "bedroom_count", "bathroom", "balcony"];

export default function PredictionForm() {
  const navigate = useNavigate();
  const [locations, setLocations] = useState<string[]>(localLocations);
  const [form, setForm] = useState<FormState>({ location: localLocations[0] ?? "", ...DEFAULT_FORM });
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [sampleIndex, setSampleIndex] = useState("");

  // W-02: start from the bundled list, replace it with the API's list if it answers.
  useEffect(() => {
    let cancelled = false;
    fetchLocations()
      .then((list) => {
        if (cancelled || list.length === 0) return;
        setLocations(list);
        setForm((prev) => (list.includes(prev.location) ? prev : { ...prev, location: list[0] }));
      })
      .catch(() => {
        /* keep the bundled list; no message needed */
      });
    return () => {
      cancelled = true;
    };
  }, []);

  function handleChange(e: ChangeEvent<HTMLInputElement | HTMLSelectElement>) {
    const name = e.target.name as keyof FormState;
    const value = e.target.value;
    setForm((prev) => ({ ...prev, [name]: value }));
    setFieldErrors((prev) => {
      if (!prev[name]) return prev;
      const next = { ...prev };
      delete next[name];
      return next;
    });
  }

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (loading) return;
    setSubmitError(null);

    const errors = validateForm(form);
    setFieldErrors(errors);
    const firstInvalid = FIELD_ORDER.find((k) => errors[k]);
    if (firstInvalid) {
      document.getElementById(`field-${firstInvalid}`)?.focus();
      return;
    }

    setLoading(true);
    try {
      const request = toRequest(form);
      const { predicted_price } = await predictPrice(request);
      const state: ResultState = { price: predicted_price, formData: request };
      navigate("/result", { state });
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  const ariaFor = (name: keyof FormState) => ({
    id: `field-${name}`,
    name,
    "aria-invalid": fieldErrors[name] ? true : undefined,
    "aria-describedby": fieldErrors[name] ? `field-${name}-error` : undefined,
    onChange: handleChange,
  });
  const errorFor = (name: keyof FormState) =>
    fieldErrors[name] ? (
      <p className="field-error" id={`field-${name}-error`} role="alert">{fieldErrors[name]}</p>
    ) : null;

  const numberField = (name: "area_sqft" | "floor_num" | "total_floors" | "bedroom_count" | "bathroom" | "balcony", label: string, min: number, max: number, step: string) => (
    <div className="form-group">
      <label htmlFor={`field-${name}`}>{label}</label>
      <input type="number" inputMode="decimal" min={min} max={max} step={step} value={form[name]} {...ariaFor(name)} />
      {errorFor(name)}
    </div>
  );

  const selectField = (name: "furnishing" | "transaction" | "ownership" | "facing", label: string, options: readonly string[]) => (
    <div className="form-group">
      <label htmlFor={`field-${name}`}>{label}</label>
      <select value={form[name]} {...ariaFor(name)}>
        {options.map((o) => <option key={o} value={o}>{o}</option>)}
      </select>
    </div>
  );

  return (
    <form className="prediction-form" onSubmit={handleSubmit} noValidate>
      {submitError && <div className="error-message" role="alert">{submitError}</div>}

      <div className="form-group sample-picker">
        <label htmlFor="sample-property">Sample properties</label>
        <select id="sample-property" value={sampleIndex} onChange={event=>{
          setSampleIndex(event.target.value);
          if(event.target.value==="")return;
          const {label: _label,...property}=samples[Number(event.target.value)];
          setForm(Object.fromEntries(Object.entries(property).map(([name,value])=>[name,value===null?"":String(value)])) as unknown as FormState);
          setFieldErrors({});setSubmitError(null);
        }}>
          <option value="">Enter details manually</option>
          {samples.map((sample,index)=><option key={index} value={index}>{sample.label}</option>)}
        </select>
        <small>Sample properties evaluated by the original trained model.</small>
      </div>
      <fieldset>
        <legend>Location &amp; size</legend>
        <div className="form-group">
          <label htmlFor="field-location">Location</label>
          <select value={form.location} {...ariaFor("location")}>
            {locations.map((l) => <option key={l} value={l}>{l}</option>)}
          </select>
          {errorFor("location")}
        </div>
        <div className="form-group">
          <label htmlFor="field-area_type">Area type</label>
          <select value={form.area_type} {...ariaFor("area_type")}>
            <option value="carpet">Carpet area</option>
            <option value="super">Super area</option>
          </select>
        </div>
        {numberField("area_sqft", "Area (sqft)", BOUNDS.area.min, BOUNDS.area.max, "any")}
        {numberField("floor_num", "Floor (0 = ground, -1 = basement)", BOUNDS.floor.min, BOUNDS.floor.max, "1")}
        {numberField("total_floors", "Total floors (optional)", BOUNDS.totalFloors.min, BOUNDS.totalFloors.max, "1")}
      </fieldset>

      <fieldset>
        <legend>Property details</legend>
        {numberField("bedroom_count", "Bedrooms (optional, 0 = studio)", BOUNDS.bedrooms.min, BOUNDS.bedrooms.max, "1")}
        {numberField("bathroom", "Bathrooms", BOUNDS.bathroom.min, BOUNDS.bathroom.max, "1")}
        {numberField("balcony", "Balconies (optional)", BOUNDS.balcony.min, BOUNDS.balcony.max, "1")}
        {selectField("furnishing", "Furnishing", FURNISHING_OPTIONS)}
        {selectField("transaction", "Transaction", TRANSACTION_OPTIONS)}
        {selectField("ownership", "Ownership", OWNERSHIP_OPTIONS)}
        {selectField("facing", "Facing", FACING_OPTIONS)}
      </fieldset>

      <p className="disclaimer">{DISCLAIMER}</p>

      <button type="submit" className="btn btn--primary" disabled={loading} aria-busy={loading}>
        {loading ? (<><span className="spinner-small" aria-hidden="true" /> Predicting...</>) : "Predict"}
      </button>
    </form>
  );
}

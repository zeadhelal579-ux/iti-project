import { BOUNDS } from "../constants";
import type { FieldErrors, FormState, PredictionRequest } from "../types/prediction";

const INTEGER = /^-?\d+$/;

function intError(label: string, raw: string, min: number, max: number): string | undefined {
  const value = raw.trim();
  if (!INTEGER.test(value)) return `${label} must be a whole number between ${min} and ${max}`;
  const n = Number(value);
  return n < min || n > max ? `${label} must be a whole number between ${min} and ${max}` : undefined;
}

export function validateForm(form: FormState): FieldErrors {
  const errors: FieldErrors = {};
  if (!form.location.trim()) errors.location = "Choose a location";

  const area = Number(form.area_sqft);
  if (form.area_sqft.trim() === "" || !Number.isFinite(area) || area < BOUNDS.area.min || area > BOUNDS.area.max) {
    errors.area_sqft = `Area must be between ${BOUNDS.area.min} and ${BOUNDS.area.max} sqft`;
  }
  const floor = intError("Floor", form.floor_num, BOUNDS.floor.min, BOUNDS.floor.max);
  if (floor) errors.floor_num = floor;
  const bathroom = intError("Bathrooms", form.bathroom, BOUNDS.bathroom.min, BOUNDS.bathroom.max);
  if (bathroom) errors.bathroom = bathroom;
  const optionalFields = [
    ["bedroom_count", "Bedrooms", BOUNDS.bedrooms],
    ["total_floors", "Total floors", BOUNDS.totalFloors],
    ["balcony", "Balconies", BOUNDS.balcony],
  ] as const;
  for (const [field, label, { min, max }] of optionalFields) {
    if (form[field].trim()) {
      const error = intError(label, form[field], min, max);
      if (error) errors[field] = error;
    }
  }
  if (!floor && !errors.total_floors && form.total_floors.trim() && Number(form.floor_num) > Number(form.total_floors)) {
    errors.total_floors = "Total floors must be at least the property's floor number";
  }
  return errors;
}

/** Call only after validateForm() returned no errors. */
export function toRequest(form: FormState): PredictionRequest {
  const optionalNumber = (value: string) => value.trim() === "" ? null : Number(value);
  return {
    location: form.location,
    area_sqft: Number(form.area_sqft),
    area_type: form.area_type,
    bedroom_count: optionalNumber(form.bedroom_count),
    floor_num: Number(form.floor_num),
    total_floors: optionalNumber(form.total_floors),
    bathroom: Number(form.bathroom),
    balcony: optionalNumber(form.balcony),
    furnishing: form.furnishing,
    transaction: form.transaction,
    ownership: form.ownership,
    facing: form.facing,
  };
}

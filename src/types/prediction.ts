import type { AreaType, Facing, Furnishing, Ownership, Transaction } from "../constants";

export interface PredictionRequest {
  location: string;
  area_sqft: number;
  area_type: AreaType;
  bedroom_count: number | null;
  floor_num: number;
  total_floors: number | null;
  bathroom: number;
  balcony: number | null;
  furnishing: Furnishing;
  transaction: Transaction;
  ownership: Ownership;
  facing: Facing;
}

export interface PredictionResponse {
  predicted_price: number;
}

export interface LocationsResponse {
  locations: string[];
}

/** Passed from the form to the result page through the router (not stored anywhere). */
export interface ResultState {
  price: number;
  formData: PredictionRequest;
}

/** Form values as typed by the user: numbers stay strings until submit. */
export interface FormState {
  location: string;
  area_sqft: string;
  area_type: AreaType;
  bedroom_count: string;
  floor_num: string;
  total_floors: string;
  bathroom: string;
  balcony: string;
  furnishing: Furnishing;
  transaction: Transaction;
  ownership: Ownership;
  facing: Facing;
}

export type FieldErrors = Partial<Record<keyof FormState, string>>;

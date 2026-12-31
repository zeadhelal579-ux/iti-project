// Form options and bounds mirror the FastAPI request schema.

export const FURNISHING_OPTIONS = ["Furnished", "Semi-Furnished", "Unfurnished"] as const;
export const TRANSACTION_OPTIONS = ["New Property", "Resale"] as const;
export const OWNERSHIP_OPTIONS = ["Freehold", "Leasehold", "Co-operative Society", "Power Of Attorney"] as const;
// Exact dataset strings, including the odd spacing in "South -West".
export const FACING_OPTIONS = [
  "East", "West", "North", "South", "North - East", "North - West", "South - East", "South -West",
] as const;

export type Furnishing = (typeof FURNISHING_OPTIONS)[number];
export type Transaction = (typeof TRANSACTION_OPTIONS)[number];
export type Ownership = (typeof OWNERSHIP_OPTIONS)[number];
export type Facing = (typeof FACING_OPTIONS)[number];
export type AreaType = "carpet" | "super";

export const BOUNDS = {
  area: { min: 50, max: 50_000 },
  floor: { min: -1, max: 100 },
  bathroom: { min: 0, max: 10 },
  balcony: { min: 0, max: 10 },
  bedrooms: { min: 0, max: 10 },
  totalFloors: { min: 1, max: 150 },
} as const;

export const DEFAULT_FORM = {
  area_sqft: "1000",
  area_type: "carpet" as AreaType,
  bedroom_count: "",
  floor_num: "1",
  total_floors: "",
  bathroom: "1",
  balcony: "",
  furnishing: "Semi-Furnished" as Furnishing,
  transaction: "Resale" as Transaction,
  ownership: "Freehold" as Ownership,
  facing: "East" as Facing,
};

export const DISCLAIMER =
  "This is an estimate based on property listings in India, not an official valuation.";

export const LAKH = 100_000;
export const CRORE = 10_000_000;

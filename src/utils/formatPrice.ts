import { CRORE, LAKH } from "../constants";

/** 12_500_000 -> "₹ 1.25 Cr" | 4_200_000 -> "₹ 42.00 Lac" | 85_000 -> "₹ 85,000" */
export function formatPrice(price: number): string {
  if (!Number.isFinite(price) || price < 0) return "—";
  const rounded = Math.round(price * 100) / 100;           // round FIRST, then pick the unit
  const lacRounded = Number((rounded / LAKH).toFixed(2));
  if (rounded >= CRORE || lacRounded >= 100) {              // 9_999_999.99 must show as Cr, not "100.00 Lac"
    return `₹ ${(rounded / CRORE).toFixed(2)} Cr`;
  }
  if (rounded >= LAKH) return `₹ ${lacRounded.toFixed(2)} Lac`;
  return `₹ ${rounded.toLocaleString("en-IN")}`;
}

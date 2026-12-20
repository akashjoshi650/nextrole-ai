import { COUNTRIES } from "../../data/countries";

// Phone numbers are at most 15 digits in total including the country code
// (the international E.164 standard), so the local part is capped at 14.
export const MIN_PHONE_DIGITS = 6;
export const MAX_PHONE_DIGITS = 14;

export function findCountry(countryCode) {
  return COUNTRIES.find((c) => c.code === countryCode);
}

// Turns a country code + local digits into one international-format string,
// e.g. ("IN", "9876543210") -> "+919876543210".
export function toE164(countryCode, phone) {
  return `${findCountry(countryCode).dial}${phone}`;
}

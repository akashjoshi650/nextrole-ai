// Countries for the phone number dropdown on the login page.
// `code` is the ISO country code (unique, so it's used as the <option> value;
// dial codes are NOT unique: the US and Canada are both +1).
// `dial` is the international calling code.
// Add more countries here; the dropdown picks them up automatically.

export const COUNTRIES = [
  { code: "IN", name: "India", dial: "+91" },
  { code: "US", name: "United States", dial: "+1" },
  { code: "GB", name: "United Kingdom", dial: "+44" },
  { code: "CA", name: "Canada", dial: "+1" },
  { code: "AU", name: "Australia", dial: "+61" },
  { code: "DE", name: "Germany", dial: "+49" },
  { code: "FR", name: "France", dial: "+33" },
  { code: "AE", name: "United Arab Emirates", dial: "+971" },
  { code: "SG", name: "Singapore", dial: "+65" },
  { code: "JP", name: "Japan", dial: "+81" },
  { code: "NL", name: "Netherlands", dial: "+31" },
  { code: "NP", name: "Nepal", dial: "+977" },
];

export const DEFAULT_COUNTRY = "IN";

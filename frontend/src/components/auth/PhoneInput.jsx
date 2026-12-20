import { COUNTRIES } from "../../data/countries";
import Icon from "../Icon";
import { inputClass } from "./formStyles";
import { MAX_PHONE_DIGITS, findCountry } from "./phone";

// Country code dropdown + phone number box, used by login and signup.
// It's a "controlled" component: the parent owns the values and passes them in.
function PhoneInput({ id, countryCode, onCountryChange, phone, onPhoneChange, autoFocus }) {
  const country = findCountry(countryCode);

  function handlePhoneChange(event) {
    // Keep digits only, so "98765 43210" or "98765-43210" both work.
    onPhoneChange(event.target.value.replace(/\D/g, "").slice(0, MAX_PHONE_DIGITS));
  }

  return (
    <>
      <div className="flex gap-2">
        {/* A native <select> always shows the chosen option's FULL text in the
            closed box, which got cut off ("IN +91 — I"). So we show a short
            label ourselves and lay an invisible <select> on top of it: clicking
            still opens the real dropdown (with full country names), and keyboard
            and screen readers keep working because it's still a real <select>. */}
        <div
          className={`${inputClass} relative flex w-28! shrink-0 items-center justify-between gap-1 focus-within:border-blue-400 focus-within:ring-2 focus-within:ring-blue-100`}
        >
          <span>
            {country.code} {country.dial}
          </span>
          <Icon name="chevronDown" className="h-4 w-4 text-slate-500" />
          <select
            aria-label="Country code"
            value={countryCode}
            onChange={(e) => onCountryChange(e.target.value)}
            className="absolute inset-0 cursor-pointer opacity-0"
          >
            {COUNTRIES.map((c) => (
              <option key={c.code} value={c.code}>
                {c.name} ({c.dial})
              </option>
            ))}
          </select>
        </div>
        <input
          id={id}
          type="tel"
          inputMode="numeric"
          autoComplete="tel-national"
          value={phone}
          onChange={handlePhoneChange}
          className={`${inputClass} min-w-0 flex-1`}
          placeholder="Phone number"
          autoFocus={autoFocus}
        />
      </div>
      <span className="text-xs font-normal text-slate-400">
        We'll use {country.dial} {phone || "…"}
      </span>
    </>
  );
}

export default PhoneInput;

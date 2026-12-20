import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router";
import { useAuth } from "../../../context/AuthContext";
import { DEFAULT_COUNTRY } from "../../../data/countries";
import AuthCard from "../../auth/AuthCard";
import PhoneInput from "../../auth/PhoneInput";
import { MIN_PHONE_DIGITS, toE164 } from "../../auth/phone";
import { inputClass, labelClass, linkClass, submitClass } from "../../auth/formStyles";

const MIN_PASSWORD_LENGTH = 8;
const USERNAME_PATTERN = /^[a-z0-9_]{3,30}$/; // 3–30 chars: lowercase letters, digits, _
// Simple "x@y.z" check. The part before the first dot after @ can't contain a
// dot itself, so the regex engine never has to try many ways to split it.
const EMAIL_PATTERN = /^[^\s@]+@[^\s@.]+\.[^\s@]+$/;

const EMPTY_FORM = {
  firstName: "",
  lastName: "",
  username: "",
  email: "",
  phone: "", // digits only, without the country code
  password: "",
  confirmPassword: "",
};

// Returns { fieldName: "message" } for every invalid field (empty object = all good).
// These checks are for a friendly UI only: the server must check everything again,
// because anyone can skip the browser and call the API directly.
function validate(form) {
  const errors = {};
  if (!form.firstName.trim()) errors.firstName = "Enter your first name.";
  // Last name is optional: not everyone has one (many people use a single name).
  if (!USERNAME_PATTERN.test(form.username)) {
    errors.username = "3–30 characters: lowercase letters, numbers and _ only.";
  }
  if (!EMAIL_PATTERN.test(form.email.trim())) errors.email = "Enter a valid email address.";
  if (form.phone.length < MIN_PHONE_DIGITS) errors.phone = "Enter a valid phone number.";
  if (form.password.length < MIN_PASSWORD_LENGTH) {
    errors.password = `Use at least ${MIN_PASSWORD_LENGTH} characters.`;
  }
  if (!form.confirmPassword) {
    errors.confirmPassword = "Please confirm your password.";
  } else if (form.confirmPassword !== form.password) {
    errors.confirmPassword = "Password and confirm password don't match.";
  }
  return errors;
}

// Live check while typing: only complain once the user has started typing in
// "Confirm password", otherwise they'd see an error before doing anything.
function passwordMismatch(form) {
  return form.confirmPassword !== "" && form.confirmPassword !== form.password;
}

// Small red message under a field.
function FieldError({ message }) {
  if (!message) return null;
  return <span className="text-xs font-normal text-red-600">{message}</span>;
}

function SignupPage() {
  const { user, signup } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // One state object for the whole form instead of seven useState calls.
  const [form, setForm] = useState(EMPTY_FORM);
  const [countryCode, setCountryCode] = useState(DEFAULT_COUNTRY);
  const [fieldErrors, setFieldErrors] = useState({});
  const [error, setError] = useState(null); // errors from the server, e.g. "username taken"
  const [isSubmitting, setIsSubmitting] = useState(false);

  const redirectTo = location.state?.from || "/";

  // Shown live under "Confirm password". A submit error for that field wins.
  const confirmError =
    fieldErrors.confirmPassword ||
    (passwordMismatch(form) ? "Password and confirm password don't match." : undefined);
  const passwordsMatch = form.confirmPassword !== "" && !passwordMismatch(form);

  let confirmBorder = "";
  if (confirmError) confirmBorder = "border-red-300";
  else if (passwordsMatch) confirmBorder = "border-green-400";

  if (user) {
    return <Navigate to={redirectTo} replace />;
  }

  // Updates one field and clears its error as soon as you start fixing it.
  function updateField(name, value) {
    setForm((prev) => ({ ...prev, [name]: value }));
    setFieldErrors((prev) => ({ ...prev, [name]: undefined }));
  }

  // Shared props for plain text inputs: value + onChange + red border on error.
  function fieldProps(name) {
    return {
      value: form[name],
      onChange: (e) => updateField(name, e.target.value),
      "aria-invalid": Boolean(fieldErrors[name]),
      className: `${inputClass} ${fieldErrors[name] ? "border-red-300" : ""}`,
    };
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError(null);

    const errors = validate(form);
    setFieldErrors(errors);
    if (Object.keys(errors).length > 0) return; // stop: show the field errors

    setIsSubmitting(true);
    try {
      await signup({
        firstName: form.firstName.trim(),
        lastName: form.lastName.trim(),
        username: form.username,
        email: form.email.trim().toLowerCase(),
        phone: toE164(countryCode, form.phone),
        password: form.password, // confirmPassword is only for the form, never sent
      });
      // Account created. Go to login with a success message and the username
      // filled in, and keep `from` so login still returns you where you were.
      navigate("/login", {
        replace: true,
        state: { ...location.state, signedUpAs: form.username },
      });
    } catch (err) {
      setError(err.message);
      setIsSubmitting(false);
    }
  }

  return (
    <AuthCard
      title="Create your account"
      subtitle="Sign up to get jobs matched to your skills."
      footer={
        <>
          Already have an account?{" "}
          <Link to="/login" state={location.state} className={linkClass}>
            Log in
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <label className={labelClass}>
            First name
            <input type="text" autoComplete="given-name" autoFocus {...fieldProps("firstName")} />
            <FieldError message={fieldErrors.firstName} />
          </label>
          <label className={labelClass}>
            <span>
              Last name <span className="font-normal text-slate-400">(optional)</span>
            </span>
            <input type="text" autoComplete="family-name" {...fieldProps("lastName")} />
          </label>
        </div>

        <label className={labelClass}>
          Username
          <input
            type="text"
            autoComplete="username"
            placeholder="e.g. akki_dev"
            {...fieldProps("username")}
            // Lowercase as you type, so "Akki" and "akki" can't become two accounts.
            onChange={(e) => updateField("username", e.target.value.toLowerCase().trim())}
          />
          <FieldError message={fieldErrors.username} />
        </label>

        <label className={labelClass}>
          Email
          <input
            type="email"
            autoComplete="email"
            placeholder="you@example.com"
            {...fieldProps("email")}
          />
          <FieldError message={fieldErrors.email} />
        </label>

        <div className={labelClass}>
          <label htmlFor="signup-phone">Phone number</label>
          <PhoneInput
            id="signup-phone"
            countryCode={countryCode}
            onCountryChange={setCountryCode}
            phone={form.phone}
            onPhoneChange={(digits) => updateField("phone", digits)}
          />
          <FieldError message={fieldErrors.phone} />
        </div>

        <label className={labelClass}>
          Password
          <input
            type="password"
            autoComplete="new-password"
            placeholder={`At least ${MIN_PASSWORD_LENGTH} characters`}
            {...fieldProps("password")}
          />
          <FieldError message={fieldErrors.password} />
        </label>

        <label className={labelClass}>
          Confirm password
          <input
            type="password"
            autoComplete="new-password"
            {...fieldProps("confirmPassword")}
            aria-invalid={Boolean(confirmError)}
            className={`${inputClass} ${confirmBorder}`}
          />
          {confirmError ? (
            <FieldError message={confirmError} />
          ) : (
            passwordsMatch && (
              <span className="text-xs font-normal text-green-600">Passwords match.</span>
            )
          )}
        </label>

        {error && (
          <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
            {error}
          </p>
        )}

        <button type="submit" disabled={isSubmitting} className={submitClass}>
          {isSubmitting ? "Creating account…" : "Sign up"}
        </button>
      </form>
    </AuthCard>
  );
}

export default SignupPage;

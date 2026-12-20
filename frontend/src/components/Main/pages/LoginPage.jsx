import { useState } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router";
import { useAuth } from "../../../context/AuthContext";
import { DEFAULT_COUNTRY } from "../../../data/countries";
import AuthCard from "../../auth/AuthCard";
import PhoneInput from "../../auth/PhoneInput";
import { MIN_PHONE_DIGITS, toE164 } from "../../auth/phone";
import { inputClass, labelClass, linkClass, submitClass } from "../../auth/formStyles";

const LOGIN_METHODS = [
  { id: "username", label: "Username" },
  { id: "phone", label: "Phone number" },
];

function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  // Set by the signup page after an account is created.
  const signedUpAs = location.state?.signedUpAs;

  const [method, setMethod] = useState("username"); // "username" | "phone"
  const [username, setUsername] = useState(signedUpAs ?? "");
  const [countryCode, setCountryCode] = useState(DEFAULT_COUNTRY);
  const [phone, setPhone] = useState(""); // digits only, without the country code
  const [password, setPassword] = useState("");
  const [error, setError] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  // Where to go after logging in: the page you were sent away from, or Home.
  const redirectTo = location.state?.from || "/";

  // Already logged in? No reason to see this page.
  if (user) {
    return <Navigate to={redirectTo} replace />;
  }

  function switchMethod(nextMethod) {
    setMethod(nextMethod);
    setError(null); // an error about the other field would be confusing
  }

  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    setError(null);

    let identifier;
    if (method === "phone") {
      if (phone.length < MIN_PHONE_DIGITS) {
        setError("Please enter a valid phone number.");
        return;
      }
      // Send one international-format string, e.g. "+919876543210".
      identifier = toE164(countryCode, phone);
    } else {
      // Usernames are saved lowercase at signup, so match that here.
      identifier = username.trim().toLowerCase();
      if (!identifier) {
        setError("Please enter your username.");
        return;
      }
    }
    if (!password) {
      setError("Please enter your password.");
      return;
    }

    setIsSubmitting(true);
    try {
      // `method` tells the server which column to look in: "username" | "phone".
      await login(identifier, password, method);
      navigate(redirectTo, { replace: true });
    } catch (err) {
      setError(err.message);
      setIsSubmitting(false);
    }
  }

  return (
    <AuthCard
      title="Welcome to NextRole.ai"
      subtitle="Log in to see jobs matched to your profile."
      footer={
        <>
          Don't have an account?{" "}
          {/* Pass `state` along so signup can also send you back where you were */}
          <Link to="/signup" state={location.state} className={linkClass}>
            Sign up
          </Link>
        </>
      }
    >
      {signedUpAs && (
        <p role="status" className="mb-5 rounded-lg bg-green-50 px-3 py-2 text-sm text-green-700">
          Account created for <strong>{signedUpAs}</strong>. Log in to continue.
        </p>
      )}

      {/* Username / Phone switch (a "segmented control") */}
      <div
        role="tablist"
        aria-label="Log in with"
        className="mb-5 grid grid-cols-2 gap-1 rounded-lg bg-slate-100 p-1"
      >
        {LOGIN_METHODS.map((m) => (
          <button
            key={m.id}
            type="button"
            role="tab"
            aria-selected={method === m.id}
            onClick={() => switchMethod(m.id)}
            className={`rounded-md px-3 py-2 text-sm font-medium transition ${
              method === m.id
                ? "bg-white text-blue-600 shadow-sm"
                : "text-slate-500 hover:text-slate-700"
            }`}
          >
            {m.label}
          </button>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
        {method === "username" ? (
          <label className={labelClass}>
            Username
            <input
              type="text"
              autoComplete="username"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className={inputClass}
              placeholder="your username"
              autoFocus
            />
          </label>
        ) : (
          <div className={labelClass}>
            <label htmlFor="login-phone">Phone number</label>
            <PhoneInput
              id="login-phone"
              countryCode={countryCode}
              onCountryChange={setCountryCode}
              phone={phone}
              onPhoneChange={setPhone}
              autoFocus
            />
          </div>
        )}

        <label className={labelClass}>
          Password
          <input
            type="password"
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={inputClass}
            placeholder="••••••••"
          />
        </label>

        {error && (
          <p role="alert" className="rounded-lg bg-red-50 px-3 py-2 text-sm text-red-600">
            {error}
          </p>
        )}

        <button type="submit" disabled={isSubmitting} className={submitClass}>
          {isSubmitting ? "Logging in…" : "Log in"}
        </button>
      </form>
    </AuthCard>
  );
}

export default LoginPage;

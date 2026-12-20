import Icon from "../Icon";

// Shared layout for the login and signup pages: background blobs, a card,
// the logo, a title and subtitle. The form goes in `children`, and `footer`
// holds the "Don't have an account?" link.
function AuthCard({ title, subtitle, children, footer }) {
  return (
    <main className="relative flex min-h-screen items-center justify-center overflow-hidden bg-[#f5f7fb] px-4 py-12 text-slate-800">
      {/* Soft background blobs (same look as the 404 page) */}
      <div className="pointer-events-none absolute -left-24 -top-24 h-72 w-72 rounded-full bg-blue-200/40 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-24 -right-24 h-80 w-80 rounded-full bg-indigo-200/40 blur-3xl" />

      <div className="relative w-full max-w-md rounded-2xl border border-slate-200 bg-white/80 px-6 py-10 shadow-xl shadow-blue-100/50 backdrop-blur sm:px-10">
        <div className="mb-8 flex flex-col items-center text-center">
          <span className="flex h-14 w-14 items-center justify-center rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 text-white shadow-lg shadow-blue-300/50">
            <Icon name="sparkles" className="h-7 w-7" />
          </span>
          <h1 className="mt-4 text-2xl font-semibold text-slate-900">{title}</h1>
          <p className="mt-1 text-sm text-slate-500">{subtitle}</p>
        </div>

        {children}

        {footer && (
          <p className="mt-6 border-t border-slate-100 pt-6 text-center text-sm text-slate-500">
            {footer}
          </p>
        )}
      </div>
    </main>
  );
}

export default AuthCard;

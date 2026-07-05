import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useRegister } from "../hooks/useAuth";

export function Register() {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const register = useRegister();
  const navigate = useNavigate();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await register.mutateAsync({ email, password, full_name: fullName });
    navigate("/");
  }

  return (
    <div className="mx-auto max-w-sm px-8 py-12">
      <h1 className="mb-4 text-xl font-medium text-brand">Create your account</h1>
      <form onSubmit={handleSubmit} className="space-y-3">
        <div>
          <label htmlFor="full_name" className="mb-1 block text-xs text-text-secondary">
            Full name
          </label>
          <input
            id="full_name"
            required
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label htmlFor="email" className="mb-1 block text-xs text-text-secondary">
            Email
          </label>
          <input
            id="email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label htmlFor="password" className="mb-1 block text-xs text-text-secondary">
            Password
          </label>
          <input
            id="password"
            type="password"
            required
            minLength={8}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
          />
          <p className="mt-1 text-[11px] text-text-muted">At least 8 characters.</p>
        </div>
        {register.isError && <p className="text-xs text-red-600">Could not create account. Try a different email.</p>}
        <button
          type="submit"
          disabled={register.isPending}
          className="w-full rounded-md bg-brand py-2.5 text-sm text-white disabled:opacity-60"
        >
          {register.isPending ? "Creating account…" : "Create account"}
        </button>
      </form>
      <p className="mt-4 text-xs text-text-secondary">
        Already have an account?{" "}
        <Link to="/login" className="text-brand">
          Login
        </Link>
      </p>
    </div>
  );
}

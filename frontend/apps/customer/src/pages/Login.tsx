import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { useLogin } from "../hooks/useAuth";

export function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const login = useLogin();
  const navigate = useNavigate();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    await login.mutateAsync({ email, password });
    navigate("/");
  }

  return (
    <div className="mx-auto max-w-sm px-8 py-12">
      <h1 className="mb-4 text-xl font-medium text-brand">Login to GiftAura</h1>
      <form onSubmit={handleSubmit} className="space-y-3">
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
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="w-full rounded-md border border-border px-3 py-2 text-sm"
          />
        </div>
        {login.isError && <p className="text-xs text-red-600">Invalid email or password.</p>}
        <button
          type="submit"
          disabled={login.isPending}
          className="w-full rounded-md bg-brand py-2.5 text-sm text-white disabled:opacity-60"
        >
          {login.isPending ? "Logging in…" : "Login"}
        </button>
      </form>
      <p className="mt-4 text-xs text-text-secondary">
        New to GiftAura?{" "}
        <Link to="/register" className="text-brand">
          Create an account
        </Link>
      </p>
    </div>
  );
}

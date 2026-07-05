import { useState } from "react";
import { useNavigate } from "react-router-dom";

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
    <div className="flex min-h-screen items-center justify-center bg-surface-1">
      <div className="w-full max-w-sm rounded-xl border border-border bg-white p-8">
        <h1 className="mb-1 text-xl font-medium text-brand">GiftAura Admin</h1>
        <p className="mb-5 text-xs text-text-muted">Back-office login</p>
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
          {login.isError && (
            <p className="text-xs text-red-600">
              {login.error instanceof Error ? login.error.message : "Login failed"}
            </p>
          )}
          <button
            type="submit"
            disabled={login.isPending}
            className="w-full rounded-md bg-brand py-2.5 text-sm text-white disabled:opacity-60"
          >
            {login.isPending ? "Logging in…" : "Login"}
          </button>
        </form>
      </div>
    </div>
  );
}

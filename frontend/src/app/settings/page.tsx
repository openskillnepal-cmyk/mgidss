"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { AppShell } from "@/components/AppShell";
import { api, ApiError } from "@/lib/api";
import type { HealthStatus, UserProfile } from "@/types/api";

export default function SettingsPage() {
  const router = useRouter();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    async function init() {
      try {
        const [meRes, healthRes] = await Promise.all([api.me(), api.health()]);
        setUser(meRes);
        setHealth(healthRes);
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          router.replace("/login");
        }
      }
    }
    void init();
  }, [router]);

  async function handlePasswordSubmit(e: React.FormEvent) {
    e.preventDefault();
    setStatusMessage(null);
    setErrorMessage(null);
    setSaving(true);
    try {
      const res = await api.changePassword(currentPassword, newPassword);
      setStatusMessage(res.message);
      setCurrentPassword("");
      setNewPassword("");
    } catch (err) {
      setErrorMessage(err instanceof Error ? err.message : "Unable to update password.");
    } finally {
      setSaving(false);
    }
  }

  if (!user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Loading settings...
      </div>
    );
  }

  return (
    <AppShell user={user}>
      <div className="max-w-2xl space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">System Settings</h1>
          <p className="text-sm text-slate-600">
            Administrator security and live backend/database health status.
          </p>
        </div>

        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="text-base font-semibold text-slate-900">Service Health</h2>
          {health ? (
            <dl className="mt-3 grid grid-cols-2 gap-3 text-sm">
              <div>
                <dt className="text-slate-500">API Status</dt>
                <dd className="font-medium text-emerald-700">{health.status}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Database</dt>
                <dd className="font-medium text-emerald-700">{health.database}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Environment</dt>
                <dd className="font-medium text-slate-900">{health.environment}</dd>
              </div>
              <div>
                <dt className="text-slate-500">Role</dt>
                <dd className="font-medium text-slate-900">{user.role}</dd>
              </div>
            </dl>
          ) : (
            <p className="mt-2 text-sm text-slate-500">Checking service health...</p>
          )}
        </section>

        <section className="rounded-lg border border-slate-200 bg-white p-5">
          <h2 className="text-base font-semibold text-slate-900">Change Administrator Password</h2>
          <form onSubmit={handlePasswordSubmit} className="mt-4 space-y-4">
            {statusMessage && (
              <div className="rounded-md border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-800">
                {statusMessage}
              </div>
            )}
            {errorMessage && (
              <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                {errorMessage}
              </div>
            )}
            <div>
              <label htmlFor="current-pw" className="mb-1 block text-sm font-medium text-slate-700">
                Current Password
              </label>
              <input
                id="current-pw"
                type="password"
                required
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="new-pw" className="mb-1 block text-sm font-medium text-slate-700">
                New Password (minimum 10 characters)
              </label>
              <input
                id="new-pw"
                type="password"
                required
                minLength={10}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <button
              type="submit"
              disabled={saving}
              className="rounded-md bg-blue-900 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
            >
              {saving ? "Updating..." : "Update Password"}
            </button>
          </form>
        </section>
      </div>
    </AppShell>
  );
}

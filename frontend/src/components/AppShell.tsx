"use client";

import React from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BookOpen,
  Bot,
  Database,
  FolderKanban,
  LayoutDashboard,
  LogOut,
  Settings,
  ShoppingBag,
  ShieldCheck,
} from "lucide-react";
import { api } from "@/lib/api";
import type { UserProfile } from "@/types/api";

interface AppShellProps {
  user: UserProfile;
  children: React.ReactNode;
}

const NAV_ITEMS = [
  { href: "/", label: "Dashboard", icon: LayoutDashboard, active: true },
  { href: "/projects", label: "Research Projects", icon: FolderKanban, active: true },
  { href: "/sources", label: "Data Sources & Evidence", icon: Database, active: true },
  { href: "/research", label: "AI Research", icon: Bot, milestone: "M4" },
  { href: "/publications", label: "Publications", icon: BookOpen, milestone: "M6" },
  { href: "/sales", label: "Sales and Orders", icon: ShoppingBag, milestone: "M7" },
  { href: "/settings", label: "Settings", icon: Settings, active: true },
];

export function AppShell({ user, children }: AppShellProps) {
  const pathname = usePathname();
  const router = useRouter();

  async function handleLogout() {
    try {
      await api.logout();
    } finally {
      router.push("/login");
    }
  }

  return (
    <div className="flex min-h-screen bg-slate-50 text-slate-900">
      <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white md:flex">
        <div className="flex items-center gap-2.5 border-b border-slate-200 px-5 py-4">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-900 text-white">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <div className="text-sm font-bold tracking-tight text-slate-900">MGIDSS</div>
            <div className="text-xs text-slate-500">Governance Intelligence</div>
          </div>
        </div>

        <nav className="flex-1 space-y-1 p-3" aria-label="Primary Navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isCurrent = pathname === item.href;
            if (item.milestone) {
              return (
                <div
                  key={item.href}
                  title={`Scheduled for Milestone ${item.milestone}`}
                  className="flex items-center justify-between rounded-md px-3 py-2 text-sm text-slate-400"
                >
                  <span className="flex items-center gap-2.5">
                    <Icon className="h-4 w-4" />
                    {item.label}
                  </span>
                  <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-medium text-slate-500">
                    {item.milestone}
                  </span>
                </div>
              );
            }
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium transition-colors ${
                  isCurrent
                    ? "bg-blue-50 text-blue-900"
                    : "text-slate-700 hover:bg-slate-100 hover:text-slate-900"
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 p-4">
          <div className="mb-3">
            <div className="truncate text-sm font-medium text-slate-900">{user.full_name}</div>
            <div className="truncate text-xs text-slate-500">{user.email}</div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <LogOut className="h-4 w-4" />
            Sign Out
          </button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-200 bg-white px-6 py-3 md:hidden">
          <span className="text-sm font-bold text-slate-900">MGIDSS</span>
          <button
            type="button"
            onClick={handleLogout}
            className="rounded border border-slate-200 px-2.5 py-1 text-xs font-medium text-slate-700"
          >
            Sign Out
          </button>
        </header>
        <main className="flex-1 p-6 lg:p-8">{children}</main>
      </div>
    </div>
  );
}

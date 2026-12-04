"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity, ArrowUpRight, Bell, CheckCircle2, ChevronDown,
  Compass, FileCheck2, Globe2, LayoutDashboard, LockKeyhole,
  LogOut, MapPin, Menu, Search, ShieldCheck, Sparkles, Users, X
} from "lucide-react";

type Experience = {
  id: string;
  title: string;
  slug: string;
  summary: string;
  status: string;
  verification_status: string;
  destination_id: string;
  description?: string | null;
  source_urls: string[];
  destination: {
    id: string;
    name: string;
    country: string;
    region?: string | null;
  };
};

type AdminUser = {
  email: string;
  role: string;
};

const navigation = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Destinations", icon: MapPin },
  { label: "Experiences", icon: Compass },
  { label: "Content review", icon: FileCheck2 },
  { label: "Users & roles", icon: Users },
  { label: "Analytics", icon: Activity },
];

export default function Home() {
  const [active, setActive] = useState("Overview");
  const [query, setQuery] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);
  const [user, setUser] = useState<AdminUser | null>(null);
  const [experiences, setExperiences] = useState<Experience[]>([]);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [editing, setEditing] = useState<Experience | null>(null);
  const [saving, setSaving] = useState(false);
  const [reviewConfirmed, setReviewConfirmed] = useState(false);
  const [reviewBusy, setReviewBusy] = useState(false);
  const [editForm, setEditForm] = useState({
    title: "", slug: "", summary: "", description: "",
    destination_id: "", source_urls: "",
  });


  const loadCatalogue = useCallback(async () => {
    const response = await fetch("/api/management/experiences", {
      cache: "no-store",
    });
    if (response.status === 401) {
      setUser(null);
      return;
    }
    if (!response.ok) throw new Error("Could not load the experience catalogue.");
    const data = await response.json();
    setExperiences(Array.isArray(data) ? data : data.items ?? []);
  }, []);

  const checkSession = useCallback(async () => {
    try {
      const response = await fetch("/api/auth/me", { cache: "no-store" });
      if (!response.ok) {
        setUser(null);
        return;
      }
      const account = await response.json();
      setUser(account);
      await loadCatalogue();
    } catch {
      setError("Could not connect to the backend. Check that the API is running.");
    } finally {
      setLoading(false);
    }
  }, [loadCatalogue]);

  useEffect(() => {
    const timer = window.setTimeout(() => { void checkSession(); }, 0);
    return () => window.clearTimeout(timer);
  }, [checkSession]);

  async function handleLogin(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Login failed.");
      const accountResponse = await fetch("/api/auth/me", { cache: "no-store" });
      if (!accountResponse.ok) throw new Error("Could not load your account.");
      setUser(await accountResponse.json());
      setPassword("");
      await loadCatalogue();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setBusy(false);
    }
  }


  function startEditing(item: Experience) {
    setEditing(item);
    setReviewConfirmed(false);
    setEditForm({
      title: item.title,
      slug: item.slug,
      summary: item.summary,
      description: item.description ?? "",
      destination_id: item.destination_id,
      source_urls: (item.source_urls ?? []).join("\n"),
    });
    setError("");
  }

  async function saveExperience(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!editing) return;
    setSaving(true);
    setError("");

    try {
      const response = await fetch(
        `/api/management/experiences/${editing.id}`,
        {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            ...editForm,
            source_urls: editForm.source_urls.split(/\\r?\\n/).map((url) => url.trim()).filter(Boolean),
          }),
        }
      );
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Could not save experience.");
      setEditing(null);
      await loadCatalogue();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setSaving(false);
    }
  }

  async function runReviewAction(action: "verify" | "publish" | "unpublish") {
    if (!editing) return;

    if (action === "verify" && !reviewConfirmed) {
      setError("Confirm that you have reviewed the content and its sources first.");
      return;
    }

    setReviewBusy(true);
    setError("");

    try {
      const response = await fetch(
        `/api/management/experiences/${editing.id}/${action}`,
        {
          method: "POST",
          headers: action === "verify" ? { "Content-Type": "application/json" } : {},
          body: action === "verify"
            ? JSON.stringify({
                confirmed: reviewConfirmed,
                notes: "Reviewer confirmed that the experience content and listed sources were reviewed.",
              })
            : undefined,
        }
      );
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || `Could not ${action} this experience.`);
      }

      setEditing(data);
      setReviewConfirmed(false);
      await loadCatalogue();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Review action failed.");
    } finally {
      setReviewBusy(false);
    }
  }

  async function handleLogout() {
    await fetch("/api/auth/logout", { method: "POST" });
    setUser(null);
    setExperiences([]);
    setActive("Overview");
  }

  const filtered = useMemo(() => experiences.filter((item) =>
    `${item.title} ${item.destination?.name ?? ""}`
      .toLowerCase().includes(query.toLowerCase())
  ), [experiences, query]);

  const destinations = new Set(experiences.map((item) => item.destination_id)).size;
  const awaiting = experiences.filter((item) =>
    item.verification_status !== "verified"
  ).length;
  const verified = experiences.filter((item) =>
    item.verification_status === "verified"
  ).length;
  const published = experiences.filter((item) =>
    item.status === "published"
  ).length;
  const readiness = experiences.length
    ? Math.round((published / experiences.length) * 100)
    : 0;

  if (loading) {
    return <main className="flex min-h-screen items-center justify-center bg-[#f7f6fb] text-sm text-[#777181]">Loading Infinity Experience…</main>;
  }

  if (!user) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-[#f7f6fb] p-5 text-[#201b2b]">
        <form onSubmit={handleLogin} className="w-full max-w-md rounded-3xl border border-[#eeeaf4] bg-white p-8 shadow-xl shadow-purple-950/5">
          <div className="mb-7 flex items-center gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-[#6734bd] to-[#9b6ce4] text-3xl font-bold text-white">∞</div>
            <div><p className="text-lg font-bold">infinity experience</p><p className="text-[10px] font-semibold uppercase tracking-[.19em] text-[#8b8498]">by Yada · Admin</p></div>
          </div>
          <div className="mb-6">
            <h1 className="text-2xl font-bold">Welcome back.</h1>
            <p className="mt-2 text-sm text-[#898394]">Sign in to manage your platform.</p>
          </div>
          <label className="mb-2 block text-xs font-semibold">Email address</label>
          <input type="email" required autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} className="mb-4 w-full rounded-xl border border-[#eeeaf4] px-4 py-3 text-sm outline-none focus:border-[#9b79ce]" placeholder="you@example.com"/>
          <label className="mb-2 block text-xs font-semibold">Password</label>
          <input type="password" required autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} className="mb-4 w-full rounded-xl border border-[#eeeaf4] px-4 py-3 text-sm outline-none focus:border-[#9b79ce]" placeholder="Your password"/>
          {error && <p role="alert" className="mb-4 rounded-xl bg-red-50 p-3 text-xs text-red-700">{error}</p>}
          <button disabled={busy} className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#6734bd] px-4 py-3 text-sm font-semibold text-white transition hover:bg-[#5527a4] disabled:opacity-60">
            <LockKeyhole size={16}/>{busy ? "Signing in…" : "Sign in"}
          </button>
          <p className="mt-5 text-center text-[10px] text-[#aaa3b5]">INFINITY EXPERIENCE · A YADA PRODUCT</p>
        </form>
      </main>
    );
  }

  return (
    <div className="min-h-screen bg-[#f7f6fb] text-[#201b2b]">
      <aside className={`${menuOpen ? "translate-x-0" : "-translate-x-full"} fixed inset-y-0 left-0 z-30 flex w-64 flex-col border-r border-[#eeeaf4] bg-white transition-transform duration-200 lg:translate-x-0`}>
        <div className="flex h-20 items-center justify-between border-b border-[#f0edf5] px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-[#6734bd] to-[#9b6ce4] text-2xl font-bold text-white">∞</div>
            <div><p className="text-[15px] font-bold tracking-tight">infinity experience</p><p className="text-[10px] font-semibold uppercase tracking-[.19em] text-[#8b8498]">by Yada</p></div>
          </div>
          <button onClick={() => setMenuOpen(false)} className="lg:hidden"><X size={19}/></button>
        </div>
        <div className="px-4 pt-7">
          <p className="mb-3 px-3 text-[10px] font-bold uppercase tracking-[.17em] text-[#aaa3b5]">Workspace</p>
          <nav className="space-y-1">
            {navigation.map(({ label, icon: Icon }) => (
              <button key={label} onClick={() => { setActive(label); setMenuOpen(false); }} className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-[13px] font-medium transition ${active === label ? "bg-[#f1eafb] text-[#6334ad]" : "text-[#777181] hover:bg-[#f8f6fb]"}`}>
                <Icon size={17} strokeWidth={1.8}/>{label}
                {label === "Content review" && <span className="ml-auto rounded-full bg-[#fff1d9] px-2 py-0.5 text-[10px] font-bold text-[#a66a13]">{awaiting}</span>}
              </button>
            ))}
          </nav>
        </div>
        <div className="mt-auto p-4">
          <div className="rounded-2xl bg-[#f7f4fc] p-4">
            <div className="mb-2 flex items-center gap-2 text-[#7042b7]"><Sparkles size={16}/><span className="text-xs font-bold">Your platform</span></div>
            <p className="text-xs leading-5 text-[#777181]">Build, curate and share extraordinary virtual journeys.</p>
            <div className="mt-4 h-1.5 overflow-hidden rounded-full bg-[#e7dff2]"><div className="h-full rounded-full bg-[#7950bc]" style={{ width: `${readiness}%` }}/></div>
            <p className="mt-2 text-[10px] text-[#91899c]">{readiness}% of experiences published</p>
          </div>
          <button onClick={handleLogout} className="mt-4 flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm text-[#777181] hover:bg-[#f8f6fb]"><LogOut size={17}/> Sign out</button>
        </div>
      </aside>

      {menuOpen && <button aria-label="Close menu" onClick={() => setMenuOpen(false)} className="fixed inset-0 z-20 bg-black/20 lg:hidden"/>}

      <main className="min-h-screen lg:ml-64">
        <header className="sticky top-0 z-10 flex h-20 items-center justify-between border-b border-[#eeeaf4] bg-white/90 px-5 backdrop-blur-md sm:px-8">
          <div className="flex items-center gap-3">
            <button onClick={() => setMenuOpen(true)} className="lg:hidden"><Menu size={21}/></button>
            <div><p className="text-xs text-[#91899c]">Workspace / {active}</p><h1 className="mt-0.5 text-lg font-bold tracking-tight">{active}</h1></div>
          </div>
          <div className="flex items-center gap-3">
            <button onClick={() => void loadCatalogue()} title="Refresh catalogue" className="rounded-xl border border-[#eeeaf4] p-2.5 text-[#777181]"><Bell size={17}/></button>
            <div className="hidden items-center gap-2.5 border-l border-[#eeeaf4] pl-4 sm:flex">
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-[#eee6fa] text-xs font-bold text-[#6734bd]">SA</div>
              <div><p className="text-xs font-semibold">{user.email}</p><p className="text-[10px] text-[#91899c]">{user.role.replaceAll("_", " ")}</p></div>
              <ChevronDown size={14} className="text-[#91899c]"/>
            </div>
          </div>
        </header>

        <div className="mx-auto max-w-[1440px] p-5 sm:p-8">
          {active === "Overview" && (
            <>
          <div className="mb-7 flex flex-wrap items-start justify-between gap-4">
            <div><p className="text-sm text-[#777181]">Welcome to your workspace</p><h2 className="mt-1 text-2xl font-bold tracking-tight">Your world, in one place.</h2><p className="mt-2 text-sm text-[#898394]">Live data from your Infinity Experience catalogue.</p></div>
            <button onClick={() => setActive("Experiences")} className="flex items-center gap-2 rounded-xl bg-[#6734bd] px-4 py-3 text-xs font-semibold text-white shadow-lg shadow-purple-200 transition hover:bg-[#5527a4]"><Compass size={16}/> Manage experiences</button>
          </div>

          {error && <p role="alert" className="mb-5 rounded-xl bg-red-50 p-3 text-xs text-red-700">{error}</p>}

          <div className="mb-7 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            {[
              { label: "Destinations", value: String(destinations), note: "Represented in experiences", icon: Globe2, color: "purple" },
              { label: "Experiences", value: String(experiences.length), note: "Live database records", icon: Compass, color: "green" },
              { label: "Awaiting review", value: String(awaiting), note: "Not yet verified", icon: FileCheck2, color: "amber" },
              { label: "Published", value: String(published), note: "Visible to visitors", icon: CheckCircle2, color: "blue" },
            ].map((stat) => (
              <div key={stat.label} className="rounded-2xl border border-[#eeeaf4] bg-white p-5 shadow-sm">
                <div className="flex items-center justify-between"><p className="text-xs font-medium text-[#898394]">{stat.label}</p><span className={`rounded-xl p-2 ${stat.color === "purple" ? "bg-[#f1eafb] text-[#7042b7]" : stat.color === "green" ? "bg-[#e9f5ed] text-[#398653]" : stat.color === "amber" ? "bg-[#fff4df] text-[#b47b24]" : "bg-[#eaf2fc] text-[#477eb7]"}`}><stat.icon size={17}/></span></div>
                <p className="mt-4 text-3xl font-bold tracking-tight">{stat.value}</p><p className="mt-1 text-[11px] text-[#a19aaa]">{stat.note}</p>
              </div>
            ))}
          </div>

          <div className="mb-7 grid gap-5 xl:grid-cols-[1.55fr_1fr]">
            <section className="overflow-hidden rounded-2xl bg-gradient-to-br from-[#49217f] via-[#6535a8] to-[#8055bf] p-6 text-white sm:p-7">
              <span className="rounded-full border border-white/20 bg-white/10 px-3 py-1 text-[10px] font-semibold uppercase tracking-wider">Your first collection</span>
              <h3 className="mt-5 max-w-sm text-2xl font-bold leading-tight">Uganda. A thousand stories waiting to be explored.</h3>
              <p className="mt-3 max-w-md text-xs leading-6 text-white/75">Your catalogue is connected. Review content and prepare experiences for publication.</p>
              <button onClick={() => setActive("Experiences")} className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-4 py-3 text-xs font-bold text-[#59318f] hover:bg-[#f3edfb]">Explore catalogue <ArrowUpRight size={15}/></button>
            </section>
            <section className="rounded-2xl border border-[#eeeaf4] bg-white p-6">
              <div className="flex items-center justify-between"><h3 className="text-sm font-bold">Content readiness</h3><ShieldCheck size={18} className="text-[#7042b7]"/></div>
              <div className="mt-6 flex items-end justify-between"><span className="text-3xl font-bold">{readiness}%</span><span className="text-[11px] text-[#91899c]">Published</span></div>
              <div className="mt-3 h-2 overflow-hidden rounded-full bg-[#f0edf5]"><div className="h-full rounded-full bg-[#398653]" style={{ width: `${readiness}%` }}/></div>
              <div className="mt-5 space-y-3 text-xs">
                <div className="flex justify-between"><span className="text-[#777181]">Awaiting verification</span><strong>{awaiting}</strong></div>
                <div className="flex justify-between"><span className="text-[#777181]">Verified experiences</span><strong>{verified}</strong></div>
                <div className="flex justify-between"><span className="text-[#777181]">Published experiences</span><strong>{published}</strong></div>
              </div>
            </section>
          </div>


            </>
          )}

          {editing && (
            <section className="mb-7 rounded-2xl border border-[#e7ddf4] bg-white p-6 shadow-sm">
              <div className="mb-5 flex items-center justify-between">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-wider text-[#7042b7]">Content editor</p>
                  <h3 className="mt-1 text-lg font-bold">Edit experience</h3>
                </div>
                <button type="button" onClick={() => setEditing(null)} className="rounded-lg p-2 hover:bg-[#f7f4fc]"><X size={18}/></button>
              </div>
              <form onSubmit={saveExperience} className="space-y-4">
                <div className="grid gap-4 md:grid-cols-2">
                  <label className="block text-xs font-semibold">Title
                    <input required minLength={3} maxLength={200} value={editForm.title} onChange={(e) => setEditForm({...editForm, title:e.target.value})} className="mt-2 w-full rounded-xl border border-[#eeeaf4] p-3 text-sm font-normal"/>
                  </label>
                  <label className="block text-xs font-semibold">URL slug
                    <input required pattern="[a-z0-9]+(?:-[a-z0-9]+)*" value={editForm.slug} onChange={(e) => setEditForm({...editForm, slug:e.target.value})} className="mt-2 w-full rounded-xl border border-[#eeeaf4] p-3 text-sm font-normal"/>
                  </label>
                </div>
                <label className="block text-xs font-semibold">Short summary
                  <textarea required minLength={10} maxLength={500} rows={2} value={editForm.summary} onChange={(e) => setEditForm({...editForm, summary:e.target.value})} className="mt-2 w-full rounded-xl border border-[#eeeaf4] p-3 text-sm font-normal"/>
                </label>
                <label className="block text-xs font-semibold">Full description
                  <textarea rows={5} value={editForm.description} onChange={(e) => setEditForm({...editForm, description:e.target.value})} className="mt-2 w-full rounded-xl border border-[#eeeaf4] p-3 text-sm font-normal"/>
                </label>
                <label className="block text-xs font-semibold">Destination
                  <select required value={editForm.destination_id} onChange={(e) => setEditForm({...editForm, destination_id:e.target.value})} className="mt-2 w-full rounded-xl border border-[#eeeaf4] bg-white p-3 text-sm font-normal">
                    {[...new Map(experiences.map((item) => [item.destination_id, item.destination])).entries()].map(([id, destination]) => (
                      <option key={id} value={id}>{destination.name}</option>
                    ))}
                  </select>
                </label>
                <label className="block text-xs font-semibold">Source URLs
                  <textarea rows={3} value={editForm.source_urls} onChange={(e) => setEditForm({...editForm, source_urls:e.target.value})} placeholder="One reference URL per line" className="mt-2 w-full rounded-xl border border-[#eeeaf4] p-3 text-sm font-normal"/>
                </label>
                <div className="flex justify-end gap-3 border-t border-[#f0edf5] pt-4">
                  <button type="button" onClick={() => setEditing(null)} className="rounded-xl border border-[#eeeaf4] px-4 py-3 text-xs font-semibold">Cancel</button>
                  <button type="submit" disabled={saving} className="rounded-xl bg-[#6734bd] px-5 py-3 text-xs font-semibold text-white disabled:opacity-60">{saving ? "Saving..." : "Save changes"}</button>
                </div>
              </form>

              <div className="mt-6 border-t border-[#f0edf5] pt-5">
                <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h4 className="text-sm font-bold">Content review</h4>
                    <p className="mt-1 text-xs text-[#91899c]">
                      Inspect the claims and supporting references before approval.
                    </p>
                  </div>
                  <span className="rounded-full bg-[#f1eafb] px-3 py-1 text-[10px] font-semibold text-[#7042b7]">
                    {editing.verification_status.replaceAll("_", " ")}
                  </span>
                </div>

                <div className="mb-4 rounded-xl bg-[#fbfaff] p-4">
                  <p className="mb-2 text-xs font-semibold">Supporting sources</p>
                  {editForm.source_urls.split(/\\r?\\n/).map((url) => url.trim()).filter(Boolean).length === 0 ? (
                    <p className="text-xs text-[#a66a13]">No source URLs added yet. Save the experience with references before verification.</p>
                  ) : (
                    <ul className="space-y-2">
                      {editForm.source_urls.split(/\\r?\\n/).map((url) => url.trim()).filter(Boolean).map((url) => (
                        <li key={url}>
                          <a href={url} target="_blank" rel="noopener noreferrer" className="break-all text-xs text-[#7042b7] underline">
                            {url}
                          </a>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>

                {(user?.role === "super_admin" || user?.role === "admin") && editing.verification_status !== "verified" && (
                  <div className="mb-4 rounded-xl border border-[#eeeaf4] p-4">
                    <label className="flex items-start gap-3 text-xs leading-5">
                      <input
                        type="checkbox"
                        checked={reviewConfirmed}
                        onChange={(e) => setReviewConfirmed(e.target.checked)}
                        className="mt-1"
                      />
                      <span>I have opened and reviewed the sources, checked the factual claims in the description, and confirmed that the content is accurate and suitable for publication.</span>
                    </label>
                  </div>
                )}

                <div className="flex flex-wrap gap-3">
                  {(user?.role === "super_admin" || user?.role === "admin") && editing.verification_status !== "verified" && (
                    <button
                      type="button"
                      disabled={reviewBusy || !reviewConfirmed || !editForm.source_urls.trim()}
                      onClick={() => runReviewAction("verify")}
                      className="rounded-xl bg-[#398653] px-4 py-3 text-xs font-semibold text-white disabled:cursor-not-allowed disabled:opacity-40"
                    >
                      {reviewBusy ? "Processing..." : "Confirm review & verify"}
                    </button>
                  )}

                  {(user?.role === "super_admin" || user?.role === "admin") && editing.verification_status === "verified" && editing.status !== "published" && (
                    <button
                      type="button"
                      disabled={reviewBusy}
                      onClick={() => runReviewAction("publish")}
                      className="rounded-xl bg-[#6734bd] px-4 py-3 text-xs font-semibold text-white disabled:opacity-50"
                    >
                      {reviewBusy ? "Processing..." : "Publish experience"}
                    </button>
                  )}

                  {(user?.role === "super_admin" || user?.role === "admin") && editing.status === "published" && (
                    <button
                      type="button"
                      disabled={reviewBusy}
                      onClick={() => runReviewAction("unpublish")}
                      className="rounded-xl border border-red-200 px-4 py-3 text-xs font-semibold text-red-700 disabled:opacity-50"
                    >
                      {reviewBusy ? "Processing..." : "Unpublish experience"}
                    </button>
                  )}
                </div>
              </div>
            </section>
          )}

          {active === "Content review" && (
            <section className="space-y-6">
              <div>
                <p className="text-sm text-[#777181]">Quality control workspace</p>
                <h2 className="mt-1 text-2xl font-bold">Review your experiences</h2>
                <p className="mt-2 text-sm text-[#898394]">Check supporting sources and factual claims before approving content for publication.</p>
              </div>

              <div className="grid gap-4 sm:grid-cols-3">
                {[
                  { label: "Awaiting review", count: awaiting, color: "text-[#b47b24]", bg: "bg-[#fff4df]" },
                  { label: "Verified", count: verified, color: "text-[#398653]", bg: "bg-[#e9f5ed]" },
                  { label: "Published", count: published, color: "text-[#477eb7]", bg: "bg-[#eaf2fc]" },
                ].map((item) => (
                  <div key={item.label} className="rounded-2xl border border-[#eeeaf4] bg-white p-5">
                    <span className={`rounded-lg px-2.5 py-1 text-xs font-semibold ${item.bg} ${item.color}`}>{item.label}</span>
                    <p className="mt-4 text-3xl font-bold">{item.count}</p>
                    <p className="mt-1 text-xs text-[#91899c]">Experiences</p>
                  </div>
                ))}
              </div>

              {[
                {
                  title: "Awaiting review",
                  description: "These experiences need source and factual checks.",
                  items: filtered.filter((item) => item.verification_status !== "verified" && item.status !== "published"),
                },
                {
                  title: "Verified, not published",
                  description: "Approved experiences ready for the publication decision.",
                  items: filtered.filter((item) => item.verification_status === "verified" && item.status !== "published"),
                },
                {
                  title: "Published",
                  description: "Experiences currently available to visitors.",
                  items: filtered.filter((item) => item.status === "published"),
                },
              ].map((group) => (
                <section key={group.title} className="rounded-2xl border border-[#eeeaf4] bg-white">
                  <div className="border-b border-[#f0edf5] p-5">
                    <h3 className="text-sm font-bold">{group.title} <span className="ml-2 text-[#91899c]">({group.items.length})</span></h3>
                    <p className="mt-1 text-xs text-[#91899c]">{group.description}</p>
                  </div>
                  {group.items.length === 0 ? (
                    <p className="p-6 text-xs text-[#91899c]">No experiences in this section.</p>
                  ) : (
                    <div className="divide-y divide-[#f3f0f6]">
                      {group.items.map((item) => (
                        <button key={item.id} type="button" onClick={() => startEditing(item)} className="flex w-full flex-wrap items-center justify-between gap-3 p-5 text-left transition hover:bg-[#fcfbfe]">
                          <span>
                            <span className="block text-xs font-semibold text-[#7042b7]">{item.title}</span>
                            <span className="mt-1 block text-[11px] text-[#91899c]">{item.destination?.name ?? "Destination unavailable"}</span>
                          </span>
                          <span className="flex items-center gap-3">
                            <span className="text-[10px] text-[#91899c]">{item.verification_status.replaceAll("_", " ")}</span>
                            <span className="rounded-lg bg-[#f1eafb] px-3 py-2 text-[10px] font-semibold text-[#7042b7]">Review experience →</span>
                          </span>
                        </button>
                      ))}
                    </div>
                  )}
                </section>
              ))}
            </section>
          )}

          {(active === "Overview" || active === "Experiences") && (
          <section className="rounded-2xl border border-[#eeeaf4] bg-white">
            <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#f0edf5] p-5 sm:px-6">
              <div><h3 className="text-sm font-bold">Experience catalogue</h3><p className="mt-1 text-xs text-[#91899c]">Records retrieved from PostgreSQL through FastAPI</p></div>
              <div className="relative w-full sm:w-64"><Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-[#aaa3b5]"/><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search experiences..." className="w-full rounded-xl border border-[#eeeaf4] bg-[#fbfaff] py-2.5 pl-9 pr-3 text-xs outline-none focus:border-[#9b79ce]"/></div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[620px] text-left">
                <thead className="bg-[#fbfaff] text-[10px] font-semibold uppercase tracking-wider text-[#a19aaa]"><tr><th className="px-6 py-3">Experience</th><th className="px-4 py-3">Destination</th><th className="px-4 py-3">Status</th><th className="px-4 py-3">Verification</th></tr></thead>
                <tbody className="divide-y divide-[#f3f0f6]">
                  {(active === "Overview" ? filtered.slice(0, 12) : active === "Experiences" || active === "Content review" ? filtered : []).map((item) => (
                    <tr key={item.id} className="transition hover:bg-[#fcfbfe]">
                      <td className="px-6 py-4"><button onClick={() => startEditing(item)} className="text-left text-xs font-semibold text-[#7042b7] hover:underline">{item.title}</button><p className="mt-1 text-[10px] text-[#aaa3b5]">{item.slug}</p></td>
                      <td className="px-4 py-4 text-xs text-[#777181]">{item.destination?.name ?? "Destination unavailable"}</td>
                      <td className="px-4 py-4"><span className="rounded-full bg-[#f1eafb] px-2.5 py-1 text-[10px] font-semibold text-[#7042b7]">{item.status}</span></td>
                      <td className="px-4 py-4"><span className="inline-flex items-center gap-1.5 text-[10px] text-[#a66a13]"><span className={`h-1.5 w-1.5 rounded-full ${item.verification_status === "verified" ? "bg-green-500" : "bg-[#dfa43d]"}`}/>{item.verification_status.replaceAll("_", " ")}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {active !== "Overview" && active !== "Experiences" && active !== "Content review" && <div className="p-12 text-center text-sm text-[#91899c]">This workspace section is coming next.</div>}
              {filtered.length === 0 && <p className="p-8 text-center text-xs text-[#91899c]">No experiences found.</p>}
            </div>
            <div className="flex items-center justify-between border-t border-[#f0edf5] px-6 py-4"><p className="text-[10px] text-[#a19aaa]">Showing {active === "Overview" ? Math.min(filtered.length, 12) : filtered.length} of {filtered.length} experiences</p>{active === "Overview" && <button onClick={() => setActive("Experiences")} className="text-xs font-semibold text-[#7042b7] hover:underline">View catalogue <ArrowUpRight size={13} className="ml-1 inline"/></button>}</div>
          </section>
          )}

          <p className="mt-6 text-center text-[10px] text-[#aaa3b5]">INFINITY EXPERIENCE · A YADA PRODUCT · ADMIN WORKSPACE</p>
        </div>
      </main>
    </div>
  );
}

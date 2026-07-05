export function StaticPage({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mx-auto max-w-2xl px-8 py-10">
      <h1 className="mb-3 text-xl font-medium text-brand">{title}</h1>
      <div className="space-y-3 text-sm leading-relaxed text-text-secondary">{children}</div>
    </div>
  );
}

export function Progress({ value }: { value: number }) {
  return (
    <div className="h-2 w-full overflow-hidden rounded-sm bg-muted">
      <div className="h-full bg-[linear-gradient(90deg,hsl(var(--primary)),hsl(var(--accent)))] transition-all" style={{ width: `${Math.max(0, Math.min(100, value))}%` }} />
    </div>
  );
}

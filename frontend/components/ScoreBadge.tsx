export function ScoreBadge({ score }: { score: number | null }) {
  if (score === null) return <span className="badge">--</span>;
  const cls = score >= 80 ? "badge-good" : score >= 50 ? "badge-warn" : "badge-bad";
  return <span className={`badge ${cls}`}>{score}</span>;
}

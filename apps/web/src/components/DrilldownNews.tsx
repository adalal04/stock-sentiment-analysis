import { NewsItem } from "../lib/types";

export function DrilldownNews({ items }: { items: NewsItem[] }) {
  return (
    <div>
      {items.map((i) => (
        <article key={i.url} style={{ borderBottom: "1px solid #ddd", padding: "10px 0" }}>
          <div style={{ fontSize: 12, color: "#555" }}>{new Date(i.published_at).toISOString()}</div>
          <div style={{ fontWeight: 600 }}>{i.title}</div>
          <a href={i.url} target="_blank" rel="noreferrer">
            Open article
          </a>
        </article>
      ))}
    </div>
  );
}

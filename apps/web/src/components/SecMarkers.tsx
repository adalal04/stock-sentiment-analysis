import { SecFiling } from "../lib/types";

export function SecMarkers({ filings }: { filings: SecFiling[] }) {
  return (
    <div>
      {filings.slice(0, 10).map((f) => (
        <div key={f.accession_number} style={{ display: "flex", gap: 8, fontSize: 13 }}>
          <span>{f.filed_at}</span>
          <strong>{f.form_type}</strong>
          <a href={f.primary_doc_url || f.filing_url} target="_blank" rel="noreferrer">
            filing link
          </a>
        </div>
      ))}
    </div>
  );
}

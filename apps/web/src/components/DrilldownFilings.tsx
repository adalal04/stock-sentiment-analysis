import { SecFiling } from "../lib/types";

export function DrilldownFilings({ filings }: { filings: SecFiling[] }) {
  return (
    <div>
      {filings.map((f) => (
        <article key={f.accession_number} style={{ borderBottom: "1px solid #ddd", padding: "10px 0" }}>
          <div>
            {f.filed_at} | {f.form_type}
          </div>
          <a href={f.primary_doc_url || f.filing_url} target="_blank" rel="noreferrer">
            View filing
          </a>
        </article>
      ))}
    </div>
  );
}

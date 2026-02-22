from datetime import datetime


def to_cik_10(cik: str) -> str:
    return cik.zfill(10)


def filing_urls(cik_10: str, accession_number: str, primary_document: str | None) -> tuple[str, str | None]:
    cik_num = str(int(cik_10))
    accession_nodash = accession_number.replace("-", "")
    base = f"https://www.sec.gov/Archives/edgar/data/{cik_num}/{accession_nodash}/"
    filing_url = f"{base}index.json"
    primary_url = f"{base}{primary_document}" if primary_document else None
    return filing_url, primary_url


def parse_recent_filings(cik_10: str, payload: dict) -> list[dict]:
    recent = payload.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    filing_dates = recent.get("filingDate", [])
    accession_numbers = recent.get("accessionNumber", [])
    primary_docs = recent.get("primaryDocument", [])

    n = min(len(forms), len(filing_dates), len(accession_numbers))
    out: list[dict] = []
    for i in range(n):
        filed_at = datetime.strptime(filing_dates[i], "%Y-%m-%d").date()
        filing_url, primary_doc_url = filing_urls(cik_10, accession_numbers[i], primary_docs[i] if i < len(primary_docs) else None)
        out.append(
            {
                "filed_at": filed_at,
                "form_type": forms[i],
                "accession_number": accession_numbers[i],
                "filing_url": filing_url,
                "primary_doc_url": primary_doc_url,
                "raw_json": {
                    "form": forms[i],
                    "filingDate": filing_dates[i],
                    "accessionNumber": accession_numbers[i],
                    "primaryDocument": primary_docs[i] if i < len(primary_docs) else None,
                },
            }
        )
    return out

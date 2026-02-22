import { NewsItem, SecFiling, SeriesResponse } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? "http://localhost:8000/api/v1";

type Envelope<T> = { data: T; meta: Record<string, unknown>; errors: string[] };

export async function getSeries(symbol: string, from: string, to: string): Promise<SeriesResponse> {
  const r = await fetch(`${API_BASE}/tickers/${symbol}/series?from=${from}&to=${to}`, { cache: "no-store" });
  const json: Envelope<SeriesResponse> = await r.json();
  return json.data;
}

export async function getNews(symbol: string, date: string): Promise<NewsItem[]> {
  const r = await fetch(`${API_BASE}/tickers/${symbol}/news?date=${date}&limit=200`, { cache: "no-store" });
  const json: Envelope<NewsItem[]> = await r.json();
  return json.data;
}

export async function getFilings(symbol: string, from: string, to: string): Promise<SecFiling[]> {
  const r = await fetch(`${API_BASE}/tickers/${symbol}/sec/filings?from=${from}&to=${to}`, { cache: "no-store" });
  const json: Envelope<SecFiling[]> = await r.json();
  return json.data;
}

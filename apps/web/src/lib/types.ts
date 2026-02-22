export type SeriesResponse = {
  symbol: string;
  from: string;
  to: string;
  prices: Array<{ date: string; open: number; high: number; low: number; close: number; volume?: number | null }>;
  news: Array<{ date: string; article_count: number; norm_count?: number | null }>;
  wiki: Array<{ date: string; views: number }>;
  sec: Array<{ date: string; count: number }>;
  signals: Array<{
    date: string;
    return_1d?: number | null;
    news_count?: number | null;
    wiki_views?: number | null;
    sec_event_count?: number | null;
    z_news?: number | null;
    z_wiki?: number | null;
    spike_index?: number | null;
  }>;
};

export type NewsItem = {
  title: string;
  url: string;
  published_at: string;
  source_domain?: string | null;
  language?: string | null;
};

export type SecFiling = {
  filed_at: string;
  form_type: string;
  accession_number: string;
  filing_url: string;
  primary_doc_url?: string | null;
};

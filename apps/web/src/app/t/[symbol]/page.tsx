import { DrilldownFilings } from "../../../components/DrilldownFilings";
import { DrilldownNews } from "../../../components/DrilldownNews";
import { NewsChart } from "../../../components/NewsChart";
import { PriceChart } from "../../../components/PriceChart";
import { SecMarkers } from "../../../components/SecMarkers";
import { WikiChart } from "../../../components/WikiChart";
import { getFilings, getNews, getSeries } from "../../../lib/api";

function range(days: number) {
  const to = new Date();
  const from = new Date(Date.now() - days * 24 * 3600 * 1000);
  return { from: from.toISOString().slice(0, 10), to: to.toISOString().slice(0, 10) };
}

export default async function TickerPage({ params }: { params: { symbol: string } }) {
  const symbol = params.symbol.toUpperCase();
  const { from, to } = range(365);

  const series = await getSeries(symbol, from, to);
  const selectedDate = series.news.at(-1)?.date || to;
  const [newsItems, filings] = await Promise.all([getNews(symbol, selectedDate), getFilings(symbol, from, to)]);

  return (
    <main style={{ padding: 24, display: "grid", gap: 18 }}>
      <h1>{symbol} Daily Attention Dashboard</h1>

      <section>
        <h2>Price (daily close) with SEC markers</h2>
        <PriceChart data={series.prices.map((x) => ({ date: x.date, close: x.close }))} secDates={series.sec.map((x) => x.date)} />
      </section>

      <section>
        <h2>News Attention</h2>
        <NewsChart data={series.news} />
      </section>

      <section>
        <h2>Wikipedia Views</h2>
        <WikiChart data={series.wiki} />
      </section>

      <section>
        <h2>Recent SEC Events</h2>
        <SecMarkers filings={filings} />
      </section>

      <section>
        <h2>News Drilldown ({selectedDate})</h2>
        <DrilldownNews items={newsItems} />
      </section>

      <section>
        <h2>Filing Drilldown</h2>
        <DrilldownFilings filings={filings.slice(0, 20)} />
      </section>
    </main>
  );
}

"use client";

import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export function NewsChart({ data }: { data: Array<{ date: string; article_count: number }> }) {
  return (
    <div style={{ width: "100%", height: 220 }}>
      <ResponsiveContainer>
        <BarChart data={data}>
          <XAxis dataKey="date" hide />
          <YAxis />
          <Tooltip />
          <Bar dataKey="article_count" fill="#0f766e" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

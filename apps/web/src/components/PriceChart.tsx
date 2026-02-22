"use client";

import { Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export function PriceChart({ data, secDates }: { data: Array<{ date: string; close: number }>; secDates: string[] }) {
  return (
    <div style={{ width: "100%", height: 260 }}>
      <ResponsiveContainer>
        <LineChart data={data}>
          <XAxis dataKey="date" hide />
          <YAxis domain={["auto", "auto"]} />
          <Tooltip />
          {secDates.map((d) => (
            <ReferenceLine key={d} x={d} stroke="#9a3412" strokeDasharray="3 3" />
          ))}
          <Line type="monotone" dataKey="close" stroke="#1d4ed8" dot={false} strokeWidth={2} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

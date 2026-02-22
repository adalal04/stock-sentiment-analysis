"use client";

export function RangePicker({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <select value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="30">1M</option>
      <option value="90">3M</option>
      <option value="365">1Y</option>
      <option value="1825">5Y</option>
    </select>
  );
}

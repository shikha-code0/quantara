import React from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from "recharts";

export default function PerformanceChart({ data = [], height = 280 }) {
  const safeData = Array.isArray(data) ? data : [];
  if (safeData.length === 0) {
    return (
      <div className="flex h-[220px] items-center justify-center text-sm text-quantara-muted">
        Run simulations to visualize quantitative agent trends.
      </div>
    );
  }

  return (
    <div style={{ width: "100%", height }}>
      <ResponsiveContainer>
        <AreaChart data={safeData} margin={{ top: 10, right: 16, left: -10, bottom: 0 }}>
          <defs>
            <linearGradient id="gradResilience" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#8B5CF6" stopOpacity={0.42} />
              <stop offset="95%" stopColor="#8B5CF6" stopOpacity={0.02} />
            </linearGradient>
            <linearGradient id="gradCompletion" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#22D3EE" stopOpacity={0.32} />
              <stop offset="95%" stopColor="#22D3EE" stopOpacity={0.02} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
          <XAxis dataKey="label" tick={{ fill: "#94A3B8", fontSize: 12 }} axisLine={false} tickLine={false} />
          <YAxis domain={[0, 100]} tick={{ fill: "#94A3B8", fontSize: 12 }} axisLine={false} tickLine={false} />
          <Tooltip
            contentStyle={{
              backgroundColor: "#101629",
              border: "1px solid #23304F",
              borderRadius: "12px",
              color: "#F8FAFC",
              fontSize: "12px",
            }}
          />
          <Legend wrapperStyle={{ fontSize: "12px", color: "#94A3B8" }} />
          <Area
            type="monotone"
            dataKey="resilience_score"
            name="Resilience Score"
            stroke="#8B5CF6"
            strokeWidth={2.5}
            fill="url(#gradResilience)"
          />
          <Area
            type="monotone"
            dataKey="task_completion_score"
            name="Task Completion %"
            stroke="#22D3EE"
            strokeWidth={2}
            fill="url(#gradCompletion)"
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

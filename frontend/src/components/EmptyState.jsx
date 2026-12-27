import React from "react";
import { Inbox } from "lucide-react";

export default function EmptyState({
  icon: Icon = Inbox,
  title = "No records yet",
  description = "Launch a simulation in the Simulation Lab to populate this view with real evaluation logs.",
  action,
}) {
  return (
    <div className="glass-card flex flex-col items-center justify-center gap-3 p-12 text-center">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-quantara-border bg-[#101629] text-quantara-muted">
        <Icon className="h-6 w-6" />
      </div>
      <h3 className="text-base font-semibold text-white">{title}</h3>
      <p className="max-w-md text-sm text-quantara-muted">{description}</p>
      {action && <div className="mt-2">{action}</div>}
    </div>
  );
}

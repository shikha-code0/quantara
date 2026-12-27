import React from "react";
import { Loader2 } from "lucide-react";

export default function LoadingState({ label = "Loading QUANTARA telemetry..." }) {
  return (
    <div className="glass-card flex flex-col items-center justify-center gap-3 p-12 text-center">
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl border border-quantara-violet/30 bg-quantara-violet/10">
        <Loader2 className="h-6 w-6 animate-spin text-quantara-cyan" />
      </div>
      <p className="text-sm font-medium text-slate-300">{label}</p>
    </div>
  );
}

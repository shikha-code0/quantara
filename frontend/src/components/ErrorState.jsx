import React from "react";
import { AlertTriangle, RotateCcw } from "lucide-react";

export default function ErrorState({ title = "Unable to load data", message, onRetry }) {
  return (
    <div className="glass-card border-rose-500/35 bg-rose-950/15 p-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-start gap-3">
          <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-rose-500/30 bg-rose-500/10 text-rose-300">
            <AlertTriangle className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-rose-200">{title}</h3>
            <p className="mt-1 text-sm text-rose-200/80">{message}</p>
          </div>
        </div>
        {onRetry && (
          <button type="button" onClick={onRetry} className="btn-secondary shrink-0">
            <RotateCcw className="h-4 w-4" />
            Retry
          </button>
        )}
      </div>
    </div>
  );
}

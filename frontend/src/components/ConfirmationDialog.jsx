import React, { useEffect, useRef } from "react";

/**
 * Accessible confirmation modal built with the native <dialog> element.
 * Uses showModal() for built-in top layer, Esc handling, inert background,
 * and browser-managed focus return.
 */
export default function ConfirmationDialog({
  open,
  title,
  message,
  confirmLabel = "Confirm",
  cancelLabel = "Cancel",
  destructive = false,
  onConfirm,
  onCancel,
}) {
  const dialogRef = useRef(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  const handleClose = () => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    const choice = dialog.returnValue;
    dialog.returnValue = "";
    if (choice === "confirm") {
      onConfirm?.();
    } else {
      onCancel?.();
    }
  };

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="quantara-confirm-title"
      onClose={handleClose}
      onCancel={(e) => {
        e.preventDefault();
        dialogRef.current?.close("cancel");
      }}
      className="w-full max-w-md rounded-2xl border border-quantara-border bg-[#12192D] p-6 text-[#F8FAFC] shadow-2xl"
    >
      <h1 id="quantara-confirm-title" className="text-lg font-semibold text-white">
        {title}
      </h1>
      <p className="mt-2 text-sm leading-relaxed text-quantara-muted">{message}</p>
      <form method="dialog" className="mt-6 flex items-center justify-end gap-3">
        <button type="submit" value="cancel" autoFocus className="btn-secondary">
          {cancelLabel}
        </button>
        <button
          type="submit"
          value="confirm"
          className={destructive ? "btn-danger" : "btn-primary"}
        >
          {confirmLabel}
        </button>
      </form>
    </dialog>
  );
}

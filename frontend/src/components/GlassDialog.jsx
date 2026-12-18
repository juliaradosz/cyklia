import { createContext, useCallback, useContext, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";

let openedDialogs = 0;
let savedOverflow = "";

export function GlassDialog({ label, onClose, className = "", children }) {
  const ref = useRef(null);
  useLayoutEffect(() => {
    const dialog = ref.current;
    if (openedDialogs++ === 0) {
      savedOverflow = document.body.style.overflow;
      document.body.style.overflow = "hidden";
    }
    dialog.showModal();
    return () => {
      if (dialog.open) dialog.close();
      if (--openedDialogs === 0) document.body.style.overflow = savedOverflow;
    };
  }, []);
  return createPortal(
    <dialog
      ref={ref}
      className={`sheet glass-dialog ${className}`}
      aria-label={label}
      aria-modal="true"
      onCancel={(event) => {
        event.preventDefault();
        onClose();
      }}
      onClick={(event) => {
        if (event.target !== event.currentTarget) return;
        const rect = event.currentTarget.getBoundingClientRect();
        if (event.clientX < rect.left || event.clientX > rect.right ||
            event.clientY < rect.top || event.clientY > rect.bottom) onClose();
      }}
    >
      {children}
    </dialog>,
    document.body
  );
}

const DialogContext = createContext(null);

export function DialogProvider({ children }) {
  const [request, setRequest] = useState(null);
  const pending = useRef(null);
  const ask = useCallback((message, options = {}) => {
    if (pending.current) return Promise.resolve(false);
    return new Promise((resolve) => {
      pending.current = resolve;
      setRequest({ message, ...options });
    });
  }, []);
  const finish = (answer) => {
    const resolve = pending.current;
    pending.current = null;
    setRequest(null);
    resolve?.(answer);
  };
  return (
    <DialogContext.Provider value={{
      confirm: ask,
      alert: (message) => ask(message, { info: true, action: "OK" }),
    }}>
      {children}
      {request && (
        <GlassDialog label={request.info ? "Informacja" : "Potwierdzenie"} onClose={() => finish(false)} className="confirm-dialog">
          <h3>{request.info ? "Informacja" : "Potwierdzenie"}</h3>
          <p>{request.message}</p>
          <div className="dialog-buttons">
            {!request.info && <button autoFocus className="btn ghost" onClick={() => finish(false)}>Anuluj</button>}
            <button autoFocus={!!request.info} className={`btn${request.danger ? " danger" : ""}`} onClick={() => finish(true)}>{request.action || "Potwierdź"}</button>
          </div>
        </GlassDialog>
      )}
    </DialogContext.Provider>
  );
}

export function useDialog() {
  return useContext(DialogContext);
}

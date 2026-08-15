import React from 'react';
import { AlertCircle, X, RefreshCw } from 'lucide-react';

export function ErrorBanner({ message, onDismiss, onRetry }) {
  if (!message) return null;

  return (
    <div className="error-banner" role="alert">
      <div className="error-banner-content">
        <AlertCircle size={18} />
        <span>{message}</span>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        {onRetry && (
          <button
            onClick={onRetry}
            className="btn btn-secondary btn-sm"
            style={{ borderColor: '#FFFFFF', color: '#FFFFFF', backgroundColor: 'transparent' }}
          >
            <RefreshCw size={12} /> Retry
          </button>
        )}
        <button
          onClick={onDismiss}
          className="error-close-btn"
          aria-label="Dismiss error"
        >
          <X size={18} />
        </button>
      </div>
    </div>
  );
}

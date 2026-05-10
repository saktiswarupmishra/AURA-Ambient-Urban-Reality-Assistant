"use client";
/**
 * AURA — Error Boundary
 * Catches 3D rendering errors and provides graceful fallback.
 */
import React from "react";

export class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, info) {
    console.error("AURA Error Boundary:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex items-center justify-center h-full bg-aura-surface/50 rounded-xl m-4">
          <div className="text-center p-8 glass-card rounded-2xl max-w-md">
            <div className="text-4xl mb-4">⚠️</div>
            <h3 className="text-lg font-bold text-aura-text mb-2">
              {this.props.title || "Rendering Error"}
            </h3>
            <p className="text-sm text-aura-text-muted mb-4">
              {this.props.message || "A component encountered an error. This won't affect the rest of the dashboard."}
            </p>
            <button
              onClick={() => this.setState({ hasError: false, error: null })}
              className="px-4 py-2 rounded-lg bg-gradient-to-r from-aura-cyan to-aura-purple text-white text-sm font-medium hover:opacity-90 transition-opacity"
            >
              Try Again
            </button>
            {this.state.error && (
              <p className="text-[10px] text-aura-text-dim mt-3 font-mono break-all">
                {this.state.error.message}
              </p>
            )}
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;

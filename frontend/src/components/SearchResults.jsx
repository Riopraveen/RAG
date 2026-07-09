import React from "react";

export default function SearchResults({ results, query }) {
  if (!results || results.length === 0) {
    return (
      <div className="empty-state">
        <div className="empty-icon">🔍</div>
        <h3>{query ? "No results found" : "Search your documents"}</h3>
        <p>{query ? "Try a different query" : "Enter a query above to get started"}</p>
      </div>
    );
  }

  return (
    <div className="results-list">
      {results.map((r, i) => (
        <div key={i} className="result-card" id={`result-${i}`}>
          <div className="result-header">
            <span className="result-source">
              📄 {r.metadata?.filename || "Unknown"}
            </span>
            {r.distance != null && (
              <span className="result-score">
                {(((2 - r.distance) / 2) * 100).toFixed(0)}% match
              </span>
            )}
          </div>
          <p className="result-content">{r.content}</p>
        </div>
      ))}
    </div>
  );
}

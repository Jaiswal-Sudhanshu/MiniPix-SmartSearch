import React from "react";

export default function ChatMessage({ role, content, sources = [], grounded }) {
  const isUser = role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-xl rounded-2xl px-4 py-3 ${
          isUser ? "bg-brand text-white" : "bg-neutral-800 text-neutral-100"
        }`}
      >
        <p className="whitespace-pre-wrap text-sm leading-relaxed">{content}</p>

        {!isUser && grounded === false && (
          <p className="mt-2 text-xs text-yellow-400">⚠ No matching info found in the MiniPIX knowledge base.</p>
        )}

        {!isUser && sources?.length > 0 && (
          <div className="mt-3 border-t border-neutral-700 pt-2">
            <p className="text-xs text-neutral-400 mb-1">Sources:</p>
            <ul className="space-y-1">
              {sources.map((s, i) => (
                <li key={i} className="text-xs text-neutral-400">
                  <span className="font-medium text-neutral-300">{s.source}</span> ({s.doc_type}) — score{" "}
                  {s.score?.toFixed(2)}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

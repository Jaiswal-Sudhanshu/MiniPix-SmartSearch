import React, { useRef, useState } from "react";
import ChatMessage from "../components/ChatMessage.jsx";
import { chatApi } from "../api/endpoints";

const SUGGESTIONS = [
  "Recommend Bhojpuri comedy movies",
  "Show thriller movies released after 2024",
  "What subscription plans are available?",
  "How can I cancel my subscription?",
];

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [chatId, setChatId] = useState(null);
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  const send = async (text) => {
    const message = (text ?? input).trim();
    if (!message || loading) return;

    setMessages((prev) => [...prev, { role: "user", content: message }]);
    setInput("");
    setLoading(true);

    try {
      const { data } = await chatApi.sendMessage({ message, chat_id: chatId });
      setChatId(data.chat_id);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.answer, sources: data.sources, grounded: data.grounded },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content:
            err.response?.status === 401
              ? "Please log in to chat with SmartSearch."
              : "Something went wrong reaching SmartSearch. Please try again.",
        },
      ]);
    } finally {
      setLoading(false);
      setTimeout(() => bottomRef.current?.scrollIntoView({ behavior: "smooth" }), 50);
    }
  };

  return (
    <div className="max-w-3xl mx-auto flex flex-col h-[85vh] py-6">
      <h1 className="text-xl font-bold mb-1">Ask MiniPIX SmartSearch</h1>
      <p className="text-sm text-neutral-400 mb-4">
        Answers are grounded in the MiniPIX knowledge base only — no made-up movies or policies.
      </p>

      {messages.length === 0 && (
        <div className="flex flex-wrap gap-2 mb-4">
          {SUGGESTIONS.map((s) => (
            <button
              key={s}
              onClick={() => send(s)}
              className="text-xs bg-neutral-800 hover:bg-neutral-700 transition px-3 py-1.5 rounded-full text-neutral-300"
            >
              {s}
            </button>
          ))}
        </div>
      )}

      <div className="flex-1 overflow-y-auto pr-1">
        {messages.map((m, i) => (
          <ChatMessage key={i} {...m} />
        ))}
        {loading && <p className="text-xs text-neutral-500 animate-pulse">SmartSearch is thinking…</p>}
        <div ref={bottomRef} />
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
        className="mt-4 flex gap-2"
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about movies, plans, or how MiniPIX works..."
          className="flex-1 bg-neutral-900 border border-neutral-800 rounded-full px-4 py-3 text-sm focus:outline-none focus:border-brand"
        />
        <button
          type="submit"
          disabled={loading}
          className="bg-brand hover:bg-brand-dark transition rounded-full px-6 py-3 text-sm font-medium disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </div>
  );
}

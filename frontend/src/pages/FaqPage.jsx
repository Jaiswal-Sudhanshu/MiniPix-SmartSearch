import React, { useEffect, useState } from "react";
import { faqApi } from "../api/endpoints";

export default function FaqPage() {
  const [faqs, setFaqs] = useState([]);

  useEffect(() => {
    faqApi.list().then(({ data }) => setFaqs(data.items));
  }, []);

  return (
    <div className="max-w-3xl mx-auto py-6">
      <h1 className="text-xl font-bold mb-4">Help Center</h1>
      <div className="space-y-3">
        {faqs.map((f, i) => (
          <details key={i} className="bg-neutral-900 border border-neutral-800 rounded-lg p-4">
            <summary className="cursor-pointer font-medium text-sm">{f.question}</summary>
            <p className="text-sm text-neutral-400 mt-2">{f.answer}</p>
          </details>
        ))}
      </div>
    </div>
  );
}

import React, { useState } from "react";
import axios from "axios";

export default function AskForm(){
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [conversationId, setConversationId] = useState("");

  const apiBase = import.meta.env.VITE_API_BASE || "http://localhost:8000";

  async function handleSubmit(e){
    e.preventDefault();
    if(!message.trim()) return;
    setLoading(true);
    try{
      const payload = { message, conversation_id: conversationId || undefined };
      const res = await axios.post(`${apiBase}/ask`, payload, { timeout: 30000 });
      setResponse(res.data);
      if(res.data.conversation_id) setConversationId(res.data.conversation_id);
    }catch(err){
      console.error(err);
      setResponse({ message: err?.response?.data || "Network error. Is backend running?" });
    }finally{
      setLoading(false);
    }
  }

  return (
    <div>
      <form onSubmit={handleSubmit} className="space-y-4">
        <textarea
          value={message}
          onChange={e=>setMessage(e.target.value)}
          rows={3}
          placeholder="Type a math question, e.g. Solve x^2 + 4x + 4 = 0"
          className="w-full p-3 border rounded-md"
        />
        <div className="flex gap-2">
          <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-md">
            {loading ? "Thinking..." : "Ask"}
          </button>
          <button type="button" onClick={()=>{setMessage(""); setResponse(null);}} className="px-4 py-2 border rounded-md">
            Clear
          </button>
        </div>
      </form>

      <div className="mt-6">
        {response ? (
          <div className="p-4 bg-gray-50 border rounded-md">
            <div className="text-sm text-gray-600 mb-2">Assistant</div>
            <pre className="whitespace-pre-wrap">{response.message}</pre>

            {response.refined_question && (
              <div className="mt-3 text-sm">
                <strong>Refined:</strong> {response.refined_question}
              </div>
            )}

            {response.similar_questions?.length > 0 && (
              <div className="mt-2 text-sm">
                <strong>Similar:</strong>
                <ul className="list-disc ml-6">
                  {response.similar_questions.map((s,i) => <li key={i}>{s.question} ({s.score?.toFixed?.(3) ?? s.score})</li>)}
                </ul>
              </div>
            )}
          </div>
        ) : (
          <div className="text-sm text-gray-500">No response yet.</div>
        )}
      </div>
    </div>
  );
}

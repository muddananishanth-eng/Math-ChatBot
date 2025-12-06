import React from "react";
import AskForm from "./components/AskForm";

export default function App(){
  return (
    <div className="min-h-screen flex items-center justify-center p-6 bg-gray-100">
      <div className="w-full max-w-2xl bg-white shadow-lg rounded-2xl p-6">
        <h1 className="text-2xl font-semibold mb-4">Math Chatbot</h1>
        <AskForm />
      </div>
    </div>
  );
}

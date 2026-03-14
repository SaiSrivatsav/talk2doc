import { useState, useCallback, useEffect } from "react";
import FileUpload from "./components/FileUpload.jsx";
import ChatInterface from "./components/ChatInterface.jsx";
import Sidebar from "./components/Sidebar.jsx";
import { getDocuments } from "./api";
import "./App.css";

function Logo() {
  return (
    <svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
      {/* Document shape */}
      <rect x="6" y="3" width="22" height="30" rx="3" fill="#1e293b" stroke="#6c63ff" strokeWidth="1.5" />
      <rect x="10" y="9" width="14" height="2" rx="1" fill="#6c63ff" opacity="0.5" />
      <rect x="10" y="14" width="11" height="2" rx="1" fill="#6c63ff" opacity="0.4" />
      <rect x="10" y="19" width="14" height="2" rx="1" fill="#6c63ff" opacity="0.3" />
      <rect x="10" y="24" width="8" height="2" rx="1" fill="#6c63ff" opacity="0.25" />
      {/* Chat bubble */}
      <g transform="translate(18, 16)">
        <rect x="0" y="0" width="20" height="16" rx="4" fill="#6c63ff" />
        <polygon points="4,16 4,22 10,16" fill="#6c63ff" />
        <circle cx="6" cy="8" r="1.5" fill="#fff" />
        <circle cx="10" cy="8" r="1.5" fill="#fff" />
        <circle cx="14" cy="8" r="1.5" fill="#fff" />
      </g>
    </svg>
  );
}

export default function App() {
  const [documents, setDocuments] = useState([]);
  const [sessionId, setSessionId] = useState(null);

  useEffect(() => {
    getDocuments()
      .then(setDocuments)
      .catch(() => {});
  }, []);

  const handleUploadComplete = useCallback((doc) => {
    setDocuments((prev) => [...prev, doc]);
  }, []);

  const handleDocumentDeleted = useCallback((docId) => {
    setDocuments((prev) => prev.filter((d) => d.document_id !== docId));
  }, []);

  return (
    <div className="app">
      <Sidebar documents={documents} onDocumentDeleted={handleDocumentDeleted} />
      <main className="main-panel">
        <header className="app-header">
          <div className="header-left">
            <Logo />
            <div className="header-text">
              <h1>Talk 2 Doc</h1>
              <span className="subtitle">
                Upload documents &middot; Extract images, tables &amp; charts &middot; Get precise answers
              </span>
            </div>
          </div>
          <div className="header-badges">
            <span className="badge badge-vision">Vision AI</span>
            <span className="badge badge-tables">Tables</span>
            <span className="badge badge-charts">Charts</span>
          </div>
        </header>
        <FileUpload onUploadComplete={handleUploadComplete} />
        <ChatInterface
          hasDocuments={documents.length > 0}
          sessionId={sessionId}
          setSessionId={setSessionId}
        />
      </main>
    </div>
  );
}

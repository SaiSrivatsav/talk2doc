import { useEffect, useState } from "react";
import { deleteDocument, getStats } from "../api";
import "./Sidebar.css";

export default function Sidebar({ documents, onDocumentDeleted }) {
  const [stats, setStats] = useState(null);
  const [deleting, setDeleting] = useState(null);

  useEffect(() => {
    getStats().then(setStats).catch(() => {});
  }, [documents]);

  const handleDelete = async (doc) => {
    if (!window.confirm(`Delete "${doc.filename}" and all its chunks?`)) return;
    setDeleting(doc.document_id);
    try {
      await deleteDocument(doc.document_id);
      onDocumentDeleted(doc.document_id);
    } catch (err) {
      alert(`Failed to delete: ${err.message}`);
    } finally {
      setDeleting(null);
    }
  };

  return (
    <aside className="sidebar">
      <div className="sidebar-section">
        <h3 className="sidebar-heading">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
          Documents
          <span className="doc-count">{documents.length}</span>
        </h3>

        {documents.length === 0 ? (
          <p className="sidebar-empty">No documents uploaded yet.</p>
        ) : (
          <ul className="doc-list">
            {documents.map((doc) => (
              <li key={doc.document_id} className="doc-item">
                <span className="doc-name" title={doc.filename}>{doc.filename}</span>
                <button
                  className="doc-delete"
                  title="Delete document"
                  onClick={() => handleDelete(doc)}
                  disabled={deleting === doc.document_id}
                >
                  {deleting === doc.document_id ? (
                    <span className="mini-spinner" />
                  ) : (
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                  )}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {stats && (
        <div className="sidebar-section stats-section">
          <h3 className="sidebar-heading">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="9" y1="3" x2="9" y2="21"/></svg>
            Stats
          </h3>
          <div className="stats-grid">
            <div className="stat-card">
              <span className="stat-value">{stats.documents ?? 0}</span>
              <span className="stat-label">Documents</span>
            </div>
            <div className="stat-card">
              <span className="stat-value">{stats.index?.total_vectors ?? 0}</span>
              <span className="stat-label">Vectors</span>
            </div>
          </div>
        </div>
      )}

      <div className="sidebar-footer">
        <p>Supports <strong>PDF</strong>, <strong>DOCX</strong>, <strong>CSV</strong>, <strong>TXT</strong></p>
        <p className="footer-hint">Images, tables &amp; charts are extracted with Vision AI</p>
      </div>
    </aside>
  );
}

import { useState, useRef } from "react";
import { uploadDocument } from "../api";
import "./FileUpload.css";

export default function FileUpload({ onUploadComplete }) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState("");
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const fileInputRef = useRef(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => setIsDragging(false);

  const processFile = async (file) => {
    setError(null);
    setSuccess(null);

    const allowed = [".pdf", ".docx", ".txt", ".csv"];
    const ext = file.name.toLowerCase().slice(file.name.lastIndexOf("."));
    if (!allowed.includes(ext)) {
      setError(`Unsupported file type: ${ext}. Supported: PDF, DOCX, TXT, CSV`);
      return;
    }

    if (file.size > 200 * 1024 * 1024) {
      setError("File exceeds 200 MB limit.");
      return;
    }

    setIsUploading(true);
    setUploadProgress("Uploading & processing document...");

    try {
      const doc = await uploadDocument(file);
      setSuccess(`"${doc.filename}" uploaded — ${doc.chunks} chunks indexed`);
      onUploadComplete?.(doc);
    } catch (err) {
      setError(err.message || "Upload failed");
    } finally {
      setIsUploading(false);
      setUploadProgress("");
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) processFile(file);
  };

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file) processFile(file);
    e.target.value = "";
  };

  return (
    <div className="upload-section">
      <div
        className={`drop-zone ${isDragging ? "dragging" : ""} ${isUploading ? "uploading" : ""}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => !isUploading && fileInputRef.current?.click()}
      >
        {isUploading ? (
          <div className="upload-progress">
            <div className="spinner" />
            <span>{uploadProgress}</span>
            <span className="upload-hint">Images & tables will be extracted via Vision AI</span>
          </div>
        ) : (
          <div className="drop-content">
            <div className="drop-icon">
              <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="#6c63ff" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                <polyline points="17 8 12 3 7 8" />
                <line x1="12" y1="3" x2="12" y2="15" />
              </svg>
            </div>
            <span className="drop-text">
              Drop a file here or <span className="link">browse</span>
            </span>
            <span className="drop-formats">PDF, DOCX, TXT, CSV — up to 200 MB</span>
          </div>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.txt,.csv"
          onChange={handleFileSelect}
          hidden
        />
      </div>

      {error && (
        <div className="upload-message error">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
          {error}
        </div>
      )}
      {success && (
        <div className="upload-message success">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
          {success}
        </div>
      )}
    </div>
  );
}

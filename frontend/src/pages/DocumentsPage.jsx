import React, { useEffect, useState } from "react";
import { getSummary } from "../api/client";
import { Spinner, ErrorBox, StatusPill } from "../components/UI";
import UploadModal from "../components/UploadModal";
import styles from "./DocumentsPage.module.css";

export default function DocumentsPage({
  documents,
  loading,
  error,
  fetchDocuments,
  uploadDocument,
  deleteDocument,
  onAsk,
}) {
  const [showUpload, setShowUpload] = useState(false);
  const [summaryDoc, setSummaryDoc] = useState(null);
  const [summary, setSummary] = useState("");
  const [summaryLoading, setSummaryLoading] = useState(false);
  const [summaryError, setSummaryError] = useState("");
  const [pageError, setPageError] = useState("");
  const [deletingIds, setDeletingIds] = useState([]);

  useEffect(() => {
    fetchDocuments();
  }, []);

  const fetchSummary = async (doc) => {
    setSummaryDoc(doc);
    setSummary("");
    setSummaryError("");
    setSummaryLoading(true);
    try {
      const data = await getSummary(doc.id);
      setSummary(data.summary);
    } catch (e) {
      setSummaryError(e.message);
    } finally {
      setSummaryLoading(false);
    }
  };

  const fmtDate = (s) =>
    new Date(s).toLocaleDateString("en-GB", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });

  const isReady = (status) => String(status).toUpperCase() === "PROCESSED"

  const handleDelete = async (doc) => {
    if (!window.confirm(`Delete ${doc.name}? This cannot be undone.`)) {
      return;
    }

    setPageError("");
    setDeletingIds((prev) => [...prev, doc.id]);

    try {
      await deleteDocument(doc.id);
    } catch (e) {
      setPageError(e.message);
    } finally {
      setDeletingIds((prev) => prev.filter((id) => id !== doc.id));
    }
  };

  return (
    <div className={styles.page}>
      <div className={styles.topbar}>
        <h1 className={styles.title}>Documents</h1>
        <div className={styles.actions}>
          <button
            className={styles.refreshBtn}
            onClick={fetchDocuments}
            disabled={loading}
          >
            {loading ? <Spinner size="sm" /> : "↻"} Refresh
          </button>
          <button
            className={styles.uploadBtn}
            onClick={() => setShowUpload(true)}
          >
            + Upload
          </button>
        </div>
      </div>

      <div className={styles.body}>
        <ErrorBox message={error || pageError} />

        {loading && documents.length === 0 && (
          <div className={styles.loadingState}>
            <Spinner size="lg" />
          </div>
        )}

        {!loading && documents.length === 0 && !error && (
          <div className={styles.emptyState}>
            <DocIcon />
            <p className={styles.emptyTitle}>No documents yet</p>
            <p className={styles.emptySub}>
              Upload a PDF, DOCX, or TXT file to get started
            </p>
            <button
              className={styles.uploadBtn}
              style={{ marginTop: 16 }}
              onClick={() => setShowUpload(true)}
            >
              + Upload your first document
            </button>
          </div>
        )}

        <div className={styles.grid}>
          {documents.map((doc) => (
            <div key={doc.id} className={styles.card}>
              <div className={styles.cardHeader}>
                <span className={styles.docName} title={doc.name}>
                  {doc.name}
                </span>
                <StatusPill status={doc.status} />
              </div>
              <div className={styles.cardMeta}>
                <span>{doc.chunks_count} chunks</span>
                <span>{fmtDate(doc.created_at)}</span>
              </div>
              <div className={styles.cardActions}>
                <button
                  className={`${styles.actionBtn} ${styles.primary}`}
                  onClick={() => fetchSummary(doc)}
                  disabled={!isReady(doc.status)}
                >
                  Summary
                </button>
                <button
                  className={styles.actionBtn}
                  onClick={() => onAsk(doc)}
                  disabled={!isReady(doc.status)}
                >
                  Ask →
                </button>
                <button
                  className={`${styles.actionBtn} ${styles.danger}`}
                  onClick={() => handleDelete(doc)}
                  disabled={deletingIds.includes(doc.id)}
                >
                  {deletingIds.includes(doc.id) ? "Deleting…" : "Delete"}
                </button>
              </div>
            </div>
          ))}
        </div>

        {summaryDoc && (
          <div className={styles.summaryPanel}>
            <div className={styles.summaryHeader}>
              <span className={styles.summaryLabel}>Summary</span>
              <strong className={styles.summaryDocName}>
                {summaryDoc.name}
              </strong>
              <button
                className={styles.closeBtn}
                onClick={() => setSummaryDoc(null)}
              >
                ✕
              </button>
            </div>
            <ErrorBox message={summaryError} />
            <div className={styles.summaryBox}>
              {summaryLoading ? (
                <div className={styles.summaryLoading}>
                  <Spinner size="sm" /> Generating summary…
                </div>
              ) : (
                summary || "No summary available."
              )}
            </div>
          </div>
        )}
      </div>

      {showUpload && (
        <UploadModal
          onClose={() => setShowUpload(false)}
          onUpload={uploadDocument}
        />
      )}
    </div>
  );
}

function DocIcon() {
  return (
    <svg
      width="44"
      height="44"
      viewBox="0 0 44 44"
      fill="none"
      style={{ margin: "0 auto 12px", display: "block", opacity: 0.2 }}
    >
      <path
        d="M12 6h14l10 10v22a2 2 0 0 1-2 2H12a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"
        stroke="currentColor"
        strokeWidth="1.5"
        fill="none"
      />
      <path d="M26 6v10h10" stroke="currentColor" strokeWidth="1.5" />
      <path
        d="M16 22h12M16 28h8"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
    </svg>
  );
}

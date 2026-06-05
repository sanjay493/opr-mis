"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
import { Upload, FileText, CheckCircle2, XCircle, AlertTriangle, Calendar } from "lucide-react";

const PLANTS = ["BSP", "DSP", "RSP", "BSL", "ISP", "SAIL", "ASP", "SSP", "VISL"];

export default function UploadPage() {
  const [plant, setPlant] = useState("");
  const [month, setMonth] = useState("");
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState(null);
  const [history, setHistory] = useState([]);

  // Fetch history on mount
  useEffect(() => {
    fetchHistory();
  }, []);

  async function fetchHistory() {
    try {
      const res = await fetch("/api/upload/history");
      if (res.ok) {
        const data = await res.json();
        setHistory(data);
      }
    } catch (err) {
      console.error("Error fetching upload history:", err);
    }
  }

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file || !month || !plant) return;
    
    setUploading(true);
    setMessage(null);

    const formData = new FormData();
    formData.append("file", file);
    formData.append("month", month);
    formData.append("plant", plant);

    try {
      const res = await fetch("/api/upload/file", {
        method: "POST",
        body: formData
      });

      const data = await res.json();

      if (res.ok) {
        setMessage({ type: "success", text: `Successfully uploaded and processed "${data.filename}" for ${plant} - month ${data.month || month}!` });
        setFile(null);
        // Clear input file element
        document.getElementById("file-input").value = "";
        fetchHistory();
      } else {
        // Extract error message safely - handle both string and validation error objects
        let errorText = "Failed to process and extract data from the file.";
        if (data.detail) {
          if (typeof data.detail === "string") {
            errorText = data.detail;
          } else if (Array.isArray(data.detail)) {
            // Handle array of validation errors
            errorText = data.detail.map(err => err.msg || JSON.stringify(err)).join("; ");
          } else if (typeof data.detail === "object" && data.detail.msg) {
            // Handle single validation error object
            errorText = data.detail.msg;
          }
        }
        setMessage({ type: "error", text: errorText });
      }
    } catch (err) {
      console.error("Upload error:", err);
      setMessage({ type: "error", text: "Connection error. Failed to send file to the server." });
    } finally {
      setUploading(false);
    }
  };

  const getStatusBadge = (status) => {
    if (status === "success") {
      return <span className="badge badge-success"><CheckCircle2 size={12} style={{marginRight:4}} /> Success</span>;
    } else if (status === "failed") {
      return <span className="badge badge-failed"><XCircle size={12} style={{marginRight:4}} /> Failed</span>;
    }
    return <span className="badge badge-processing"><AlertTriangle size={12} style={{marginRight:4}} /> Processing</span>;
  };

  return (
    <DashboardLayout requiredRole={["editor", "administrator"]}>
      <div style={{ marginBottom: "32px" }}>
        <h1>Upload Reports</h1>
        <p>Upload monthly informatics PDF or Excel files to extract and update production statistics</p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "24px" }}>
        {/* Upload Form Card */}
        <div className="card">
          <h2>New Data Import</h2>
          
          {message && (
            <div className={message.type === "success" ? "badge badge-success" : "error-banner"} style={{ width: "100%", padding: 12, marginBottom: 16 }}>
              {message.text}
            </div>
          )}

          <form onSubmit={handleUpload}>
            <div className="form-group">
              <label className="form-label" htmlFor="plant-select">Select Plant</label>
              <select
                id="plant-select"
                className="form-control"
                value={plant}
                onChange={(e) => setPlant(e.target.value)}
                required
              >
                <option value="">-- Choose a Plant --</option>
                {PLANTS.map((p) => (
                  <option key={p} value={p}>{p}</option>
                ))}
              </select>
              <small style={{ color: "var(--text-muted)", fontSize: "0.75rem", display: "block", marginTop: 4 }}>
                Select the plant for which this report is applicable.
              </small>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="month-picker">Report Month</label>
              <div style={{ position: "relative" }}>
                <Calendar size={18} style={{
                  position: "absolute",
                  left: "12px",
                  top: "50%",
                  transform: "translateY(-50%)",
                  color: "var(--text-secondary)"
                }} />
                <input
                  id="month-picker"
                  type="month"
                  className="form-control"
                  style={{ paddingLeft: "40px" }}
                  value={month}
                  onChange={(e) => setMonth(e.target.value)}
                  required
                />
              </div>
              <small style={{ color: "var(--text-muted)", fontSize: "0.75rem", display: "block", marginTop: 4 }}>
                Select the month corresponding to this report.
              </small>
            </div>

            <div className="form-group">
              <label className="form-label">Report File (.pdf, .xlsx)</label>
              <div 
                className="upload-dropzone"
                onClick={() => document.getElementById("file-input").click()}
              >
                <Upload size={32} className="upload-icon" />
                <p style={{ fontWeight: 500, fontSize: "0.9rem" }}>
                  {file ? file.name : "Click to browse files"}
                </p>
                <p style={{ fontSize: "0.75rem", color: "var(--text-muted)", marginTop: "4px" }}>
                  Max size: 10MB. Files accepted: PDF, Excel
                </p>
                <input
                  id="file-input"
                  type="file"
                  accept=".pdf,.xlsx,.xls"
                  style={{ display: "none" }}
                  onChange={handleFileChange}
                  required
                />
              </div>
            </div>

            <button
              type="submit"
              className="btn"
              style={{ width: "100%", height: "46px" }}
              disabled={uploading || !file || !month || !plant}
            >
              {uploading ? "Extracting Data..." : "Upload & Process File"}
            </button>
          </form>
        </div>

        {/* Upload Audit Trail History Card */}
        <div className="card">
          <h2>Import History Audit Trail</h2>
          <div className="table-container" style={{ marginTop: "24px" }}>
            {history.length === 0 ? (
              <p style={{ padding: "20px", color: "var(--text-secondary)", textAlign: "center" }}>
                No files have been uploaded yet.
              </p>
            ) : (
              <table className="mis-table">
                <thead>
                  <tr>
                    <th>Filename</th>
                    <th>Uploaded At</th>
                    <th>Uploaded By</th>
                    <th>Status</th>
                    <th>Error/Warning</th>
                  </tr>
                </thead>
                <tbody>
                  {history.map((record) => (
                    <tr key={record.id}>
                      <td style={{ fontWeight: 500, display: "flex", alignItems: "center", gap: 8 }}>
                        <FileText size={16} style={{ color: "var(--text-secondary)" }} />
                        {record.filename}
                      </td>
                      <td style={{ color: "var(--text-secondary)" }}>
                        {new Date(record.uploaded_at).toLocaleString()}
                      </td>
                      <td>{record.uploaded_by}</td>
                      <td>{getStatusBadge(record.status)}</td>
                      <td style={{ color: "var(--accent-rose)", fontSize: "0.8rem" }}>
                        {record.error_message || "-"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}

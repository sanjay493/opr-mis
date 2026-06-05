"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
import {
  Calendar,
  Download,
  FileText,
  Activity,
  AlertCircle,
  Loader2,
} from "lucide-react";

export default function OmiPage4() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState("");
  const [reportData, setReportData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [pdfLoading, setPdfLoading] = useState(false);

  /* ── Fetch available months ── */
  useEffect(() => {
    async function fetchMonths() {
      try {
        const res = await fetch("/api/reports/months");
        if (res.ok) {
          const data = await res.json();
          setMonths(data);
          if (data.length > 0) setSelectedMonth(data[0]);
        } else {
          setError("Failed to fetch available report months.");
        }
      } catch (err) {
        console.error("Error fetching months:", err);
        setError("Network error fetching report months.");
      }
    }
    fetchMonths();
  }, []);

  /* ── Fetch report data for selected month ── */
  useEffect(() => {
    if (!selectedMonth) {
      setLoading(false);
      return;
    }

    async function fetchReportData() {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch(`/api/reports/omi-page-4/${selectedMonth}`);
        if (res.ok) {
          const data = await res.json();
          setReportData(data);
        } else {
          setError(`Failed to fetch report data for ${selectedMonth}.`);
        }
      } catch (err) {
        console.error("Error fetching report data:", err);
        setError("Network error fetching report data.");
      } finally {
        setLoading(false);
      }
    }
    fetchReportData();
  }, [selectedMonth]);

  /* ── Helpers ── */
  const formatDate = (mStr) => {
    if (!mStr) return "";
    const [year, month] = mStr.split("-");
    const date = new Date(year, parseInt(month) - 1, 1);
    return date.toLocaleDateString("en-US", { month: "long", year: "numeric" });
  };

  const getFiscalYearLabel = (monthStr) => {
    if (!monthStr) return "APP Plan";
    const [yr, mn] = monthStr.split("-").map(Number);
    const startYr = mn >= 4 ? yr : yr - 1;
    const endYr = (startYr + 1) % 100;
    const endYrStr = endYr < 10 ? `0${endYr}` : `${endYr}`;
    return `APP ${startYr}-${endYrStr}`;
  };

  const formatNumber = (val, decimals = 1) => {
    if (val === null || val === undefined) return "-";
    return Number(val).toLocaleString(undefined, {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    });
  };

  const formatVariance = (val, decimals = 1) => {
    if (val === null || val === undefined) return "-";
    const prefix = val > 0 ? "+" : "";
    return `${prefix}${Number(val).toLocaleString(undefined, {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals,
    })}`;
  };

  const formatGrowth = (val) => {
    if (val === null || val === undefined) return "-";
    const prefix = val > 0 ? "+" : "";
    return `${prefix}${val.toFixed(1)}%`;
  };

  const formatFulfillment = (val) => {
    if (val === null || val === undefined) return "-";
    return `${val.toFixed(1)}%`;
  };

  /* ── Color helpers (hardcoded for PDF-safe rendering) ── */
  const getVarianceColor = (val) => {
    if (val === null || val === undefined) return "inherit";
    return val >= 0 ? "#16a34a" : "#dc2626";
  };

  const getFulfillmentColor = (val) => {
    if (val === null || val === undefined) return "inherit";
    return val >= 100 ? "#16a34a" : val >= 90 ? "#d97706" : "#dc2626";
  };

  /* ── CSS-variable colors for interactive table ── */
  const getVarianceColorVar = (val) => {
    if (val === null || val === undefined) return "inherit";
    return val >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)";
  };

  const getFulfillmentColorVar = (val) => {
    if (val === null || val === undefined) return "inherit";
    return val >= 100
      ? "var(--accent-emerald)"
      : val >= 90
        ? "var(--accent-gold)"
        : "var(--accent-rose)";
  };

  /* ── Download Excel ── */
  const handleDownloadExcel = () => {
    if (!selectedMonth) return;
    window.location.href = `/api/reports/omi-page-4/${selectedMonth}/excel`;
  };

  /* ── Generate & Download PDF (single page, portrait A4) ── */
  const handleDownloadPdf = async () => {
    if (!reportData) return;
    setPdfLoading(true);

    const element = document.getElementById("omi-page-4-pdf-template");
    if (!element) {
      console.error("PDF template element not found");
      alert("PDF template not found. Please try again.");
      setPdfLoading(false);
      return;
    }

    // A4 portrait: 210 x 297 mm  |  margins: 8mm top/bottom, 10mm left/right
    // Usable area in mm: 190 x 281
    // At 96 dpi (1mm = 3.7795px): ~718 x 1062 px
    const PAGE_W_PX = 718;
    const PAGE_H_PX = 1062;

    // Step 1 — expand element at full width so browser can measure real height
    element.style.position = "static";
    element.style.width = `${PAGE_W_PX}px`;
    element.style.overflow = "visible";
    element.style.height = "auto";
    element.style.transform = "none";

    // Allow two paint cycles so the browser reflows before we measure
    await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));

    const naturalH = element.scrollHeight;

    // Step 2 — if content is taller than one page, scale it down uniformly
    const scale = naturalH > PAGE_H_PX ? PAGE_H_PX / naturalH : 1;

    if (scale < 1) {
      element.style.transformOrigin = "top left";
      element.style.transform = `scale(${scale})`;
    }

    try {
      const html2pdf = (await import("html2pdf.js")).default;

      const opt = {
        margin: [8, 10, 8, 10],
        filename: `SAIL_Production_Performance_${selectedMonth}.pdf`,
        image: { type: "jpeg", quality: 0.98 },
        html2canvas: {
          scale: 2,
          useCORS: true,
          logging: false,
          backgroundColor: "#ffffff",
          windowWidth: PAGE_W_PX,
          // Capture only the scaled visual height to prevent a second blank page
          height: Math.ceil(naturalH * scale),
        },
        jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
        // Disable all automatic page breaks — we handle fit ourselves
        pagebreak: { mode: [] },
      };

      await html2pdf().from(element).set(opt).save();
    } catch (err) {
      console.error("PDF generation error:", err);
      alert("Failed to generate PDF. Please try again.");
    } finally {
      element.style.transform = "none";
      element.style.position = "absolute";
      element.style.width = "0";
      element.style.overflow = "hidden";
      element.style.height = "0";
      setPdfLoading(false);
    }
  };

  /* ═══════════════════════════════════════════════════
     RENDER
  ═══════════════════════════════════════════════════ */
  return (
    <DashboardLayout>
      {/* ── Page Header ── */}
      <div className="card-header-actions" style={{ marginBottom: "32px" }}>
        <div>
          <h1>Production Performance</h1>
          <p>
            SAIL: Production Performance during{" "}
            {selectedMonth ? formatDate(selectedMonth) : ""}
          </p>
        </div>

        <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
          {/* Month Selector */}
          {months.length > 0 && (
            <div
              className="filter-bar"
              style={{ margin: 0, padding: "8px 16px" }}
            >
              <Calendar
                size={16}
                style={{ color: "var(--text-secondary)", marginRight: "8px" }}
              />
              <select
                className="select-control"
                value={selectedMonth}
                onChange={(e) => setSelectedMonth(e.target.value)}
                style={{ background: "transparent", border: "none", padding: 0 }}
              >
                {months.map((m) => (
                  <option
                    key={m}
                    value={m}
                    style={{ backgroundColor: "var(--bg-secondary)" }}
                  >
                    {formatDate(m)}
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* Excel Download */}
          <button
            className="btn btn-secondary"
            onClick={handleDownloadExcel}
            disabled={loading || !reportData}
            title="Download Excel Spreadsheet"
            style={{ padding: "10px 16px", fontSize: "0.875rem" }}
          >
            <Download size={16} />
            <span>Excel</span>
          </button>

          {/* PDF Download — fixed */}
          <button
            className="btn"
            onClick={handleDownloadPdf}
            disabled={loading || !reportData || pdfLoading}
            title="Download PDF Report"
            style={{ padding: "10px 16px", fontSize: "0.875rem" }}
          >
            {pdfLoading ? (
              <>
                <Loader2
                  size={16}
                  style={{ animation: "spin 1s linear infinite" }}
                />
                <span>Generating…</span>
              </>
            ) : (
              <>
                <FileText size={16} />
                <span>Download PDF</span>
              </>
            )}
          </button>
        </div>
      </div>

      {/* ── States ── */}
      {loading ? (
        <div
          style={{
            display: "flex",
            justifyContent: "center",
            padding: "100px",
          }}
        >
          <div
            style={{
              width: "35px",
              height: "35px",
              border: "3px solid rgba(255,255,255,0.05)",
              borderTopColor: "var(--accent-blue)",
              borderRadius: "50%",
              animation: "spin 1s linear infinite",
            }}
          />
        </div>
      ) : error ? (
        <div
          className="card"
          style={{ textAlign: "center", padding: "60px 40px" }}
        >
          <AlertCircle
            size={48}
            style={{ color: "var(--accent-rose)", marginBottom: "16px" }}
          />
          <h2 style={{ marginBottom: "8px" }}>Error Loading Data</h2>
          <p>{error}</p>
        </div>
      ) : !reportData || reportData.items.length === 0 ? (
        <div
          className="card"
          style={{ textAlign: "center", padding: "60px 40px" }}
        >
          <Activity
            size={48}
            style={{ color: "var(--text-muted)", marginBottom: "16px" }}
          />
          <h2 style={{ marginBottom: "8px" }}>No Production Data</h2>
          <p style={{ maxWidth: "500px", margin: "0 auto 24px auto" }}>
            No performance metrics were found for{" "}
            {selectedMonth ? formatDate(selectedMonth) : "the selected month"}.
          </p>
        </div>
      ) : (
        /* ── Interactive Table ── */
        <div className="card" style={{ overflow: "hidden", maxWidth: "100%" }}>
          <div
            className="card-header-actions"
            style={{ marginBottom: "16px" }}
          >
            <h2>Production Performance Table</h2>
            <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
              Unit: &apos;000 T (except Oven Pushing in Nos./day)
            </span>
          </div>

          <div
            className="table-container"
            style={{
              maxHeight: "calc(100vh - 280px)",
              overflowY: "auto",
              overflowX: "auto",
              maxWidth: "100%",
            }}
          >
            <table className="mis-table omi-page-4-table">
              <thead>
                <tr>
                  <th
                    rowSpan={2}
                    style={{
                      verticalAlign: "middle",
                      zIndex: 10,
                      position: "sticky",
                      left: 0,
                      backgroundColor: "var(--bg-secondary)",
                    }}
                  >
                    Items
                  </th>
                  <th
                    rowSpan={2}
                    style={{
                      verticalAlign: "middle",
                      zIndex: 9,
                      position: "sticky",
                      left: "160px",
                      backgroundColor: "var(--bg-secondary)",
                    }}
                  >
                    Plant
                  </th>
                  <th
                    rowSpan={2}
                    style={{ verticalAlign: "middle", textAlign: "right" }}
                  >
                    {getFiscalYearLabel(selectedMonth)}
                  </th>
                  <th
                    colSpan={6}
                    style={{
                      textAlign: "center",
                      borderBottom: "1px solid var(--border-glass)",
                    }}
                  >
                    Month Performance:{" "}
                    {selectedMonth ? formatDate(selectedMonth) : ""}
                  </th>
                  <th
                    colSpan={6}
                    style={{
                      textAlign: "center",
                      borderBottom: "1px solid var(--border-glass)",
                    }}
                  >
                    YTD Performance (Apr-Mar)
                  </th>
                </tr>
                <tr>
                  <th style={{ textAlign: "right" }}>APP</th>
                  <th style={{ textAlign: "right" }}>Actual</th>
                  <th style={{ textAlign: "right" }}>Var</th>
                  <th style={{ textAlign: "right" }}>% Ful.</th>
                  <th style={{ textAlign: "right" }}>CPLY</th>
                  <th style={{ textAlign: "right" }}>% Gr.</th>
                  <th style={{ textAlign: "right" }}>APP</th>
                  <th style={{ textAlign: "right" }}>Actual</th>
                  <th style={{ textAlign: "right" }}>Var</th>
                  <th style={{ textAlign: "right" }}>% Ful.</th>
                  <th style={{ textAlign: "right" }}>CPLY</th>
                  <th style={{ textAlign: "right" }}>% Gr.</th>
                </tr>
              </thead>
              <tbody>
                {reportData.items.map((item) =>
                  item.plants.map((plantRow, plantIdx) => {
                    const isTotal =
                      plantRow.plant_name === "5 Plants" ||
                      plantRow.plant_name === "SAIL";
                    const rowClass =
                      plantRow.plant_name === "SAIL"
                        ? "row-highlight-sail"
                        : plantRow.plant_name === "5 Plants"
                          ? "row-highlight-5plants"
                          : "";

                    const mVar = plantRow.month_variance;
                    const mFul = plantRow.month_fulfillment;
                    const mGr = plantRow.month_growth;
                    const yVar = plantRow.ytd_variance;
                    const yFul = plantRow.ytd_fulfillment;
                    const yGr = plantRow.ytd_growth;

                    return (
                      <tr
                        key={`${item.db_name}-${plantRow.plant_name}`}
                        className={rowClass}
                      >
                        {plantIdx === 0 && (
                          <td
                            rowSpan={item.plants.length}
                            style={{
                              fontWeight: 600,
                              verticalAlign: "middle",
                              backgroundColor: "var(--bg-glass)",
                              position: "sticky",
                              left: 0,
                              zIndex: 5,
                              borderRight: "1px solid var(--border-glass)",
                              whiteSpace: "normal",
                              wordBreak: "break-word",
                              width: "160px",
                            }}
                          >
                            {item.display_name}
                          </td>
                        )}
                        <td
                          style={{
                            fontWeight: isTotal ? 700 : 500,
                            position: "sticky",
                            left: "160px",
                            backgroundColor: isTotal
                              ? "var(--bg-secondary)"
                              : "var(--bg-glass)",
                            zIndex: 4,
                            borderRight: "1px solid var(--border-glass)",
                          }}
                        >
                          {plantRow.plant_name}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: isTotal ? 700 : 400,
                          }}
                        >
                          {formatNumber(plantRow.annual_plan)}
                        </td>

                        {/* Month columns */}
                        <td style={{ textAlign: "right" }}>
                          {formatNumber(plantRow.month_plan)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 700,
                            color: "var(--text-primary)",
                          }}
                        >
                          {formatNumber(plantRow.month_actual)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 600,
                            color: getVarianceColorVar(mVar),
                          }}
                        >
                          {formatVariance(mVar)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 600,
                            color: getFulfillmentColorVar(mFul),
                          }}
                        >
                          {formatFulfillment(mFul)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            color: "var(--text-secondary)",
                          }}
                        >
                          {formatNumber(plantRow.month_cply)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 600,
                            color: getVarianceColorVar(mGr),
                          }}
                        >
                          {formatGrowth(mGr)}
                        </td>

                        {/* YTD columns */}
                        <td style={{ textAlign: "right" }}>
                          {formatNumber(plantRow.ytd_plan)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 700,
                            color: "var(--text-primary)",
                          }}
                        >
                          {formatNumber(plantRow.ytd_actual)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 600,
                            color: getVarianceColorVar(yVar),
                          }}
                        >
                          {formatVariance(yVar)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 600,
                            color: getFulfillmentColorVar(yFul),
                          }}
                        >
                          {formatFulfillment(yFul)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            color: "var(--text-secondary)",
                          }}
                        >
                          {formatNumber(plantRow.ytd_cply)}
                        </td>
                        <td
                          style={{
                            textAlign: "right",
                            fontWeight: 600,
                            color: getVarianceColorVar(yGr),
                          }}
                        >
                          {formatGrowth(yGr)}
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ═══════════════════════════════════════════════════
          HIDDEN PDF TEMPLATE
          — Uses ONLY hardcoded hex colors (no CSS variables)
            so html2pdf.js renders them correctly.
          — The wrapper div keeps it off-screen until
            handleDownloadPdf temporarily makes it static.
      ═══════════════════════════════════════════════════ */}
      {reportData && (
        <div
          style={{
            position: "absolute",
            left: "-9999px",
            top: 0,
            width: 0,
            height: 0,
            overflow: "hidden",
            pointerEvents: "none",
          }}
        >
          {/* ← THIS is the element html2pdf targets */}
          <div
            id="omi-page-4-pdf-template"
            style={{
              width: "720px",
              backgroundColor: "#ffffff",
              color: "#0f172a",
              padding: "16px 20px",
              fontFamily: "Calibri, Arial, sans-serif",
              boxSizing: "border-box",
            }}
          >
            {/* Header */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "flex-end",
                borderBottom: "2px solid #1e3a8a",
                paddingBottom: "8px",
                marginBottom: "12px",
              }}
            >
              <div>
                <div
                  style={{
                    fontSize: "14px",
                    fontWeight: "bold",
                    color: "#1e3a8a",
                    textTransform: "uppercase",
                    letterSpacing: "0.5px",
                  }}
                >
                  Steel Authority of India Limited
                </div>
                <div
                  style={{
                    fontSize: "11px",
                    fontWeight: "600",
                    color: "#475569",
                    marginTop: "2px",
                  }}
                >
                  Production Performance Report — {formatDate(selectedMonth)}
                </div>
              </div>
              <div style={{ textAlign: "right" }}>
                <div
                  style={{
                    fontSize: "8.5pt",
                    color: "#64748b",
                    fontWeight: "500",
                  }}
                >
                  Unit: &apos;000 T (except Oven Pushing in Nos./day)
                </div>
                <div
                  style={{
                    fontSize: "7.5pt",
                    color: "#94a3b8",
                    marginTop: "2px",
                  }}
                >
                  Generated:{" "}
                  {new Date().toLocaleDateString("en-US", {
                    day: "2-digit",
                    month: "short",
                    year: "numeric",
                  })}
                </div>
              </div>
            </div>

            {/* PDF Table */}
            <table
              style={{
                width: "100%",
                borderCollapse: "collapse",
                fontSize: "9pt",
                color: "#0f172a",
                tableLayout: "auto",
              }}
            >
              <thead>
                <tr style={{ height: "22px" }}>
                  <th
                    rowSpan={2}
                    style={{
                      border: "1px solid #94a3b8",
                      backgroundColor: "#1e3a8a",
                      color: "#ffffff",
                      fontWeight: "bold",
                      textAlign: "left",
                      padding: "4px 6px",
                      whiteSpace: "normal",
                      wordBreak: "break-word",
                      maxWidth: "90px",
                      verticalAlign: "middle",
                    }}
                  >
                    Items
                  </th>
                  <th
                    rowSpan={2}
                    style={{
                      border: "1px solid #94a3b8",
                      backgroundColor: "#1e3a8a",
                      color: "#ffffff",
                      fontWeight: "bold",
                      textAlign: "left",
                      padding: "4px 6px",
                      whiteSpace: "nowrap",
                      verticalAlign: "middle",
                    }}
                  >
                    Plant
                  </th>
                  <th
                    rowSpan={2}
                    style={{
                      border: "1px solid #94a3b8",
                      backgroundColor: "#1e3a8a",
                      color: "#ffffff",
                      fontWeight: "bold",
                      textAlign: "right",
                      padding: "4px 6px",
                      whiteSpace: "nowrap",
                      verticalAlign: "middle",
                    }}
                  >
                    {getFiscalYearLabel(selectedMonth)}
                  </th>
                  <th
                    colSpan={6}
                    style={{
                      border: "1px solid #94a3b8",
                      backgroundColor: "#1e3a8a",
                      color: "#ffffff",
                      fontWeight: "bold",
                      textAlign: "center",
                      padding: "3px 4px",
                      whiteSpace: "nowrap",
                    }}
                  >
                    Month Performance: {formatDate(selectedMonth)}
                  </th>
                  <th
                    colSpan={6}
                    style={{
                      border: "1px solid #94a3b8",
                      backgroundColor: "#1e3a8a",
                      color: "#ffffff",
                      fontWeight: "bold",
                      textAlign: "center",
                      padding: "3px 4px",
                      whiteSpace: "nowrap",
                    }}
                  >
                    YTD Performance (Apr-Mar)
                  </th>
                </tr>
                <tr style={{ height: "18px" }}>
                  {[
                    "APP",
                    "Actual",
                    "Var",
                    "% Ful.",
                    "CPLY",
                    "% Gr.",
                    "APP",
                    "Actual",
                    "Var",
                    "% Ful.",
                    "CPLY",
                    "% Gr.",
                  ].map((label, i) => (
                    <th
                      key={i}
                      style={{
                        border: "1px solid #94a3b8",
                        backgroundColor: "#2563eb",
                        color: "#ffffff",
                        fontWeight: "bold",
                        textAlign: "right",
                        padding: "3px 5px",
                        whiteSpace: "nowrap",
                      }}
                    >
                      {label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {reportData.items.map((item) =>
                  item.plants.map((plantRow, plantIdx) => {
                    const isSail = plantRow.plant_name === "SAIL";
                    const isFivePlants = plantRow.plant_name === "5 Plants";
                    const isTotal = isSail || isFivePlants;

                    const rowBgColor = isSail
                      ? "#e2e8f0"
                      : isFivePlants
                        ? "#f1f5f9"
                        : "#ffffff";
                    const rowFontWeight = isTotal ? "700" : "400";

                    const mVar = plantRow.month_variance;
                    const mFul = plantRow.month_fulfillment;
                    const mGr = plantRow.month_growth;
                    const yVar = plantRow.ytd_variance;
                    const yFul = plantRow.ytd_fulfillment;
                    const yGr = plantRow.ytd_growth;

                    return (
                      <tr
                        key={`pdf-${item.db_name}-${plantRow.plant_name}`}
                        style={{
                          backgroundColor: rowBgColor,
                          fontWeight: rowFontWeight,
                          height: "15px",
                        }}
                      >
                        {plantIdx === 0 && (
                          <td
                            rowSpan={item.plants.length}
                            style={{
                              border: "1px solid #94a3b8",
                              fontWeight: "700",
                              verticalAlign: "middle",
                              padding: "3px 5px",
                              backgroundColor: "#ffffff",
                              color: "#1e3a8a",
                              lineHeight: "1.2",
                              whiteSpace: "normal",
                              wordBreak: "break-word",
                            }}
                          >
                            {item.display_name}
                          </td>
                        )}
                        <td
                          style={{
                            border: "1px solid #94a3b8",
                            padding: "2px 5px",
                            textAlign: "left",
                            whiteSpace: "nowrap",
                          }}
                        >
                          {plantRow.plant_name}
                        </td>
                        <td
                          style={{
                            border: "1px solid #94a3b8",
                            padding: "2px 5px",
                            textAlign: "right",
                            whiteSpace: "nowrap",
                          }}
                        >
                          {formatNumber(plantRow.annual_plan)}
                        </td>

                        {/* Month columns */}
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap" }}>
                          {formatNumber(plantRow.month_plan)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: "#000000", fontWeight: "700" }}>
                          {formatNumber(plantRow.month_actual)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: getVarianceColor(mVar), fontWeight: "600" }}>
                          {formatVariance(mVar)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: getFulfillmentColor(mFul), fontWeight: "600" }}>
                          {formatFulfillment(mFul)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: "#475569" }}>
                          {formatNumber(plantRow.month_cply)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: getVarianceColor(mGr), fontWeight: "600" }}>
                          {formatGrowth(mGr)}
                        </td>

                        {/* YTD columns */}
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap" }}>
                          {formatNumber(plantRow.ytd_plan)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: "#000000", fontWeight: "700" }}>
                          {formatNumber(plantRow.ytd_actual)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: getVarianceColor(yVar), fontWeight: "600" }}>
                          {formatVariance(yVar)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: getFulfillmentColor(yFul), fontWeight: "600" }}>
                          {formatFulfillment(yFul)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: "#475569" }}>
                          {formatNumber(plantRow.ytd_cply)}
                        </td>
                        <td style={{ border: "1px solid #94a3b8", padding: "2px 5px", textAlign: "right", whiteSpace: "nowrap", color: getVarianceColor(yGr), fontWeight: "600" }}>
                          {formatGrowth(yGr)}
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>

            {/* Footer */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                borderTop: "1px solid #cbd5e1",
                paddingTop: "6px",
                marginTop: "12px",
                fontSize: "7pt",
                color: "#64748b",
              }}
            >
              <div>CONFIDENTIAL — FOR INTERNAL USE ONLY</div>
              <div>Page 1 of 1</div>
            </div>
          </div>
        </div>
      )}

      {/* ── Global Styles ── */}
      <style jsx global>{`
        @keyframes spin {
          to {
            transform: rotate(360deg);
          }
        }

        .row-highlight-5plants {
          background-color: rgba(59, 130, 246, 0.08) !important;
          font-weight: 600;
        }
        .row-highlight-5plants:hover td {
          background-color: rgba(59, 130, 246, 0.12) !important;
        }

        .row-highlight-sail {
          background-color: rgba(6, 182, 212, 0.12) !important;
          font-weight: 700;
          border-bottom: 2px solid rgba(6, 182, 212, 0.3) !important;
        }
        .row-highlight-sail:hover td {
          background-color: rgba(6, 182, 212, 0.18) !important;
        }

        .omi-page-4-table th {
          white-space: nowrap;
        }
      `}</style>
    </DashboardLayout>
  );
}
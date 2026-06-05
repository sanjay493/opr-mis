"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
import { 
  Calendar, 
  Download, 
  Printer, 
  Activity, 
  TrendingUp, 
  TrendingDown, 
  AlertCircle 
} from "lucide-react";

export default function OmiPage4() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState("");
  const [reportData, setReportData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function fetchMonths() {
      try {
        const res = await fetch("/api/reports/months");
        if (res.ok) {
          const data = await res.json();
          setMonths(data);
          if (data.length > 0) {
            setSelectedMonth(data[0]); // default to latest
          }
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
      maximumFractionDigits: decimals
    });
  };

  const formatVariance = (val, decimals = 1) => {
    if (val === null || val === undefined) return "-";
    const prefix = val > 0 ? "+" : "";
    return `${prefix}${Number(val).toLocaleString(undefined, {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals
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

  const handleDownloadExcel = () => {
    if (!selectedMonth) return;
    window.location.href = `/api/reports/omi-page-4/${selectedMonth}/excel`;
  };

  const handlePrint = () => {
    window.print();
  };

  return (
    <DashboardLayout>
      <div className="card-header-actions" style={{ marginBottom: "32px" }}>
        <div>
          <h1>Production Performance</h1>
          <p>SAIL: Production Performance during {selectedMonth ? formatDate(selectedMonth) : ""}</p>
        </div>

        <div style={{ display: "flex", gap: "12px", alignItems: "center" }}>
          {months.length > 0 && (
            <div className="filter-bar" style={{ margin: 0, padding: "8px 16px" }}>
              <Calendar size={16} style={{ color: "var(--text-secondary)", marginRight: "8px" }} />
              <select
                className="select-control"
                value={selectedMonth}
                onChange={(e) => setSelectedMonth(e.target.value)}
                style={{ background: "transparent", border: "none", padding: 0 }}
              >
                {months.map(m => (
                  <option key={m} value={m} style={{ backgroundColor: "var(--bg-secondary)" }}>
                    {formatDate(m)}
                  </option>
                ))}
              </select>
            </div>
          )}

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

          <button 
            className="btn" 
            onClick={handlePrint} 
            disabled={loading || !reportData}
            title="Print / Save as PDF"
            style={{ padding: "10px 16px", fontSize: "0.875rem" }}
          >
            <Printer size={16} />
            <span>Print PDF</span>
          </button>
        </div>
      </div>

      {loading ? (
        <div style={{ display: "flex", justifyContent: "center", padding: "100px" }}>
          <div style={{
            width: "35px",
            height: "35px",
            border: "3px solid rgba(255,255,255,0.05)",
            borderTopColor: "var(--accent-blue)",
            borderRadius: "50%",
            animation: "spin 1s linear infinite"
          }}></div>
        </div>
      ) : error ? (
        <div className="card" style={{ textAlign: "center", padding: "60px 40px" }}>
          <AlertCircle size={48} style={{ color: "var(--accent-rose)", marginBottom: "16px" }} />
          <h2 style={{ marginBottom: "8px" }}>Error Loading Data</h2>
          <p>{error}</p>
        </div>
      ) : !reportData || reportData.items.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "60px 40px" }}>
          <Activity size={48} style={{ color: "var(--text-muted)", marginBottom: "16px" }} />
          <h2 style={{ marginBottom: "8px" }}>No Production Data</h2>
          <p style={{ maxWidth: "500px", margin: "0 auto 24px auto" }}>
            No performance metrics were found for {selectedMonth ? formatDate(selectedMonth) : "the selected month"}.
          </p>
        </div>
      ) : (
        <div className="card" style={{ overflow: "hidden", maxWidth: "100%" }}>
          <div className="card-header-actions" style={{ marginBottom: "16px" }}>
            <h2>Production Performance Table</h2>
            <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
              Unit: &apos;000 T (except Oven Pushing in Nos./day)
            </span>
          </div>

          <div className="table-container" style={{ maxHeight: "calc(100vh - 280px)", overflowY: "auto", overflowX: "auto", maxWidth: "100%" }}>
            <table className="mis-table omi-page-4-table">
              <thead>
                <tr>
                  <th rowSpan={2} style={{ verticalAlign: "middle", zIndex: 10, position: "sticky", left: 0, backgroundColor: "var(--bg-secondary)" }}>
                    Items
                  </th>
                  <th rowSpan={2} style={{ verticalAlign: "middle", zIndex: 9, position: "sticky", left: "160px", backgroundColor: "var(--bg-secondary)" }}>
                    Plant
                  </th>
                  <th rowSpan={2} style={{ verticalAlign: "middle", textAlign: "right" }}>
                    {getFiscalYearLabel(selectedMonth)}
                  </th>
                  <th colSpan={6} style={{ textAlign: "center", borderBottom: "1px solid var(--border-glass)" }}>
                    Month Performance: {selectedMonth ? formatDate(selectedMonth) : ""}
                  </th>
                  <th colSpan={6} style={{ textAlign: "center", borderBottom: "1px solid var(--border-glass)" }}>
                    YTD Performance (Apr-Mar)
                  </th>
                </tr>
                <tr>
                  {/* Monthly sub-headers */}
                  <th style={{ textAlign: "right" }}>APP</th>
                  <th style={{ textAlign: "right" }}>Actual</th>
                  <th style={{ textAlign: "right" }}>Var</th>
                  <th style={{ textAlign: "right" }}>% Ful.</th>
                  <th style={{ textAlign: "right" }}>CPLY</th>
                  <th style={{ textAlign: "right" }}>% Gr.</th>
                  {/* YTD sub-headers */}
                  <th style={{ textAlign: "right" }}>APP</th>
                  <th style={{ textAlign: "right" }}>Actual</th>
                  <th style={{ textAlign: "right" }}>Var</th>
                  <th style={{ textAlign: "right" }}>% Ful.</th>
                  <th style={{ textAlign: "right" }}>CPLY</th>
                  <th style={{ textAlign: "right" }}>% Gr.</th>
                </tr>
              </thead>
              <tbody>
                {reportData.items.map((item) => {
                  return item.plants.map((plantRow, plantIdx) => {
                    const isTotal = plantRow.plant_name === "5 Plants" || plantRow.plant_name === "SAIL";
                    const rowClass = plantRow.plant_name === "SAIL" 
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
                      <tr key={`${item.db_name}-${plantRow.plant_name}`} className={rowClass}>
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
                              width: "160px"
                            }}
                          >
                            {item.display_name}
                          </td>
                        )}
                        <td style={{ 
                          fontWeight: isTotal ? 700 : 500,
                          position: "sticky",
                          left: "160px",
                          backgroundColor: isTotal ? "var(--bg-secondary)" : "var(--bg-glass)",
                          zIndex: 4,
                          borderRight: "1px solid var(--border-glass)"
                        }}>
                          {plantRow.plant_name}
                        </td>
                        <td style={{ textAlign: "right", fontWeight: isTotal ? 700 : 400 }}>
                          {formatNumber(plantRow.annual_plan)}
                        </td>
                        
                        {/* Month columns */}
                        <td style={{ textAlign: "right" }}>
                          {formatNumber(plantRow.month_plan)}
                        </td>
                        <td style={{ textAlign: "right", fontWeight: 700, color: "var(--text-primary)" }}>
                          {formatNumber(plantRow.month_actual)}
                        </td>
                        <td style={{ 
                          textAlign: "right", 
                          fontWeight: 600,
                          color: mVar === null ? "inherit" : mVar >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)" 
                        }}>
                          {formatVariance(mVar)}
                        </td>
                        <td style={{ 
                          textAlign: "right",
                          fontWeight: 600,
                          color: mFul === null ? "inherit" : mFul >= 100 ? "var(--accent-emerald)" : mFul >= 90 ? "var(--accent-gold)" : "var(--accent-rose)"
                        }}>
                          {formatFulfillment(mFul)}
                        </td>
                        <td style={{ textAlign: "right", color: "var(--text-secondary)" }}>
                          {formatNumber(plantRow.month_cply)}
                        </td>
                        <td style={{ 
                          textAlign: "right",
                          fontWeight: 600,
                          color: mGr === null ? "inherit" : mGr >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)"
                        }}>
                          {formatGrowth(mGr)}
                        </td>

                        {/* YTD columns */}
                        <td style={{ textAlign: "right" }}>
                          {formatNumber(plantRow.ytd_plan)}
                        </td>
                        <td style={{ textAlign: "right", fontWeight: 700, color: "var(--text-primary)" }}>
                          {formatNumber(plantRow.ytd_actual)}
                        </td>
                        <td style={{ 
                          textAlign: "right", 
                          fontWeight: 600,
                          color: yVar === null ? "inherit" : yVar >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)" 
                        }}>
                          {formatVariance(yVar)}
                        </td>
                        <td style={{ 
                          textAlign: "right",
                          fontWeight: 600,
                          color: yFul === null ? "inherit" : yFul >= 100 ? "var(--accent-emerald)" : yFul >= 90 ? "var(--accent-gold)" : "var(--accent-rose)"
                        }}>
                          {formatFulfillment(yFul)}
                        </td>
                        <td style={{ textAlign: "right", color: "var(--text-secondary)" }}>
                          {formatNumber(plantRow.ytd_cply)}
                        </td>
                        <td style={{ 
                          textAlign: "right",
                          fontWeight: 600,
                          color: yGr === null ? "inherit" : yGr >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)"
                        }}>
                          {formatGrowth(yGr)}
                        </td>
                      </tr>
                    );
                  });
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Embedded Styles for custom highlights and Print Stylesheets */}
      <style jsx global>{`
        /* Spin animation for loader */
        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        /* Glassmorphism row highlight customization */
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

        /* Responsive styling for the table elements */
        .omi-page-4-table th {
          white-space: nowrap;
        }

        /* Print styling rules */
        @media print {
          @page {
            size: A4 landscape;
            margin: 6mm 8mm;
          }

          body {
            background: #ffffff !important;
            color: #000000 !important;
            font-family: Calibri, Arial, sans-serif !important;
          }

          /* Hide UI Layout Elements */
          .sidebar,
          .filter-bar,
          .card-header-actions,
          header,
          footer,
          button,
          .btn {
            display: none !important;
          }

          .app-container {
            display: block !important;
            min-height: auto !important;
            background: transparent !important;
          }

          .main-content {
            margin-left: 0 !important;
            padding: 0 !important;
            width: 100% !important;
            min-height: auto !important;
            background: transparent !important;
          }

          .card {
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            padding: 0 !important;
            margin: 0 !important;
            backdrop-filter: none !important;
            -webkit-backdrop-filter: none !important;
          }

          /* Clean, well-bordered print table */
          .table-container {
            border: none !important;
            margin-top: 0 !important;
            overflow: visible !important;
            max-height: none !important;
          }

          .mis-table {
            width: 100% !important;
            border-collapse: collapse !important;
            font-size: 7.5pt !important; /* Compact size to fit 15 columns on A4 Landscape */
            page-break-inside: auto;
          }

          .mis-table tr {
            page-break-inside: avoid;
            page-break-after: auto;
          }

          .mis-table th,
          .mis-table td {
            border: 1px solid #64748b !important; /* Darker border for photocopy clarity */
            padding: 3px 5px !important;
            color: #000000 !important;
            background: transparent !important;
            position: static !important; /* Unfix sticky positions on print */
            font-family: Calibri, Arial, sans-serif !important;
          }

          .mis-table th {
            background-color: #f1f5f9 !important;
            font-weight: bold !important;
            text-transform: uppercase;
            font-size: 7pt !important;
          }

          /* Print highlight styling */
          .row-highlight-5plants {
            background-color: #f8fafc !important;
            font-weight: bold !important;
          }
          
          .row-highlight-sail {
            background-color: #e2e8f0 !important;
            font-weight: bold !important;
            border-top: 1px double #000000 !important;
            border-bottom: 2px double #000000 !important;
          }

          /* Clean font coloring on print */
          .mis-table td[style*="color: var(--accent-emerald)"],
          .mis-table td[style*="color: var(--accent-rose)"],
          .mis-table td[style*="color: var(--accent-gold)"] {
            font-weight: bold !important;
          }
        }
      `}</style>
    </DashboardLayout>
  );
}

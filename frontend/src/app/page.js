"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "./components/DashboardLayout";
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer 
} from "recharts";
import { 
  Calendar, 
  TrendingUp, 
  TrendingDown, 
  Activity, 
  FileText,
  AlertCircle
} from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState("");
  const [summaryData, setSummaryData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchMonths() {
      try {
        const res = await fetch("/api/reports/months");
        if (res.ok) {
          const data = await res.json();
          setMonths(data);
          if (data.length > 0) {
            setSelectedMonth(data[0]); // Default to latest month
          }
        }
      } catch (err) {
        console.error("Error fetching months:", err);
      }
    }
    fetchMonths();
  }, []);

  useEffect(() => {
    if (!selectedMonth) {
      setLoading(false);
      return;
    }

    async function fetchSummary() {
      setLoading(true);
      try {
        const res = await fetch(`/api/reports/summary/${selectedMonth}`);
        if (res.ok) {
          const data = await res.json();
          setSummaryData(data);
        }
      } catch (err) {
        console.error("Error fetching summary:", err);
      } finally {
        setLoading(false);
      }
    }
    fetchSummary();
  }, [selectedMonth]);

  const formatDate = (mStr) => {
    if (!mStr) return "";
    const [year, month] = mStr.split("-");
    const date = new Date(year, parseInt(month) - 1, 1);
    return date.toLocaleDateString("en-US", { month: "long", year: "numeric" });
  };

  // Helper to format chart data
  const chartData = summaryData.map(item => ({
    name: item.item_name,
    Plan: item.month_app,
    Actual: item.month_actual,
    CPLY: item.month_cply
  }));

  return (
    <DashboardLayout>
      <div className="card-header-actions" style={{ marginBottom: "32px" }}>
        <div>
          <h1>SAIL Operations Summary</h1>
          <p>Monthly Informatics Overview Dashboard</p>
        </div>
        
        {months.length > 0 && (
          <div className="filter-bar" style={{ margin: 0 }}>
            <Calendar size={18} style={{ color: "var(--text-secondary)" }} />
            <select
              className="select-control"
              value={selectedMonth}
              onChange={(e) => setSelectedMonth(e.target.value)}
            >
              {months.map(m => (
                <option key={m} value={m}>{formatDate(m)}</option>
              ))}
            </select>
          </div>
        )}
      </div>

      {loading ? (
        <div style={{ display: "flex", justifyContent: "center", padding: "100px" }}>
          <div style={{
            width: "30px",
            height: "30px",
            border: "3px solid rgba(255,255,255,0.05)",
            borderTopColor: "var(--accent-blue)",
            borderRadius: "50%",
            animation: "spin 1s linear infinite"
          }}></div>
        </div>
      ) : months.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "60px 40px" }}>
          <AlertCircle size={48} style={{ color: "var(--accent-gold)", marginBottom: "16px" }} />
          <h2 style={{ marginBottom: "8px" }}>No Data Available</h2>
          <p style={{ maxWidth: "500px", margin: "0 auto 24px auto" }}>
            The database is currently empty. To get started, please upload a monthly informatics report (PDF or Excel).
          </p>
          <Link href="/upload" className="btn">
            Upload Report File
          </Link>
        </div>
      ) : (
        <>
          {/* Summary Cards Grid */}
          <div className="dashboard-grid">
            {summaryData.map((item) => {
              const growth = item.month_growth || 0;
              const isPositive = growth >= 0;
              const cardClass = item.item_name.toLowerCase().replace(" ", "-");
              
              return (
                <div key={item.id} className={`summary-card ${cardClass}`}>
                  <div className="summary-title">{item.item_name}</div>
                  
                  <div className="summary-value-row">
                    <span className="summary-value">
                      {item.month_actual ? (item.month_actual / 1000).toFixed(3) : "0.000"}
                    </span>
                    <span className="summary-unit">MT</span>
                  </div>

                  <div className="progress-container">
                    <div 
                      className="progress-bar" 
                      style={{ 
                        width: `${Math.min(item.month_fulfillment || 0, 100)}%`,
                        backgroundColor: isPositive ? "var(--accent-emerald)" : "var(--accent-rose)"
                      }}
                    ></div>
                  </div>

                  <div className="summary-details">
                    <div>
                      <div style={{ color: "var(--text-muted)", fontSize: "0.65rem" }}>TARGET / FULFILL</div>
                      <span style={{ fontWeight: 600 }}>
                        {item.month_app ? (item.month_app / 1000).toFixed(3) : "0.000"} MT ({item.month_fulfillment || 0}%)
                      </span>
                    </div>
                    
                    <div style={{ textAlign: "right" }}>
                      <div style={{ color: "var(--text-muted)", fontSize: "0.65rem" }}>GROWTH (CPLY)</div>
                      <span className={`growth-badge ${isPositive ? "growth-positive" : "growth-negative"}`}>
                        {isPositive ? <TrendingUp size={12} /> : <TrendingDown size={12} />}
                        {growth > 0 ? `+${growth}` : growth}%
                      </span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Chart & Table Panels */}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(450px, 1fr))", gap: "24px" }}>
            <div className="card">
              <h2>Production Performance Comparison</h2>
              <div style={{ width: "100%", height: "350px", marginTop: "20px" }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={chartData}
                    margin={{ top: 20, right: 30, left: 0, bottom: 5 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="name" stroke="var(--text-secondary)" fontSize={12} />
                    <YAxis stroke="var(--text-secondary)" fontSize={12} label={{ value: "Qty ('000 T)", angle: -95, position: 'insideLeft', fill: 'var(--text-secondary)', style: {textAnchor: 'middle'} }} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: "var(--bg-secondary)", borderColor: "var(--border-glass)" }}
                      labelStyle={{ color: "var(--text-primary)", fontWeight: 600 }}
                    />
                    <Legend wrapperStyle={{ fontSize: 12, paddingTop: 10 }} />
                    <Bar dataKey="Plan" name="Target Plan" fill="var(--accent-blue)" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="Actual" name="Actual Prod." fill="var(--accent-emerald)" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="CPLY" name="Last Year Act. (CPLY)" fill="var(--accent-steel)" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="card">
              <h2>Detailed Monthly Stats</h2>
              <div className="table-container">
                <table className="mis-table">
                  <thead>
                    <tr>
                      <th>Production Item</th>
                      <th style={{ textAlign: "right" }}>Target (APP)</th>
                      <th style={{ textAlign: "right" }}>Actual</th>
                      <th style={{ textAlign: "right" }}>% Fulfillment</th>
                      <th style={{ textAlign: "right" }}>CPLY</th>
                      <th style={{ textAlign: "right" }}>% Growth</th>
                    </tr>
                  </thead>
                  <tbody>
                    {summaryData.map((item) => {
                      const growth = item.month_growth || 0;
                      return (
                        <tr key={item.id}>
                          <td style={{ fontWeight: 500 }}>{item.item_name}</td>
                          <td style={{ textAlign: "right" }}>{item.month_app?.toLocaleString() || "0"} T</td>
                          <td style={{ textAlign: "right", fontWeight: 600, color: "var(--text-primary)" }}>
                            {item.month_actual?.toLocaleString() || "0"} T
                          </td>
                          <td style={{ textAlign: "right", color: item.month_fulfillment >= 100 ? "var(--accent-emerald)" : "var(--text-primary)" }}>
                            {item.month_fulfillment || 0}%
                          </td>
                          <td style={{ textAlign: "right", color: "var(--text-secondary)" }}>{item.month_cply?.toLocaleString() || "0"} T</td>
                          <td style={{ textAlign: "right", color: growth >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)", fontWeight: 600 }}>
                            {growth > 0 ? `+${growth}` : growth}%
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}

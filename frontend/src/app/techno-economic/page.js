"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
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
import { Calendar, Activity } from "lucide-react";

export default function TechnoEconomicPage() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState("");
  const [paramsData, setParamsData] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchMonths() {
      try {
        const res = await fetch("/api/reports/months");
        if (res.ok) {
          const data = await res.json();
          setMonths(data);
          if (data.length > 0) {
            setSelectedMonth(data[0]);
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

    async function fetchParams() {
      setLoading(true);
      try {
        const res = await fetch(`/api/reports/techno-economic/${selectedMonth}`);
        if (res.ok) {
          const data = await res.json();
          setParamsData(data);
        }
      } catch (err) {
        console.error("Error fetching techno-economic data:", err);
      } finally {
        setLoading(false);
      }
    }
    fetchParams();
  }, [selectedMonth]);

  const formatDate = (mStr) => {
    if (!mStr) return "";
    const [year, month] = mStr.split("-");
    const date = new Date(year, parseInt(month) - 1, 1);
    return date.toLocaleDateString("en-US", { month: "long", year: "numeric" });
  };

  // Prepare chart data for comparative visualization
  // Display actual values vs YTD values
  const chartData = paramsData.map(item => ({
    name: item.parameter_name,
    Actual: item.month_actual,
    YTD: item.ytd_actual
  }));

  return (
    <DashboardLayout>
      <div className="card-header-actions" style={{ marginBottom: "32px" }}>
        <div>
          <h1>Techno-Economic Parameters</h1>
          <p>Key efficiency metrics and techno-economic performance factors</p>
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
        <div style={{ display: "flex", justifyContent: "center", padding: "80px" }}>
          <div style={{
            width: "30px",
            height: "30px",
            border: "3px solid rgba(255,255,255,0.05)",
            borderTopColor: "var(--accent-blue)",
            borderRadius: "50%",
            animation: "spin 1s linear infinite"
          }}></div>
        </div>
      ) : paramsData.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "40px" }}>
          <Activity size={36} style={{ color: "var(--text-muted)", marginBottom: "12px" }} />
          <h3>No Techno-Economic Data Found</h3>
          <p style={{ marginTop: "8px" }}>Please verify if the PDF report contains the techno-economic statistics table.</p>
        </div>
      ) : (
        <>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(450px, 1fr))", gap: "24px" }}>
            {/* Table Card */}
            <div className="card">
              <h2>Efficiency Parameters Performance</h2>
              <div className="table-container" style={{ marginTop: "24px" }}>
                <table className="mis-table">
                  <thead>
                    <tr>
                      <th>Key Parameter</th>
                      <th>Unit</th>
                      <th style={{ textAlign: "right" }}>{selectedMonth ? formatDate(selectedMonth) : "Month Actual"}</th>
                      <th style={{ textAlign: "right" }}>YTD Actual</th>
                      <th style={{ textAlign: "right" }}>YTD CPLY</th>
                    </tr>
                  </thead>
                  <tbody>
                    {paramsData.map((item) => {
                      return (
                        <tr key={item.id}>
                          <td style={{ fontWeight: 600 }}>{item.parameter_name}</td>
                          <td style={{ color: "var(--text-secondary)" }}>{item.unit}</td>
                          <td style={{ 
                            textAlign: "right", 
                            fontWeight: 700,
                            color: "var(--accent-gold)"
                          }}>
                            {item.month_actual?.toFixed(2) ?? "-"}
                          </td>
                          <td style={{ textAlign: "right", fontWeight: 600 }}>{item.ytd_actual?.toFixed(2) ?? "-"}</td>
                          <td style={{ textAlign: "right", color: "var(--text-secondary)" }}>{item.ytd_cply?.toFixed(2) ?? "-"}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Visualizer Card */}
            <div className="card">
              <h2>Monthly vs YTD Actual Comparison</h2>
              <div style={{ width: "100%", height: "300px", marginTop: "24px" }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="name" stroke="var(--text-secondary)" fontSize={11} />
                    <YAxis stroke="var(--text-secondary)" fontSize={11} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: "var(--bg-secondary)", borderColor: "var(--border-glass)" }}
                    />
                    <Legend wrapperStyle={{ fontSize: 11 }} />
                    <Bar dataKey="Actual" name="Monthly Actual" fill="var(--accent-blue)" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="YTD" name="YTD Actual" fill="var(--accent-gold)" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}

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
import { Calendar, Layers } from "lucide-react";

export default function PlantsPage() {
  const [months, setMonths] = useState([]);
  const [selectedMonth, setSelectedMonth] = useState("");
  const [plantData, setPlantData] = useState([]);
  const [activePlant, setActivePlant] = useState("BSP"); // Default to Bhilai Steel Plant
  const [loading, setLoading] = useState(true);

  const plantsList = ["BSP", "DSP", "RSP", "BSL", "ISP", "ASP", "SSP", "VISP"];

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

    async function fetchPlantDetails() {
      setLoading(true);
      try {
        const res = await fetch(`/api/reports/plants/${selectedMonth}`);
        if (res.ok) {
          const data = await res.json();
          setPlantData(data);
        }
      } catch (err) {
        console.error("Error fetching plant data:", err);
      } finally {
        setLoading(false);
      }
    }
    fetchPlantDetails();
  }, [selectedMonth]);

  const formatDate = (mStr) => {
    if (!mStr) return "";
    const [year, month] = mStr.split("-");
    const date = new Date(year, parseInt(month) - 1, 1);
    return date.toLocaleDateString("en-US", { month: "long", year: "numeric" });
  };

  // Filter items belonging to the active plant
  const activePlantItems = plantData.filter(item => item.plant_name === activePlant);

  // Chart data for process comparison (filter out total metrics for cleaner process comparison chart)
  const chartData = activePlantItems
    .filter(item => !item.item_name.includes("(Tot)") && !item.item_name.includes("Total") && item.item_name !== "Pig Iron")
    .map(item => ({
      name: item.item_name.split("(")[0], // Shorten name
      Plan: item.month_plan,
      Actual: item.month_actual
    }));

  const getPlantFullName = (code) => {
    const names = {
      BSP: "Bhilai Steel Plant",
      DSP: "Durgapur Steel Plant",
      RSP: "Rourkela Steel Plant",
      BSL: "Bokaro Steel Plant",
      ISP: "IISCO Steel Plant",
      ASP: "Alloy Steels Plant",
      SSP: "Salem Steel Plant",
      VISP: "Visvesvaraya Iron and Steel Plant"
    };
    return names[code] || code;
  };

  return (
    <DashboardLayout>
      <div className="card-header-actions" style={{ marginBottom: "32px" }}>
        <div>
          <h1>Plant-wise Production Details</h1>
          <p>Integrated steel plants operational statistics breakdown</p>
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

      {/* Plant Tabs */}
      <div className="tab-container">
        {plantsList.map((plant) => (
          <button
            key={plant}
            className={`tab-btn ${activePlant === plant ? "active" : ""}`}
            onClick={() => setActivePlant(plant)}
          >
            {plant}
          </button>
        ))}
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
      ) : activePlantItems.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "40px" }}>
          <Layers size={36} style={{ color: "var(--text-muted)", marginBottom: "12px" }} />
          <h3>No Data Extracted for {getPlantFullName(activePlant)}</h3>
          <p style={{ marginTop: "8px" }}>Please check if the OMI PDF uploaded contains statistics for this plant.</p>
        </div>
      ) : (
        <>
          {/* Chart for the selected plant */}
          {chartData.length > 0 && (
            <div className="card" style={{ marginBottom: "32px" }}>
              <h2>{getPlantFullName(activePlant)} Process Outputs</h2>
              <div style={{ width: "100%", height: "260px", marginTop: "20px" }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                    <XAxis dataKey="name" stroke="var(--text-secondary)" fontSize={11} />
                    <YAxis stroke="var(--text-secondary)" fontSize={11} />
                    <Tooltip 
                      contentStyle={{ backgroundColor: "var(--bg-secondary)", borderColor: "var(--border-glass)" }}
                    />
                    <Legend wrapperStyle={{ fontSize: 11 }} />
                    <Bar dataKey="Plan" name="Target Plan" fill="var(--accent-blue)" radius={[3, 3, 0, 0]} />
                    <Bar dataKey="Actual" name="Actual Output" fill="var(--accent-cyan)" radius={[3, 3, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          {/* Plant Stats Table */}
          <div className="card">
            <div className="card-header-actions">
              <h2>{getPlantFullName(activePlant)} Production Table</h2>
              <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Unit: '000 T (except Oven Pushing in Nos/day)</span>
            </div>
            
            <div className="table-container">
              <table className="mis-table">
                <thead>
                  <tr>
                    <th rowspan="2" style={{ verticalAlign: "middle" }}>Process/Item</th>
                    <th colspan="5" style={{ textAlign: "center", borderBottom: "1px solid var(--border-glass)" }}>Monthly Performance</th>
                    <th colspan="4" style={{ textAlign: "center", borderBottom: "1px solid var(--border-glass)" }}>YTD Performance (Apr-Mar)</th>
                  </tr>
                  <tr>
                    <th style={{ textAlign: "right" }}>Plan</th>
                    <th style={{ textAlign: "right" }}>Actual</th>
                    <th style={{ textAlign: "right" }}>% Fulfil.</th>
                    <th style={{ textAlign: "right" }}>CPLY</th>
                    <th style={{ textAlign: "right" }}>% Growth</th>
                    <th style={{ textAlign: "right" }}>Plan</th>
                    <th style={{ textAlign: "right" }}>Actual</th>
                    <th style={{ textAlign: "right" }}>% Fulfil.</th>
                    <th style={{ textAlign: "right" }}>% Growth</th>
                  </tr>
                </thead>
                <tbody>
                  {activePlantItems.map((item) => {
                    const isTotalRow = item.item_name.includes("(Tot)") || item.item_name.includes("Total") || item.item_name === "Crude Steel" || item.item_name === "Saleable Steel";
                    const rowClass = isTotalRow ? "row-highlight-cyan" : "";
                    const mGrowth = item.month_growth || 0;
                    const yGrowth = item.ytd_growth || 0;

                    return (
                      <tr key={item.id} className={rowClass}>
                        <td style={{ fontWeight: isTotalRow ? 600 : 400 }}>{item.item_name}</td>
                        <td style={{ textAlign: "right" }}>{item.month_plan?.toLocaleString() ?? "-"}</td>
                        <td style={{ textAlign: "right", fontWeight: 600 }}>{item.month_actual?.toLocaleString() ?? "-"}</td>
                        <td style={{ textAlign: "right", color: item.month_fulfillment >= 100 ? "var(--accent-emerald)" : "var(--text-primary)" }}>
                          {item.month_fulfillment ? `${item.month_fulfillment}%` : "-"}
                        </td>
                        <td style={{ textAlign: "right", color: "var(--text-secondary)" }}>{item.month_cply?.toLocaleString() ?? "-"}</td>
                        <td style={{ textAlign: "right", color: mGrowth >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)", fontWeight: 600 }}>
                          {item.month_growth !== null ? `${mGrowth > 0 ? "+" : ""}${mGrowth}%` : "-"}
                        </td>
                        
                        <td style={{ textAlign: "right" }}>{item.ytd_plan?.toLocaleString() ?? "-"}</td>
                        <td style={{ textAlign: "right", fontWeight: 600 }}>{item.ytd_actual?.toLocaleString() ?? "-"}</td>
                        <td style={{ textAlign: "right", color: item.ytd_fulfillment >= 100 ? "var(--accent-emerald)" : "var(--text-primary)" }}>
                          {item.ytd_fulfillment ? `${item.ytd_fulfillment}%` : "-"}
                        </td>
                        <td style={{ textAlign: "right", color: yGrowth >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)", fontWeight: 600 }}>
                          {item.ytd_growth !== null ? `${yGrowth > 0 ? "+" : ""}${yGrowth}%` : "-"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </DashboardLayout>
  );
}

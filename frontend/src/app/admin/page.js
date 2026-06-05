"use client";

import { useEffect, useState } from "react";
import DashboardLayout from "../components/DashboardLayout";
import { UserPlus, Users, Trash2, ShieldAlert } from "lucide-react";

export default function AdminPage() {
  const [users, setUsers] = useState([]);
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("viewer");
  
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState(null);

  useEffect(() => {
    fetchUsers();
  }, []);

  async function fetchUsers() {
    setLoading(true);
    try {
      const res = await fetch("/api/auth/users");
      if (res.ok) {
        const data = await res.json();
        setUsers(data);
      }
    } catch (err) {
      console.error("Failed to load users:", err);
    } finally {
      setLoading(false);
    }
  }

  const handleRegister = async (e) => {
    e.preventDefault();
    setMessage(null);

    try {
      const res = await fetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, email, password, role })
      });

      const data = await res.json();

      if (res.ok) {
        setMessage({ type: "success", text: `User "${data.username}" successfully registered!` });
        setUsername("");
        setEmail("");
        setPassword("");
        setRole("viewer");
        fetchUsers();
      } else {
        setMessage({ type: "error", text: data.detail || "Registration failed." });
      }
    } catch (err) {
      console.error("Register error:", err);
      setMessage({ type: "error", text: "Network error occurred." });
    }
  };

  const handleDeleteUser = async (userId, userDisplay) => {
    if (!confirm(`Are you sure you want to permanently delete user "${userDisplay}"?`)) {
      return;
    }
    
    setMessage(null);
    try {
      const res = await fetch(`/api/auth/users/${userId}`, {
        method: "DELETE"
      });

      const data = await res.json();

      if (res.ok) {
        setMessage({ type: "success", text: data.detail || `Deleted user "${userDisplay}".` });
        fetchUsers();
      } else {
        setMessage({ type: "error", text: data.detail || "Deletion failed." });
      }
    } catch (err) {
      console.error("Delete error:", err);
      setMessage({ type: "error", text: "Network error occurred." });
    }
  };

  return (
    <DashboardLayout requiredRole={["administrator"]}>
      <div style={{ marginBottom: "32px" }}>
        <h1>User Management Panel</h1>
        <p>Manage intranet system access, permissions, and security roles</p>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 2fr", gap: "24px" }}>
        {/* Register User Card */}
        <div className="card">
          <h2>Create New User</h2>
          
          {message && (
            <div className={message.type === "success" ? "badge badge-success" : "error-banner"} style={{ width: "100%", padding: 12, marginBottom: 16 }}>
              {message.text}
            </div>
          )}

          <form onSubmit={handleRegister}>
            <div className="form-group">
              <label className="form-label" htmlFor="reg-username">Username</label>
              <input
                id="reg-username"
                type="text"
                className="form-control"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Enter username"
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="reg-email">Email Address</label>
              <input
                id="reg-email"
                type="email"
                className="form-control"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="email@example.com"
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="reg-password">Password</label>
              <input
                id="reg-password"
                type="password"
                className="form-control"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Min 8 characters"
                minLength={8}
                required
              />
            </div>

            <div className="form-group" style={{ marginBottom: "24px" }}>
              <label className="form-label" htmlFor="reg-role">Access Role</label>
              <select
                id="reg-role"
                className="form-control"
                value={role}
                onChange={(e) => setRole(e.target.value)}
                required
              >
                <option value="viewer">Viewer (Read-only reports)</option>
                <option value="editor">Editor (Upload & edit data)</option>
                <option value="administrator">Administrator (Full control)</option>
              </select>
            </div>

            <button
              type="submit"
              className="btn"
              style={{ width: "100%", height: "46px" }}
            >
              <UserPlus size={16} />
              <span>Register User</span>
            </button>
          </form>
        </div>

        {/* Users List Card */}
        <div className="card">
          <h2>Active Intranet Users</h2>
          <div className="table-container" style={{ marginTop: "24px" }}>
            {loading ? (
              <div style={{ display: "flex", justifyContent: "center", padding: "40px" }}>
                <div style={{
                  width: "24px",
                  height: "24px",
                  border: "2px solid rgba(255,255,255,0.05)",
                  borderTopColor: "var(--accent-blue)",
                  borderRadius: "50%",
                  animation: "spin 1s linear infinite"
                }}></div>
              </div>
            ) : users.length === 0 ? (
              <p style={{ padding: "20px", color: "var(--text-secondary)", textAlign: "center" }}>
                No active users found.
              </p>
            ) : (
              <table className="mis-table">
                <thead>
                  <tr>
                    <th>User Profile</th>
                    <th>Email</th>
                    <th>Security Role</th>
                    <th style={{ textAlign: "right" }}>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {users.map((u) => (
                    <tr key={u.id}>
                      <td style={{ fontWeight: 600 }}>{u.username}</td>
                      <td style={{ color: "var(--text-secondary)" }}>{u.email}</td>
                      <td>
                        <span style={{ 
                          fontWeight: 600, 
                          color: u.role === "administrator" ? "var(--accent-rose)" : u.role === "editor" ? "var(--accent-cyan)" : "var(--text-secondary)",
                          fontSize: "0.85rem",
                          textTransform: "uppercase"
                        }}>
                          {u.role}
                        </span>
                      </td>
                      <td style={{ textAlign: "right" }}>
                        <button
                          className="btn btn-secondary"
                          style={{ padding: "6px 12px", borderColor: "rgba(244, 63, 94, 0.2)", color: "var(--accent-rose)" }}
                          onClick={() => handleDeleteUser(u.id, u.username)}
                        >
                          <Trash2 size={14} />
                          <span>Delete</span>
                        </button>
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

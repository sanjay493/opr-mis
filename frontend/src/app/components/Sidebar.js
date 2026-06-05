"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { 
  BarChart3, 
  Upload, 
  Settings, 
  Layers, 
  LineChart, 
  LogOut, 
  User,
  FileText 
} from "lucide-react";

export default function Sidebar({ user, onLogout }) {
  const pathname = usePathname();
  const router = useRouter();

  if (!user) return null;

  const links = [
    { name: "Dashboard Summary", href: "/", icon: BarChart3, roles: ["viewer", "editor", "administrator"] },
    { name: "Plant-wise Production", href: "/plants", icon: Layers, roles: ["viewer", "editor", "administrator"] },
    { name: "Techno-Economic", href: "/techno-economic", icon: LineChart, roles: ["viewer", "editor", "administrator"] },
    { name: "Production Performance", href: "/omi-page-4", icon: FileText, roles: ["viewer", "editor", "administrator"] },
    { name: "Upload Reports", href: "/upload", icon: Upload, roles: ["editor", "administrator"] },
    { name: "User Management", href: "/admin", icon: Settings, roles: ["administrator"] },
  ];

  const filteredLinks = links.filter(link => link.roles.includes(user.role));

  const handleLogout = async () => {
    try {
      const res = await fetch("/api/auth/logout", { method: "POST" });
      if (res.ok) {
        onLogout();
        router.push("/login");
      }
    } catch (err) {
      console.error("Logout failed:", err);
    }
  };

  return (
    <aside className="sidebar">
      <div className="nav-logo">
        <BarChart3 size={24} className="icon-blue" style={{ color: "var(--accent-blue)" }} />
        <span className="logo-text">OPR-MIS</span>
        <span className="logo-tag">SAIL</span>
      </div>

      <nav style={{ flex: 1 }}>
        <ul className="nav-links">
          {filteredLinks.map((link) => {
            const Icon = link.icon;
            const isActive = pathname === link.href;
            return (
              <li 
                key={link.href} 
                className={`nav-item ${isActive ? "active" : ""}`}
              >
                <Link href={link.href}>
                  <Icon size={18} />
                  <span>{link.name}</span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      <div className="nav-footer">
        <div className="user-profile-summary">
          <div className="avatar">
            {user.username.substring(0, 2).toUpperCase()}
          </div>
          <div className="user-info">
            <span className="username">{user.username}</span>
            <span className="role-badge">{user.role}</span>
          </div>
        </div>
        <button className="btn-logout" onClick={handleLogout}>
          <LogOut size={16} />
          <span>Logout</span>
        </button>
      </div>
    </aside>
  );
}

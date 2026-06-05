import "./globals.css";

export const metadata = {
  title: "OPR-MIS - Operations Monthly Informatics",
  description: "Intranet Management Information System (MIS) for Monthly Operations Performance Reporting",
};

export const viewport = {
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        {children}
      </body>
    </html>
  );
}

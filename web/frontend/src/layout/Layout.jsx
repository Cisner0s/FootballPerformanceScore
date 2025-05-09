// src/layout/Layout.jsx
import { Outlet } from "react-router-dom";
import { useEffect } from "react";
import { themeChange } from "theme-change";

export default function Layout() {
  useEffect(() => {
    themeChange(false);
  }, []);

  return (
    <div data-theme="dark" className="min-h-screen bg-base-200 text-base-content">
      <Outlet />
    </div>
  );
}

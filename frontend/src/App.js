import React from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Toaster } from "@/components/ui/sonner";
import axios from "axios";
import UniversalLogin from "@/pages/UniversalLogin";
import TelecallerDashboard from "@/pages/TelecallerDashboard";
import ManagerDashboard from "@/pages/ManagerDashboard";
import AgentPortal from "@/pages/AgentPortal";
import AdminCRMPanel from "@/pages/AdminCRMPanel";
import SalesManagerDashboard from "@/pages/SalesManagerDashboard";
import FinanceManagerDashboard from "@/pages/FinanceManagerDashboard";
import HRManagerDashboard from "@/pages/HRManagerDashboard";
import SocialMediaDashboard from "@/pages/SocialMediaDashboard";
import InHouseTelecallerDashboard from "@/pages/InHouseTelecallerDashboard";
import ContentStrategistDashboard from "@/pages/ContentStrategistDashboard";
import VideographerDashboard from "@/pages/VideographerDashboard";
import EditorDashboard from "@/pages/EditorDashboard";
import GraphicDesignerDashboard from "@/pages/GraphicDesignerDashboard";
import "@/App.css";

axios.defaults.baseURL = process.env.REACT_APP_BACKEND_URL;
axios.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});
axios.interceptors.response.use(r => r, error => {
  if (error.response?.status === 401) { localStorage.clear(); window.location.href = "/login"; }
  return Promise.reject(error);
});

function ProtectedRoute({ children, allowedRoles }) {
  const token = localStorage.getItem("token");
  const user = JSON.parse(localStorage.getItem("user") || "null");
  if (!token || !user) return <Navigate to="/login" />;
  if (allowedRoles && !allowedRoles.includes(user.role)) return <Navigate to="/login" />;
  return children;
}

function useHideBadge() {
  React.useEffect(() => {
    const hide = () => {
      const badge = document.getElementById('emergent-badge');
      if (badge) badge.remove();
    };
    hide();
    const t = setInterval(hide, 500);
    const obs = new MutationObserver(hide);
    obs.observe(document.body, { childList: true });
    return () => { obs.disconnect(); clearInterval(t); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
}

function App() {
  useHideBadge();
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<UniversalLogin />} />
        <Route path="/telecaller" element={<ProtectedRoute allowedRoles={["telecaller"]}><TelecallerDashboard /></ProtectedRoute>} />
        <Route path="/manager" element={<ProtectedRoute allowedRoles={["district_manager"]}><ManagerDashboard /></ProtectedRoute>} />
        <Route path="/agent" element={<ProtectedRoute allowedRoles={["agent"]}><AgentPortal /></ProtectedRoute>} />
        <Route path="/dashboard" element={<ProtectedRoute allowedRoles={["admin"]}><AdminCRMPanel /></ProtectedRoute>} />
        <Route path="/sales-manager" element={<ProtectedRoute allowedRoles={["sales_manager"]}><SalesManagerDashboard /></ProtectedRoute>} />
        <Route path="/finance" element={<ProtectedRoute allowedRoles={["finance_manager"]}><FinanceManagerDashboard /></ProtectedRoute>} />
        <Route path="/hr-manager" element={<ProtectedRoute allowedRoles={["hr_manager"]}><HRManagerDashboard /></ProtectedRoute>} />
        <Route path="/social-media" element={<ProtectedRoute allowedRoles={["social_media_manager"]}><SocialMediaDashboard /></ProtectedRoute>} />
        <Route path="/influencer-outreach" element={<ProtectedRoute allowedRoles={["inhouse_telecaller"]}><InHouseTelecallerDashboard /></ProtectedRoute>} />
        <Route path="/content-strategist" element={<ProtectedRoute allowedRoles={["content_strategist"]}><ContentStrategistDashboard /></ProtectedRoute>} />
        <Route path="/videographer" element={<ProtectedRoute allowedRoles={["videographer"]}><VideographerDashboard /></ProtectedRoute>} />
        <Route path="/editor" element={<ProtectedRoute allowedRoles={["editor"]}><EditorDashboard /></ProtectedRoute>} />
        <Route path="/graphic-designer" element={<ProtectedRoute allowedRoles={["graphic_designer"]}><GraphicDesignerDashboard /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
      <Toaster richColors position="top-right" />
    </BrowserRouter>
  );
}

export default App;

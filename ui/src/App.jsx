import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./auth/AuthContext";
import RequireRole from "./auth/RequireRole";
import AdminPanelPage from "./features/admin/AdminPanelPage";
import LoginPage from "./features/auth/LoginPage";
import CabinetDashboardPage from "./features/cabinet/CabinetDashboardPage";
import MyLeavesPage from "./features/cabinet/MyLeavesPage";
import MyPayrollAndDocsPage from "./features/cabinet/MyPayrollAndDocsPage";
import DocumentsPage from "./features/hr/DocumentsPage";
import EmployeesPage from "./features/hr/EmployeesPage";
import LeaveApprovalsPage from "./features/hr/LeaveApprovalsPage";
import RecruitmentPage from "./features/hr/RecruitmentPage";
import PayrollAndReportsPage from "./features/reports/PayrollAndReportsPage";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />

          <Route
            path="/cabinet"
            element={
              <RequireRole allowedRoles={["Employee", "HR", "Admin"]}>
                <CabinetDashboardPage />
              </RequireRole>
            }
          />
          <Route
            path="/cabinet/leaves"
            element={
              <RequireRole allowedRoles={["Employee", "HR", "Admin"]}>
                <MyLeavesPage />
              </RequireRole>
            }
          />
          <Route
            path="/cabinet/payroll"
            element={
              <RequireRole allowedRoles={["Employee", "HR", "Admin"]}>
                <MyPayrollAndDocsPage />
              </RequireRole>
            }
          />

          <Route
            path="/hr/employees"
            element={
              <RequireRole allowedRoles={["HR", "Admin"]}>
                <EmployeesPage />
              </RequireRole>
            }
          />
          <Route
            path="/hr/leaves"
            element={
              <RequireRole allowedRoles={["HR", "Admin"]}>
                <LeaveApprovalsPage />
              </RequireRole>
            }
          />
          <Route
            path="/hr/recruitment"
            element={
              <RequireRole allowedRoles={["HR", "Admin"]}>
                <RecruitmentPage />
              </RequireRole>
            }
          />
          <Route
            path="/hr/documents"
            element={
              <RequireRole allowedRoles={["HR", "Admin"]}>
                <DocumentsPage />
              </RequireRole>
            }
          />
          <Route
            path="/reports"
            element={
              <RequireRole allowedRoles={["HR", "Admin"]}>
                <PayrollAndReportsPage />
              </RequireRole>
            }
          />

          <Route
            path="/admin"
            element={
              <RequireRole allowedRoles={["Admin"]}>
                <AdminPanelPage />
              </RequireRole>
            }
          />

          <Route path="*" element={<Navigate to="/cabinet" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

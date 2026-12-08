import React from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "./AuthContext";

export default function RequireRole({ allowedRoles, children }) {
  const { user, loading } = useAuth();

  if (loading) {
    return <div className="login-wrapper">Loading session...</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  const roleName = user.role?.name;
  if (allowedRoles && !allowedRoles.includes(roleName)) {
    return <Navigate to="/cabinet" replace />;
  }

  return children;
}

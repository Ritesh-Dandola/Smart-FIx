import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Navbar } from "./components/Navbar";
import { ProtectedRoute } from "./components/ProtectedRoute";
import { AuthProvider } from "./context/AuthContext";
import { CreateRequestPage } from "./pages/CreateRequestPage";
import { EmployeeDashboard } from "./pages/EmployeeDashboard";
import { EngineerDashboard } from "./pages/EngineerDashboard";
import { LoginPage } from "./pages/LoginPage";
import { RegisterPage } from "./pages/RegisterPage";
import { RequestDetailPage } from "./pages/RequestDetailPage";
import { RequestListPage } from "./pages/RequestListPage";
import { UpdateRequestPage } from "./pages/UpdateRequestPage";

export function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navbar />
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route
            path="/employee/dashboard"
            element={
              <ProtectedRoute allowedRoles={["Employee"]}>
                <EmployeeDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/engineer/dashboard"
            element={
              <ProtectedRoute allowedRoles={["Engineer"]}>
                <EngineerDashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/requests"
            element={
              <ProtectedRoute allowedRoles={["Employee", "Engineer"]}>
                <RequestListPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/requests/new"
            element={
              <ProtectedRoute allowedRoles={["Employee"]}>
                <CreateRequestPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/requests/:id"
            element={
              <ProtectedRoute allowedRoles={["Employee", "Engineer"]}>
                <RequestDetailPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/requests/:id/edit"
            element={
              <ProtectedRoute allowedRoles={["Employee", "Engineer"]}>
                <UpdateRequestPage />
              </ProtectedRoute>
            }
          />

          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;

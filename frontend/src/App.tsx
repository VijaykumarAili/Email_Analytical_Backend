import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import DepartmentPage from "./pages/Departmentpage";
import { Dashboard } from "./pages/Dashboard";
import { Home } from "./pages/Home";

export default function App() {
  return (
    <BrowserRouter>
      <div className="flex">
        <Sidebar />
        <div className="ml-64 flex-1">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/analytics" element={<Dashboard />} />
            <Route
              path="/department/:department"
              element={<DepartmentPage />}
            />
            <Route path="/Dashboard" element={<Dashboard />} />
            <Route path="*" element={<Navigate to="/department/business" />} />
          </Routes>
        </div>
      </div>
    </BrowserRouter>
  );
}
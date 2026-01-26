// src/App.tsx
import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { AppLayout } from "./layout/AppLayout";
import { Home } from "./pages/Home";
import { Dashboard } from "./pages/Dashboard";
import { Business } from "./pages/Business";
import { Finance } from "./pages/Finance";
import { Commercial } from "./pages/Commercial";
import { Service } from "./pages/Service";

const App: React.FC = () => {
  return (
    <Router>
      <AppLayout>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/analytics" element={<Dashboard />} />
          <Route path="/business" element={<Business />} />
          <Route path="/finance" element={<Finance />} />
          <Route path="/commercial" element={<Commercial />} />
          <Route path="/service" element={<Service />} />
        </Routes>
      </AppLayout>
    </Router>
  );
};

export default App;

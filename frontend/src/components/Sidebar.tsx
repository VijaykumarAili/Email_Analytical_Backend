import { NavLink } from "react-router-dom";
import { Briefcase, Headphones, TrendingUp } from "lucide-react";

const Sidebar = () => {
  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    isActive
      ? "bg-blue-600 flex items-center px-4 py-3 rounded-lg"
      : "flex items-center px-4 py-3 text-gray-300 hover:bg-gray-800 rounded-lg";

  return (
    <div className="w-64 h-screen bg-gray-900 text-white fixed">
      {/* Logo / Title */}
      <div className="p-6 border-b border-gray-800">
        <NavLink
          to="/"
          className="text-2xl font-bold hover:text-blue-400 transition"
        >
          Email
        </NavLink>
      </div>

      <nav className="p-4 space-y-2">
        <NavLink to="/" className={navLinkClass}>
          <TrendingUp size={20} className="mr-3" /> Home
        </NavLink>

        <NavLink to="/department/business" className={navLinkClass}>
          <Briefcase size={20} className="mr-3" /> Business
        </NavLink>

        <NavLink to="/department/service" className={navLinkClass}>
          <Headphones size={20} className="mr-3" /> Service
        </NavLink>

        <NavLink to="/department/commercial" className={navLinkClass}>
          <TrendingUp size={20} className="mr-3" /> Commercial
        </NavLink>

        <NavLink to="/dashboard" className={navLinkClass}>
          <TrendingUp size={20} className="mr-3" /> Dashboard
        </NavLink>
      </nav>
    </div>
  );
};

export default Sidebar;
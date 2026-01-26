import { NavLink } from "react-router-dom";
import { Briefcase, Headphones, TrendingUp } from "lucide-react";

const Sidebar = () => {
  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    isActive
      ? "bg-blue-600 flex items-center px-4 py-3 rounded-lg"
      : "flex items-center px-4 py-3 text-gray-300 hover:bg-gray-800 rounded-lg";

  return (
    <div className="w-64 h-screen bg-gray-900 text-white fixed">
      <div className="p-6 border-b border-gray-800">
        <h2 className="text-2xl font-bold">EmailIQ</h2>
      </div>

      <nav className="p-4 space-y-2">
        <NavLink to="/department/business" className={navLinkClass}>
          <Briefcase size={20} className="mr-3" /> Business
        </NavLink>

        <NavLink to="/department/service" className={navLinkClass}>
          <Headphones size={20} className="mr-3" /> Service
        </NavLink>

        <NavLink to="/department/commercial" className={navLinkClass}>
          <TrendingUp size={20} className="mr-3" /> Commercial
        </NavLink>
      </nav>
    </div>
  );
};

export default Sidebar;

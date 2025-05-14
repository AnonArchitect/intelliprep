import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

/**
 * Navigation bar component
 * Shows app logo, navigation links, and logout button
 */
const Navbar = () => {
  const { logout } = useAuthStore();
  const navigate = useNavigate();
  
  // Handle logout
  const handleLogout = () => {
    logout();
    navigate('/login');
  };
  
  return (
    <nav className="bg-surface shadow-sm">
      <div className="container flex items-center justify-between py-md">
        {/* Logo */}
        <Link to="/dashboard" className="flex items-center">
          <span className="text-primary font-bold text-xl">IntelliPrep</span>
        </Link>
        
        {/* Navigation links */}
        <div className="flex items-center gap-md">
          <Link to="/dashboard" className="hover:text-primary">Dashboard</Link>
          <Link to="/upload-resume" className="hover:text-primary">Upload Resume</Link>
          
          {/* Logout button */}
          <button 
            onClick={handleLogout}
            className="btn btn-outline ml-md"
          >
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;

import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import { useEffect, useState } from 'react';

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
  
  // State to track active path
  const [activePath, setActivePath] = useState('');
  
  // Update active path when location changes
  useEffect(() => {
    const path = window.location.pathname;
    setActivePath(path);
  }, []);

  // Shared link styles
  const linkBaseStyle = {
    padding: '0.5rem 0.75rem',
    color: '#4b5563',
    fontWeight: '500',
    fontSize: '0.95rem',
    borderRadius: '0.375rem',
    transition: 'all 0.2s ease',
    display: 'inline-block',
    textDecoration: 'none'
  };

  const linkActiveStyle = {
    ...linkBaseStyle,
    backgroundColor: 'rgba(37, 99, 235, 0.1)',
    color: '#2563eb',
    fontWeight: '600'
  };

  const linkHoverStyle = {
    backgroundColor: 'rgba(37, 99, 235, 0.05)',
    color: '#2563eb'
  };

  return (
    <nav style={{ 
      backgroundColor: 'white', 
      boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)', 
      position: 'sticky',
      top: 0,
      zIndex: 100
    }}>
      <div style={{ 
        maxWidth: '1200px', 
        margin: '0 auto', 
        padding: '1rem 1.25rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        {/* Logo */}
        <Link to="/dashboard" style={{ 
          textDecoration: 'none',
          display: 'flex', 
          alignItems: 'center'
        }}>
          <img 
            src="/IntelliPrepLogo.jpg" 
            alt="IntelliPrep Logo" 
            style={{ 
              height: '50px',
              objectFit: 'contain'
            }}
          />
        </Link>
        
        {/* Navigation links */}
        <div style={{ 
          display: 'flex', 
          alignItems: 'center', 
          gap: '0.5rem'
        }}>
          <Link 
            to="/dashboard" 
            style={activePath === '/dashboard' ? linkActiveStyle : linkBaseStyle}
            onMouseEnter={(e) => {
              if (activePath !== '/dashboard') {
                Object.assign(e.target.style, linkHoverStyle);
              }
            }}
            onMouseLeave={(e) => {
              if (activePath !== '/dashboard') {
                Object.assign(e.target.style, linkBaseStyle);
              }
            }}
          >
            Dashboard
          </Link>
          <Link 
            to="/upload-resume" 
            style={activePath === '/upload-resume' ? linkActiveStyle : linkBaseStyle}
            onMouseEnter={(e) => {
              if (activePath !== '/upload-resume') {
                Object.assign(e.target.style, linkHoverStyle);
              }
            }}
            onMouseLeave={(e) => {
              if (activePath !== '/upload-resume') {
                Object.assign(e.target.style, linkBaseStyle);
              }
            }}
          >
            Upload Resume
          </Link>
          
          {/* Logout button */}
          <button 
            onClick={handleLogout}
            style={{ 
              marginLeft: '0.75rem',
              padding: '0.5rem 0.875rem',
              borderRadius: '0.375rem',
              backgroundColor: 'transparent',
              border: '1px solid #2563eb',
              color: '#2563eb',
              fontWeight: '500',
              cursor: 'pointer',
              transition: 'all 0.2s ease',
              fontSize: '0.95rem',
              boxShadow: '0 1px 2px rgba(0, 0, 0, 0.05)'
            }}
            onMouseEnter={(e) => {
              Object.assign(e.target.style, {
                backgroundColor: 'rgba(37, 99, 235, 0.05)',
              });
            }}
            onMouseLeave={(e) => {
              Object.assign(e.target.style, {
                backgroundColor: 'transparent',
              });
            }}
          >
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;

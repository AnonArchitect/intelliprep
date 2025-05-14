import { Navigate, Outlet } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

/**
 * Protected route component
 * Redirects to login page if user is not authenticated
 */
const ProtectedRoute = () => {
  const { token } = useAuthStore();
  
  // If no token is present, redirect to login page
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  
  // Otherwise, render the child routes
  return <Outlet />;
};

export default ProtectedRoute;

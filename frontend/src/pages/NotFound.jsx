import { Link } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

/**
 * NotFound page component
 * Shown when a user navigates to an invalid route
 */
const NotFound = () => {
  const { token } = useAuthStore();
  
  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-background">
      <div className="card text-center" style={{ maxWidth: '500px' }}>
        <h1 className="text-primary">404</h1>
        <h2 className="mb-md">Page Not Found</h2>
        
        <p className="mb-lg">
          The page you are looking for doesn't exist or has been moved.
        </p>
        
        <Link 
          to={token ? "/dashboard" : "/login"} 
          className="btn btn-primary"
        >
          {token ? "Back to Dashboard" : "Back to Login"}
        </Link>
      </div>
    </div>
  );
};

export default NotFound;

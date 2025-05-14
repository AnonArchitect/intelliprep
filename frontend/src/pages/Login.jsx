import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';

/**
 * Login page component
 * Handles user authentication with email and password
 */
const Login = () => {
  // Form state
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [formError, setFormError] = useState('');
  
  // Auth store
  const { login, loading, error } = useAuthStore();
  const navigate = useNavigate();
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError('');
    
    // Basic validation
    if (!email || !password) {
      setFormError('Please enter both email and password');
      return;
    }
    
    // Attempt login
    const success = await login(email, password);
    
    // Redirect on success
    if (success) {
      navigate('/dashboard');
    }
  };
  
  return (
    <div className="flex items-center justify-center min-h-screen bg-background">
      <div className="card" style={{ width: '400px', maxWidth: '100%' }}>
        {/* Header */}
        <div className="text-center mb-lg">
          <h1 className="text-primary">IntelliPrep</h1>
          <p className="text-secondary">Sign in to your account</p>
        </div>
        
        {/* Error messages */}
        {(error || formError) && (
          <div className="alert alert-danger mb-md">
            {formError || error}
          </div>
        )}
        
        {/* Login form */}
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="your@email.com"
              disabled={loading}
            />
          </div>
          
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              disabled={loading}
            />
          </div>
          
          <button 
            type="submit" 
            className="btn btn-primary w-100 mt-md"
            disabled={loading}
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>
        
        {/* Sign up link */}
        <div className="text-center mt-lg">
          <p>
            Don't have an account?{' '}
            <Link to="/signup" className="text-primary">
              Sign up
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;

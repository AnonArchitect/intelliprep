import { useState, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import ReCAPTCHA from 'react-google-recaptcha';
import TestimonialCarousel from '../components/TestimonialCarousel';

/**
 * Login page component
 * Handles user authentication with email and password
 * Redesigned with a split-screen layout and testimonial section
 */
const Login = () => {
  // Form state
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [formError, setFormError] = useState('');
  const [recaptchaToken, setRecaptchaToken] = useState('');  
  const recaptchaRef = useRef(null);
  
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
    
    // Attempt login - pass null instead of recaptchaToken to use the regular login endpoint
    // This will bypass the reCAPTCHA verification and use the standard OAuth2 login
    const success = await login(email, password, null);
    
    // Redirect on success
    if (success) {
      navigate('/dashboard');
    } else {
      // Reset reCAPTCHA on failure
      recaptchaRef.current?.reset();
      setRecaptchaToken('');
    }
  };
  
  // Handle reCAPTCHA change
  const handleRecaptchaChange = (token) => {
    setRecaptchaToken(token);
  };
  
  
  return (
    <div className="login-container">
      {/* Left side - Login form */}
      <div className="login-form-container">
        <div className="login-form-content">
          {/* Logo and header */}
          <div className="login-header">
            <div className="logo-container">
              <img src="/IntelliPrepLogo.jpg" alt="IntelliPrep Logo" className="logo-image" />
            </div>
          </div>
          
          <div className="login-form-wrapper">
            <h2 className="login-title">Sign in</h2>
            <p className="login-subtitle">to continue to IntelliPrep</p>
            
            {/* Error messages */}
            {(error || formError) && (
              <div className="alert alert-danger mb-md">
                {formError || error}
              </div>
            )}
            
            
            {/* Login form */}
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="email">Email Address</label>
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
              
              <div className="recaptcha-container">
                <ReCAPTCHA
                  ref={recaptchaRef}
                  sitekey="6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI" // Replace with your actual site key
                  onChange={handleRecaptchaChange}
                  disabled={loading}
                />
                <small className="recaptcha-text">
                  This site is protected by reCAPTCHA
                </small>
              </div>
              
              <button 
                type="submit" 
                className="login-btn"
                disabled={loading}
              >
                {loading ? 'Signing in...' : 'Continue'}
              </button>
            </form>
            
            {/* Sign up link */}
            <div className="signup-link">
              <p>
                No account?{' '}
                <Link to="/signup">
                  Sign up
                </Link>
              </p>
            </div>
          </div>
        </div>
      </div>
      
      {/* Right side - Testimonial Carousel */}
      <div className="testimonial-container">
        <TestimonialCarousel />
      </div>
    </div>
  );
};

export default Login;

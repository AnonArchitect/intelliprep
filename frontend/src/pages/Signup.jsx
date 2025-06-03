import { useState, useRef } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/authStore';
import ReCAPTCHA from 'react-google-recaptcha';
import TestimonialCarousel from '../components/TestimonialCarousel';

/**
 * Signup page component
 * Handles new user registration
 * Styled to match the redesigned login page
 */
const Signup = () => {
  // Form state
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [formError, setFormError] = useState('');
  const [recaptchaToken, setRecaptchaToken] = useState('');
  const recaptchaRef = useRef(null);
  
  // Auth store
  const { signup, loading, error } = useAuthStore();
  const navigate = useNavigate();
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    setFormError('');
    
    // Basic validation
    if (!email || !password || !confirmPassword) {
      setFormError('Please fill in all fields');
      return;
    }
    
    // Password match validation
    if (password !== confirmPassword) {
      setFormError('Passwords do not match');
      return;
    }
    
    // Password strength validation
    if (password.length < 8) {
      setFormError('Password must be at least 8 characters');
      return;
    }
    
    // Check reCAPTCHA
    if (!recaptchaToken) {
      setFormError('Please complete the CAPTCHA verification');
      return;
    }
    
    // Attempt signup
    const success = await signup(email, password, recaptchaToken);
    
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
  
  // Google OAuth signup handler
  const handleGoogleSignup = () => {
    // This would be implemented to handle Google OAuth signup
    console.log('Google signup clicked');
  };
  
  return (
    <div className="login-container">
      {/* Left side - Signup form */}
      <div className="login-form-container">
        <div className="login-form-content">
          {/* Logo and header */}
          <div className="login-header">
            <div className="logo-container">
              <img src="/IntelliPrepLogo.jpg" alt="IntelliPrep Logo" className="logo-image" />
            </div>
          </div>
          
          <div className="login-form-wrapper">
            <h2 className="login-title">Sign up</h2>
            <p className="login-subtitle">Create your IntelliPrep account</p>
            
            {/* Error messages */}
            {(error || formError) && (
              <div className="alert alert-danger mb-md">
                {formError || error}
              </div>
            )}
            
            {/* Google signup button */}
            <button 
              type="button" 
              className="google-login-btn"
              onClick={handleGoogleSignup}
            >
              <svg width="18" height="18" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
                <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
                <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
                <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
                <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
              </svg>
              Continue with Google
            </button>
            
            <div className="divider">
              <span>or</span>
            </div>
            
            {/* Signup form */}
            <form onSubmit={handleSubmit}>
              <div className="form-group">
                <label htmlFor="email">Email address</label>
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
                <small className="recaptcha-text">Must be at least 8 characters</small>
              </div>
              
              <div className="form-group">
                <label htmlFor="confirmPassword">Confirm Password</label>
                <input
                  id="confirmPassword"
                  type="password"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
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
                {loading ? 'Creating account...' : 'Create Account'}
              </button>
            </form>
            
            {/* Sign in link */}
            <div className="signup-link">
              <p>
                Already have an account?{' '}
                <Link to="/login">
                  Sign in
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

export default Signup;

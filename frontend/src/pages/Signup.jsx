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

import { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { getResume } from '../api/resumeApi';
import { startInterview } from '../api/interviewApi';

/**
 * StartInterview page component
 * Configures and starts a new interview session
 */
const StartInterview = () => {
  // Get resume ID from URL query params
  const [searchParams] = useSearchParams();
  const resumeId = searchParams.get('resumeId');
  const navigate = useNavigate();
  
  // State
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [formData, setFormData] = useState({
    role: '',
    company: '',
    resume_id: resumeId,
    rounds: 5,
    tts_enabled: false
  });
  const [submitting, setSubmitting] = useState(false);
  
  // Fetch resume data on component mount
  useEffect(() => {
    const fetchResume = async () => {
      if (!resumeId) {
        setError('No resume selected. Please go back and select a resume.');
        setLoading(false);
        return;
      }
      
      try {
        const resumeData = await getResume(resumeId);
        setResume(resumeData);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching resume:', err);
        setError('Failed to load resume data. Please try again.');
        setLoading(false);
      }
    };
    
    fetchResume();
  }, [resumeId]);
  
  // Handle form input changes
  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    
    // Convert specific fields to the appropriate type
    let processedValue = value;
    if (name === 'rounds') {
      processedValue = parseInt(value, 10);
    }
    
    setFormData({
      ...formData,
      [name]: type === 'checkbox' ? checked : processedValue
    });
  };
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.role || !formData.company) {
      setError('Please fill in all required fields.');
      return;
    }
    
    try {
      setSubmitting(true);
      
      // Store the selected rounds value in sessionStorage
      sessionStorage.setItem('interviewRounds', formData.rounds.toString());
      
      // Start the interview session
      const response = await startInterview({
        role: formData.role,
        company: formData.company,
        resume_id: parseInt(resumeId),
        rounds: parseInt(formData.rounds),
        tts_enabled: formData.tts_enabled
      });
      
      // Navigate to the interview page with the session ID
      navigate(`/interview/${response.session_id}`);
    } catch (err) {
      console.error('Error starting interview:', err);
      setError('Failed to start interview. Please try again.');
      setSubmitting(false);
    }
  };
  
  return (
    <div>
      <h1>Start Interview</h1>
      <p className="mb-lg">Configure your interview session</p>
      
      {/* Loading state */}
      {loading && (
        <div className="flex items-center gap-md">
          <div className="spinner"></div>
          <p>Loading resume data...</p>
        </div>
      )}
      
      {/* Error state */}
      {error && (
        <div className="alert alert-danger mb-md">
          {error}
        </div>
      )}
      
      {/* Content */}
      {!loading && !error && resume && (
        <div className="card">
          <h2>Resume: {resume.filename}</h2>
          
          <div className="mb-md">
            <h3>Skills</h3>
            <div className="flex flex-wrap gap-sm">
              {resume.skills.map((skill, index) => (
                <span key={index} className="badge badge-primary">{skill}</span>
              ))}
            </div>
          </div>
          
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="role">Job Role *</label>
              <input
                type="text"
                id="role"
                name="role"
                value={formData.role}
                onChange={handleChange}
                placeholder="e.g. Software Engineer, Product Manager"
                required
              />
            </div>
            
            <div className="form-group">
              <label htmlFor="company">Company *</label>
              <input
                type="text"
                id="company"
                name="company"
                value={formData.company}
                onChange={handleChange}
                placeholder="e.g. Google, Amazon, Microsoft"
                required
              />
            </div>
            
            <div className="form-group">
              <label htmlFor="rounds">Number of Questions</label>
              <select
                id="rounds"
                name="rounds"
                value={formData.rounds}
                onChange={handleChange}
              >
                <option value="3">3 Questions (Short)</option>
                <option value="5">5 Questions (Medium)</option>
                <option value="8">8 Questions (Long)</option>
              </select>
            </div>
            
            <div className="form-group">
              <label className="checkbox-label">
                <input
                  type="checkbox"
                  name="tts_enabled"
                  checked={formData.tts_enabled}
                  onChange={handleChange}
                />
                <span>Enable Text-to-Speech (Experimental)</span>
              </label>
            </div>
            
            <div className="flex gap-md mt-lg">
              <button
                type="button"
                className="btn btn-outline"
                onClick={() => navigate('/dashboard')}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="btn btn-primary"
                disabled={submitting}
              >
                {submitting ? (
                  <>
                    <div className="spinner spinner-sm"></div>
                    <span>Starting...</span>
                  </>
                ) : (
                  'Start Interview'
                )}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};

export default StartInterview;

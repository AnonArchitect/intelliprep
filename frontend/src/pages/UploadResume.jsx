import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { uploadResume } from '../api/resumeApi';

/**
 * Upload Resume page component
 * Handles resume file upload and parsing
 */
const UploadResume = () => {
  // State
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [parsedData, setParsedData] = useState(null);
  
  const navigate = useNavigate();
  
  // Handle file selection
  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    setFile(selectedFile);
    setError(null);
    setParsedData(null);
  };
  
  // Handle form submission
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validate file
    if (!file) {
      setError('Please select a file to upload');
      return;
    }
    
    // Check file type
    const fileType = file.name.split('.').pop().toLowerCase();
    const allowedTypes = ['pdf', 'docx', 'txt'];
    
    if (!allowedTypes.includes(fileType)) {
      setError(`Invalid file type. Please upload a ${allowedTypes.join(', ')} file.`);
      return;
    }
    
    try {
      setLoading(true);
      setError(null);
      
      // Upload and parse resume
      const result = await uploadResume(file);
      
      // Store parsed data
      setParsedData(result);
      setLoading(false);
    } catch (err) {
      console.error('Error uploading resume:', err);
      setError('Failed to upload resume. Please try again.');
      setLoading(false);
    }
  };
  
  // Handle continue button
  const handleContinue = () => {
    // Navigate to start interview page with resume ID
    navigate(`/start-interview?resumeId=${parsedData.resume_id}`);
  };
  
  // Handle back to dashboard
  const handleBackToDashboard = () => {
    navigate('/dashboard');
  };
  
  return (
    <div>
      <h1>Upload Resume</h1>
      <p className="mb-lg">Upload your resume to get started with your interview preparation.</p>
      
      {/* Upload form */}
      {!parsedData && (
        <div className="card">
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="resume">Select Resume File</label>
              <input
                id="resume"
                type="file"
                onChange={handleFileChange}
                accept=".pdf,.docx,.txt"
                disabled={loading}
              />
              <small className="text-secondary">
                Supported formats: PDF, DOCX, TXT
              </small>
            </div>
            
            {/* Error message */}
            {error && (
              <div className="alert alert-danger">
                {error}
              </div>
            )}
            
            <div className="flex gap-md mt-lg">
              <button
                type="button"
                onClick={handleBackToDashboard}
                className="btn btn-outline"
                disabled={loading}
              >
                Back to Dashboard
              </button>
              
              <button
                type="submit"
                className="btn btn-primary"
                disabled={!file || loading}
              >
                {loading ? (
                  <>
                    <div className="spinner" style={{ width: '16px', height: '16px', marginRight: '8px' }}></div>
                    Uploading...
                  </>
                ) : 'Upload Resume'}
              </button>
            </div>
          </form>
        </div>
      )}
      
      {/* Parsed resume data */}
      {parsedData && (
        <div className="card">
          <h2 className="mb-md">Resume Uploaded Successfully</h2>
          
          <div className="mb-lg">
            <h3>Extracted Skills</h3>
            {parsedData.skills && parsedData.skills.length > 0 ? (
              <ul>
                {parsedData.skills.map((skill, index) => (
                  <li key={index}>{skill}</li>
                ))}
              </ul>
            ) : (
              <p>No skills extracted. You can still proceed with the interview.</p>
            )}
          </div>
          
          <div className="flex gap-md">
            <button
              onClick={handleBackToDashboard}
              className="btn btn-outline"
            >
              Back to Dashboard
            </button>
            
            <button
              onClick={handleContinue}
              className="btn btn-primary"
            >
              Start Interview
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default UploadResume;

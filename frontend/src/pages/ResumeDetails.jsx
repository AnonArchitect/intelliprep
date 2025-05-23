import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { getUserResumes } from '../api/resumeApi';

/**
 * ResumeDetails component
 * Displays detailed information about a specific resume
 */
const ResumeDetails = () => {
  // Get resume ID from URL params
  const { resumeId } = useParams();
  const navigate = useNavigate();
  
  // State
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Fetch resume data on component mount
  useEffect(() => {
    const fetchResumeDetails = async () => {
      try {
        setLoading(true);
        
        // Fetch all user resumes
        const resumes = await getUserResumes();
        
        // Find the specific resume by ID
        const foundResume = resumes.find(r => r.id.toString() === resumeId);
        
        if (foundResume) {
          setResume(foundResume);
        } else {
          setError('Resume not found. It may have been deleted or you may not have access to it.');
        }
      } catch (err) {
        console.error('Error fetching resume details:', err);
        setError('Failed to load resume details. Please try again later.');
      } finally {
        setLoading(false);
      }
    };
    
    fetchResumeDetails();
  }, [resumeId]);
  
  // Start interview with this resume
  const handleStartInterview = () => {
    navigate(`/start-interview?resumeId=${resumeId}`);
  };
  
  return (
    <div>
      <h1>Resume Details</h1>
      
      {/* Back button */}
      <Link to="/dashboard" className="btn btn-outline mb-lg">
        &larr; Back to Dashboard
      </Link>
      
      {/* Loading state */}
      {loading && (
        <div className="flex items-center gap-md">
          <div className="spinner"></div>
          <p>Loading resume details...</p>
        </div>
      )}
      
      {/* Error state */}
      {error && (
        <div className="alert alert-danger">
          {error}
        </div>
      )}
      
      {/* Resume details */}
      {!loading && resume && (
        <div className="card">
          <h2>{resume.filename}</h2>
          
          <div className="mt-md">
            <h3>Basic Information</h3>
            <p><strong>Uploaded:</strong> {new Date(resume.uploaded_at).toLocaleDateString()}</p>
            {resume.name && <p><strong>Name:</strong> {resume.name}</p>}
            {resume.email && <p><strong>Email:</strong> {resume.email}</p>}
            {resume.phone && <p><strong>Phone:</strong> {resume.phone}</p>}
          </div>
          
          {resume.skills && resume.skills.length > 0 && (
            <div className="mt-md">
              <h3>Skills</h3>
              <div className="flex flex-wrap gap-sm">
                {resume.skills.map((skill, index) => (
                  <span key={index} className="badge">
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
          
          {resume.experience && resume.experience.length > 0 && (
            <div className="mt-md">
              <h3>Experience</h3>
              {resume.experience.map((exp, index) => (
                <div key={index} className="mb-sm">
                  <p><strong>{exp.title}</strong> at {exp.company}</p>
                  {exp.date_range && <p>{exp.date_range}</p>}
                  {exp.description && <p>{exp.description}</p>}
                </div>
              ))}
            </div>
          )}
          
          {resume.education && resume.education.length > 0 && (
            <div className="mt-md">
              <h3>Education</h3>
              {resume.education.map((edu, index) => (
                <div key={index} className="mb-sm">
                  <p><strong>{edu.degree}</strong> from {edu.institution}</p>
                  {edu.date_range && <p>{edu.date_range}</p>}
                </div>
              ))}
            </div>
          )}
          
          <div className="flex gap-md mt-lg">
            <button 
              className="btn btn-primary"
              onClick={handleStartInterview}
            >
              Start Interview with this Resume
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResumeDetails;

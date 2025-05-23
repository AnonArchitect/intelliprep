import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { getUserResumes } from '../api/resumeApi';
import { getUserInterviews } from '../api/interviewApi';

/**
 * Dashboard page component
 * Shows user's resumes and past interviews
 */
const Dashboard = () => {
  // State
  const [resumes, setResumes] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  // Fetch user data on component mount
  useEffect(() => {
    const fetchUserData = async () => {
      try {
        setLoading(true);
        
        // Fetch resumes and interviews in parallel
        const [resumesData, interviewsData] = await Promise.all([
          getUserResumes(),
          getUserInterviews()
        ]);
        
        setResumes(resumesData);
        setInterviews(interviewsData);
      } catch (err) {
        console.error('Error fetching user data:', err);
        setError('Failed to load your data. Please try refreshing the page.');
      } finally {
        setLoading(false);
      }
    };
    
    fetchUserData();
  }, []);
  
  return (
    <div>
      <h1>Dashboard</h1>
      <p className="mb-lg">Welcome to IntelliPrep, your AI interview coach.</p>
      
      {/* Loading state */}
      {loading && (
        <div className="flex items-center gap-md">
          <div className="spinner"></div>
          <p>Loading your data...</p>
        </div>
      )}
      
      {/* Error state */}
      {error && (
        <div className="alert alert-danger">
          {error}
        </div>
      )}
      
      {/* Content */}
      {!loading && !error && (
        <div className="flex flex-col gap-lg">
          {/* Resumes section */}
          <section>
            <div className="flex justify-between items-center mb-md">
              <h2>Your Resumes</h2>
              <Link to="/upload-resume" className="btn btn-primary">
                Upload New Resume
              </Link>
            </div>
            
            {resumes.length === 0 ? (
              <div className="card text-center">
                <p>You haven't uploaded any resumes yet.</p>
                <p>Upload a resume to get started with your interview preparation.</p>
                <Link to="/upload-resume" className="btn btn-primary mt-md">
                  Upload Resume
                </Link>
              </div>
            ) : (
              <div className="grid" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 'var(--spacing-md)' }}>
                {resumes.map((resume) => (
                  <div key={resume.id} className="card">
                    <h3>{resume.filename}</h3>
                    <p>Uploaded: {new Date(resume.uploaded_at).toLocaleDateString()}</p>
                    <p>Skills: {resume.skills.slice(0, 3).join(', ')}{resume.skills.length > 3 ? '...' : ''}</p>
                    <div className="flex gap-sm mt-md">
                      <Link to={`/resume/${resume.id}`} className="btn btn-outline">
                        View Details
                      </Link>
                      <button 
                        className="btn btn-primary"
                        onClick={() => {
                          // This would open a modal to start a new interview
                          // For now, we'll just redirect to a new page
                          window.location.href = `/start-interview?resumeId=${resume.id}`;
                        }}
                      >
                        Start Interview
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
          
          {/* Past interviews section */}
          <section>
            <h2 className="mb-md">Past Interviews</h2>
            
            {interviews.length === 0 ? (
              <div className="card text-center">
                <p>You haven't completed any interviews yet.</p>
                <p>Upload a resume and start an interview to practice your skills.</p>
              </div>
            ) : (
              <div className="card">
                <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                  <colgroup>
                    <col style={{ width: '15%' }} /> {/* Date */}
                    <col style={{ width: '25%' }} /> {/* Role */}
                    <col style={{ width: '25%' }} /> {/* Company */}
                    <col style={{ width: '15%' }} /> {/* Status */}
                    <col style={{ width: '20%' }} /> {/* Actions */}
                  </colgroup>
                  <thead>
                    <tr>
                      <th style={{ textAlign: 'left', padding: 'var(--spacing-sm)' }}>Date</th>
                      <th style={{ textAlign: 'left', padding: 'var(--spacing-sm)' }}>Role</th>
                      <th style={{ textAlign: 'left', padding: 'var(--spacing-sm)' }}>Company</th>
                      <th style={{ textAlign: 'left', padding: 'var(--spacing-sm)' }}>Status</th>
                      <th style={{ textAlign: 'center', padding: 'var(--spacing-sm)' }}>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {interviews.map((interview) => (
                      <tr key={interview.id} style={{ borderTop: '1px solid var(--border)' }}>
                        <td style={{ padding: 'var(--spacing-sm)' }}>
                          {new Date(interview.started_at).toLocaleDateString()}
                        </td>
                        <td style={{ padding: 'var(--spacing-sm)' }}>{interview.role}</td>
                        <td style={{ padding: 'var(--spacing-sm)' }}>{interview.company}</td>
                        <td style={{ padding: 'var(--spacing-sm)' }}>
                          {/* Format status values for better readability */}
                          {(() => {
                            // Status display mapping
                            const statusMap = {
                              'feedback_generated': 'Completed',
                              'completed': 'Completed',
                              'in_progress': 'In Progress'
                            };
                            // Return formatted status or original if not in mapping
                            return statusMap[interview.status] || interview.status;
                          })()}
                        </td>
                        <td style={{ padding: 'var(--spacing-sm)' }}>
                          <div style={{ display: 'flex', justifyContent: 'center', width: '100%' }}>
                            {/* Apply consistent button styling for both actions */}
                            <div style={{ width: '100px' }}>
                              {interview.status === 'completed' || interview.status === 'feedback_generated' ? (
                                <Link 
                                  to={`/report/${interview.id}#feedback`} 
                                  className="btn btn-primary btn-sm"
                                  style={{ 
                                    width: '100%', 
                                    textAlign: 'center',
                                    textDecoration: 'none'
                                  }}
                                >
                                  Feedback
                                </Link>
                              ) : (
                                <Link 
                                  to={`/interview/${interview.id}`} 
                                  className="btn btn-sm"
                                  style={{ 
                                    width: '100%', 
                                    textAlign: 'center',
                                    backgroundColor: 'var(--success)',
                                    color: 'white',
                                    textDecoration: 'none'
                                  }}
                                >
                                  Continue
                                </Link>
                              )}
                            </div>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
};

export default Dashboard;

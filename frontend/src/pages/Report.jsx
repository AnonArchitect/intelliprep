import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getTranscript, getFeedback } from '../api/reportApi';

/**
 * Report page component
 * Shows interview feedback and download options
 */
const Report = () => {
  // Get session ID from URL
  const { sessionId } = useParams();
  
  // State
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [feedbackContent, setFeedbackContent] = useState('');
  const [transcriptContent, setTranscriptContent] = useState('');
  
  // Load report data
  useEffect(() => {
    const fetchReportData = async () => {
      try {
        setLoading(true);
        
        // For demo purposes, we'll set sample content
        // In a real implementation, we would fetch this from the API
        setFeedbackContent(`
# Interview Feedback

## Strengths
- Demonstrated strong technical knowledge in backend development
- Provided specific examples of past projects
- Clearly articulated problem-solving approach

## Areas for Improvement
- Consider providing more concise answers to behavioral questions
- Elaborate more on teamwork experiences
- Practice explaining complex technical concepts in simpler terms

## Example Responses
For the question about handling a difficult team situation, a more effective response would be:
"When our team faced conflicting priorities on the payment processing feature, I organized a prioritization workshop with stakeholders. We used a weighted scoring model to reach consensus, resulting in a clear roadmap that satisfied both business and technical requirements."

## Overall Assessment
You demonstrated solid technical skills and experience. Focus on structuring your responses with the STAR method (Situation, Task, Action, Result) for behavioral questions to make your answers more impactful.
        `);
        
        setTranscriptContent(`
Interviewer: Tell me about your background and experience related to this role.

Candidate: I have been working as a software developer for the past 5 years, with a focus on backend development using Python and FastAPI. I've built several RESTful APIs and worked with various databases including PostgreSQL and MongoDB. In my current role, I've been responsible for designing and implementing microservices architecture for a fintech application that processes thousands of transactions daily.

Interviewer: That's helpful context. Can you describe a challenging technical problem you've solved recently?

Candidate: Recently, I had to optimize a database query that was causing performance issues in our application. The query was taking over 10 seconds to execute, which was unacceptable for our user experience. I analyzed the query execution plan and identified that we were missing some critical indexes. I also refactored the query to use more efficient joins and added caching for frequently accessed data. These changes reduced the query time to under 100ms, which significantly improved our application performance.

Interviewer: Impressive optimization. How do you approach working in a team environment, especially when there are differing opinions on technical approaches?

Candidate: I believe in open communication and data-driven decisions. When there are differing opinions, I try to understand each perspective and the reasoning behind it. I find it helpful to create a pros and cons list for each approach and evaluate them based on project requirements, performance implications, and maintainability. If needed, I'll create small prototypes to test different approaches. The goal is to reach a consensus that the team can support, even if it wasn't their initial preference.
        `);
        
        setLoading(false);
      } catch (err) {
        console.error('Error fetching report data:', err);
        setError('Failed to load interview report. Please try again.');
        setLoading(false);
      }
    };
    
    fetchReportData();
  }, [sessionId]);
  
  // Handle download transcript
  const handleDownloadTranscript = async () => {
    try {
      // In a real implementation, we would call the API to get the transcript file
      // For now, we'll create a download from the content we have
      const blob = new Blob([transcriptContent], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `interview_${sessionId}_transcript.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Error downloading transcript:', err);
      setError('Failed to download transcript. Please try again.');
    }
  };
  
  // Handle download feedback
  const handleDownloadFeedback = async () => {
    try {
      // In a real implementation, we would call the API to get the feedback file
      // For now, we'll create a download from the content we have
      const blob = new Blob([feedbackContent], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `interview_${sessionId}_feedback.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Error downloading feedback:', err);
      setError('Failed to download feedback. Please try again.');
    }
  };
  
  return (
    <div>
      <h1>Interview Report</h1>
      <p className="mb-lg">Review your interview performance and feedback.</p>
      
      {/* Loading state */}
      {loading && (
        <div className="flex items-center gap-md">
          <div className="spinner"></div>
          <p>Loading your report...</p>
        </div>
      )}
      
      {/* Error state */}
      {error && (
        <div className="alert alert-danger">
          {error}
        </div>
      )}
      
      {/* Report content */}
      {!loading && !error && (
        <div className="flex flex-col gap-lg">
          {/* Feedback section */}
          <section>
            <div className="flex justify-between items-center mb-md">
              <h2>AI Feedback</h2>
              <button 
                onClick={handleDownloadFeedback}
                className="btn btn-outline"
              >
                Download Feedback
              </button>
            </div>
            
            <div className="card">
              <div style={{ whiteSpace: 'pre-wrap' }}>
                {feedbackContent}
              </div>
            </div>
          </section>
          
          {/* Transcript section */}
          <section>
            <div className="flex justify-between items-center mb-md">
              <h2>Interview Transcript</h2>
              <button 
                onClick={handleDownloadTranscript}
                className="btn btn-outline"
              >
                Download Transcript
              </button>
            </div>
            
            <div className="card">
              <div style={{ whiteSpace: 'pre-wrap' }}>
                {transcriptContent}
              </div>
            </div>
          </section>
          
          {/* Actions */}
          <div className="flex gap-md mt-md">
            <Link to="/dashboard" className="btn btn-outline">
              Back to Dashboard
            </Link>
            <Link to="/upload-resume" className="btn btn-primary">
              Start New Interview
            </Link>
          </div>
        </div>
      )}
    </div>
  );
};

export default Report;

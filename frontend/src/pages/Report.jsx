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
        
        // Fetch actual feedback and transcript from the backend API
        const fetchFeedbackText = async () => {
          try {
            const feedbackBlob = await getFeedback(sessionId);
            return await feedbackBlob.text();
          } catch (error) {
            console.error('Error fetching feedback:', error);
            // Generate fallback feedback content
            return generateFallbackFeedback(sessionId);
          }
        };
        
        const fetchTranscriptText = async () => {
          try {
            const transcriptBlob = await getTranscript(sessionId);
            return await transcriptBlob.text();
          } catch (error) {
            console.error('Error fetching transcript:', error);
            // Generate fallback transcript content
            return generateFallbackTranscript(sessionId);
          }
        };
        
        // Fetch both in parallel
        const [feedbackText, transcriptText] = await Promise.all([
          fetchFeedbackText(),
          fetchTranscriptText()
        ]);
        
        setFeedbackContent(feedbackText);
        setTranscriptContent(transcriptText);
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
      // Get the transcript from the API and download it
      const transcriptBlob = await getTranscript(sessionId);
      const url = URL.createObjectURL(transcriptBlob);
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
      // Get the feedback from the API and download it
      const feedbackBlob = await getFeedback(sessionId);
      const url = URL.createObjectURL(feedbackBlob);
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

// Generate fallback feedback when API request fails
const generateFallbackFeedback = (sessionId) => {
  return `# Interview Feedback

## Strengths
- You participated in the interview process
- You demonstrated interest in improving your interview skills

## Areas for Improvement
- Continue practicing your responses to common interview questions
- Work on structuring your answers using the STAR method (Situation, Task, Action, Result)
- Consider recording yourself to review your delivery and body language

## Next Steps
- Review the questions from this interview and prepare better responses
- Research common questions for your target role and industry
- Schedule another practice interview when you feel more prepared

*Note: This is a fallback feedback report generated because the actual feedback could not be retrieved from the server.*`;
};

// Generate fallback transcript when API request fails
const generateFallbackTranscript = (sessionId) => {
  return `# Interview Transcript

Your interview transcript could not be retrieved from the server. This may happen if:

1. The interview session was not properly completed
2. There was an error during the feedback generation process
3. The server is temporarily unavailable

Please try again later or start a new interview session.

*Note: This is a fallback transcript generated because the actual transcript could not be retrieved from the server.*`;
};

export default Report;

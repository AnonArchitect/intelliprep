import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getTranscript, getFeedback, getTranscriptContent, getFeedbackContent, generateReport } from '../api/reportApi';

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
  const [isGenerating, setIsGenerating] = useState(false);
  const [generationError, setGenerationError] = useState(null);
  
  // Load report data
  useEffect(() => {
    const fetchReportData = async () => {
      try {
        setLoading(true);
        setError(null);
        
        // Fetch actual transcript and feedback from the API
        const [transcript, feedback] = await Promise.all([
          getTranscriptContent(sessionId),
          getFeedbackContent(sessionId)
        ]);
        
        setTranscriptContent(transcript);
        setFeedbackContent(feedback);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching report data:', err);
        
        // Provide more specific error messages based on the error
        if (err.response && err.response.status === 404) {
          setError('Interview report not found. Use the "Generate Report" button below to create it.');
        } else {
          setError('Failed to load interview report. Please try again later.');
        }
        
        // Set fallback content for development/testing
        if (process.env.NODE_ENV === 'development') {
          console.log('Using fallback content for development');
          setFeedbackContent('# Interview Feedback\n\nUnable to load feedback. Please try again later.');
          setTranscriptContent('Interview transcript not available.');
        }
        
        setLoading(false);
      }
    };
    
    if (sessionId) {
      fetchReportData();
    } else {
      setError('Invalid interview session. Please go back to the dashboard and select a valid interview.');
      setLoading(false);
    }
  }, [sessionId]);
  
  // Handle generate report
  const handleGenerateReport = async () => {
    try {
      setIsGenerating(true);
      setGenerationError(null);
      
      // Call API to generate report
      await generateReport(sessionId);
      
      // Fetch the newly generated content
      const [transcript, feedback] = await Promise.all([
        getTranscriptContent(sessionId),
        getFeedbackContent(sessionId)
      ]);
      
      setTranscriptContent(transcript);
      setFeedbackContent(feedback);
      setError(null); // Clear any previous errors
      setIsGenerating(false);
    } catch (err) {
      console.error('Error generating report:', err);
      setGenerationError('Failed to generate report. Please try again.');
      setIsGenerating(false);
    }
  };
  
  // Handle download transcript
  const handleDownloadTranscript = async () => {
    try {
      // Get transcript blob from API
      const blob = await getTranscript(sessionId);
      
      // Create download link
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
      // Get feedback blob from API
      const blob = await getFeedback(sessionId);
      
      // Create download link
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
          {error.includes('Generate Report') && (
            <div className="mt-md">
              <button 
                onClick={handleGenerateReport}
                className="btn btn-primary"
                disabled={isGenerating}
              >
                {isGenerating ? (
                  <>
                    <div className="spinner" style={{ width: '16px', height: '16px', marginRight: '8px' }}></div>
                    Generating Report...
                  </>
                ) : 'Generate Report'}
              </button>
            </div>
          )}
        </div>
      )}
      
      {/* Generation error state */}
      {generationError && (
        <div className="alert alert-danger">
          {generationError}
        </div>
      )}
      
      {/* Report content */}
      {!loading && !error && (
        <div className="flex flex-col gap-lg">
          {/* Feedback section */}
          <section id="feedback">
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
              <div style={{ whiteSpace: 'pre-wrap' }} data-component-name="Report">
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
              <div style={{ whiteSpace: 'pre-wrap' }} data-component-name="Report">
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

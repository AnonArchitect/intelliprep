import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { submitAnswer, finishInterview, getInterviewSession } from '../api/interviewApi';
import QuestionCard from '../components/QuestionCard';
import AudioRecorder from '../components/AudioRecorder';

/**
 * Interview page component
 * Handles the main Q&A interview flow
 */
const Interview = () => {
  // Get session ID from URL
  const { sessionId } = useParams();
  const navigate = useNavigate();
  
  // State
  const [session, setSession] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [currentRound, setCurrentRound] = useState(1);
  // Get the rounds value from sessionStorage if available, default to 5 if not
  const [totalRounds, setTotalRounds] = useState(() => {
    // Store the rounds value in sessionStorage when starting an interview
    const storedRounds = sessionStorage.getItem('interviewRounds');
    return storedRounds ? parseInt(storedRounds, 10) : 5;
  });
  const [isRecording, setIsRecording] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [ttsEnabled, setTtsEnabled] = useState(false);
  const [loading, setLoading] = useState(true);
  
  // Load interview session data
  useEffect(() => {
    const fetchSessionData = async () => {
      if (!sessionId) {
        setError('No resume selected. Please go back and select a resume.');
        setLoading(false);
        return;
      }
      
      try {
        // Fetch the session data from the API
        const sessionData = await getInterviewSession(parseInt(sessionId));
        
        // Update state with session details
        setSession(sessionData);
        setCurrentQuestion(sessionData.current_question || "Tell me about your background and experience related to this role.");
        setCurrentRound(1);
        // Keep using the value from sessionStorage instead of overriding it
        setTtsEnabled(sessionData.tts_enabled || false);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching session data:', err);
        setError('Failed to load interview session. Please try again.');
        setLoading(false);
      }
    };
    
    fetchSessionData();
  }, [sessionId]);
  
  // Handle text answer input
  const handleAnswerChange = (e) => {
    setAnswer(e.target.value);
  };
  
  // Handle audio transcription complete
  const handleTranscriptionComplete = (text) => {
    setAnswer(text);
  };
  
  // Handle answer submission
  const handleSubmitAnswer = async () => {
    // Validate answer
    if (!answer.trim()) {
      setError('Please provide an answer before continuing.');
      return;
    }
    
    try {
      setIsSubmitting(true);
      setError(null);
      
      // Submit answer to API
      const result = await submitAnswer({
        session_id: parseInt(sessionId),
        answer_text: answer
      });
      
      // Check if interview is complete
      if (!result.next_question_text) {
        // Navigate to report page
        navigate(`/report/${sessionId}`);
        return;
      }
      
      // Update state with next question
      setCurrentQuestion(result.next_question_text);
      setCurrentRound(currentRound + 1);
      setAnswer('');
      setIsSubmitting(false);
    } catch (err) {
      console.error('Error submitting answer:', err);
      setError('Failed to submit answer. Please try again.');
      setIsSubmitting(false);
    }
  };
  
  // Handle finish interview
  const handleFinishInterview = async () => {
    try {
      setIsSubmitting(true);
      setError(null);
      
      // Submit final answer if provided
      if (answer.trim()) {
        await submitAnswer({
          session_id: parseInt(sessionId),
          answer_text: answer
        });
      }
      
      // Finish interview and generate feedback
      await finishInterview(parseInt(sessionId));
      
      // Navigate to report page
      navigate(`/report/${sessionId}`);
    } catch (err) {
      console.error('Error finishing interview:', err);
      setError('Failed to finish interview. Please try again.');
      setIsSubmitting(false);
    }
  };
  
  return (
    <div className="container mx-auto px-4 py-6" style={{ maxWidth: '900px' }}>
      <h1 style={{ 
        fontSize: '2rem',
        fontWeight: '700',
        color: '#1e3a8a',
        marginBottom: '1.5rem',
        borderBottom: '3px solid #e5e7eb',
        paddingBottom: '0.75rem'
      }}>Interview Session</h1>
      
      {/* Error message */}
      {error && (
        <div className="alert alert-danger" style={{
          backgroundColor: '#fee2e2',
          color: '#b91c1c',
          padding: '1rem',
          borderRadius: '0.5rem',
          marginBottom: '1.5rem',
          border: '1px solid #fca5a5',
          fontWeight: '500'
        }}>
          {error}
        </div>
      )}
      
      {/* Question card */}
      {currentQuestion && (
        <QuestionCard
          question={currentQuestion}
          ttsEnabled={ttsEnabled}
          currentRound={currentRound}
          totalRounds={totalRounds}
        />
      )}
      
      {/* Answer section */}
      <div className="card mt-lg" style={{
        padding: '1.5rem',
        borderRadius: '0.5rem',
        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.05)',
        border: '1px solid #e5e7eb',
        marginTop: '2rem'
      }}>
        <h3 style={{
          fontSize: '1.25rem',
          fontWeight: '600',
          color: '#2563eb',
          marginBottom: '1.25rem',
          borderBottom: '2px solid #e5e7eb',
          paddingBottom: '0.5rem'
        }}>Your Answer</h3>
        
        {/* Audio recorder */}
        <div style={{ marginBottom: '1.5rem' }}>
          <AudioRecorder
            onTranscriptionComplete={handleTranscriptionComplete}
            isRecording={isRecording}
            setIsRecording={setIsRecording}
          />
        </div>
        
        {/* Text answer */}
        <div className="form-group" style={{ marginTop: '1rem' }}>
          <label 
            htmlFor="answer" 
            style={{
              display: 'block',
              marginBottom: '0.5rem',
              fontSize: '1rem',
              fontWeight: '500',
              color: '#4b5563'
            }}>
            Your answer (type or speak):
          </label>
          <textarea
            id="answer"
            value={answer}
            onChange={handleAnswerChange}
            placeholder="Type your answer here or use the recorder above..."
            rows={6}
            disabled={isRecording || isSubmitting}
            style={{
              width: '100%',
              padding: '0.75rem',
              borderRadius: '0.375rem',
              border: '1px solid #d1d5db',
              fontSize: '1rem',
              lineHeight: '1.5',
              transition: 'border-color 0.15s ease-in-out',
              backgroundColor: isRecording || isSubmitting ? '#f9fafb' : 'white',
              opacity: isRecording || isSubmitting ? '0.75' : '1'
            }}
          />
        </div>
        
        {/* Action buttons */}
        <div style={{ 
          display: 'flex', 
          justifyContent: 'space-between', 
          marginTop: '1.5rem',
          alignItems: 'center' 
        }}>
          <button
            onClick={handleFinishInterview}
            className="btn btn-outline"
            disabled={isSubmitting}
            style={{
              padding: '0.625rem 1.25rem',
              borderRadius: '0.375rem',
              backgroundColor: 'transparent',
              border: '1px solid #2563eb',
              color: '#2563eb',
              fontWeight: '500',
              fontSize: '0.95rem',
              cursor: isSubmitting ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s ease',
              opacity: isSubmitting ? '0.6' : '1',
              boxShadow: '0 1px 2px rgba(0, 0, 0, 0.05)'
            }}
          >
            End Interview
          </button>
          
          <button
            onClick={handleSubmitAnswer}
            className="btn btn-primary"
            disabled={!answer.trim() || isSubmitting}
            style={{
              padding: '0.625rem 1.25rem',
              borderRadius: '0.375rem',
              backgroundColor: (!answer.trim() || isSubmitting) ? '#93c5fd' : '#2563eb',
              border: 'none',
              color: 'white',
              fontWeight: '500',
              fontSize: '0.95rem',
              cursor: (!answer.trim() || isSubmitting) ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s ease',
              opacity: (!answer.trim() || isSubmitting) ? '0.8' : '1',
              boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)'
            }}
          >
            {isSubmitting ? (
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div 
                  className="spinner" 
                  style={{ 
                    width: '16px', 
                    height: '16px', 
                    marginRight: '8px',
                    border: '2px solid white',
                    borderTopColor: 'transparent',
                    borderRadius: '50%',
                    animation: 'spin 1s linear infinite'
                  }}
                />
                <span>Submitting...</span>
              </div>
            ) : 'Submit Answer'}
          </button>
        </div>
        
        {/* Add animation for the spinner */}
        <style>
          {`
            @keyframes spin {
              to { transform: rotate(360deg); }
            }
          `}
        </style>
      </div>
    </div>
  );
};

export default Interview;

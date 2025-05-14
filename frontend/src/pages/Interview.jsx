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
    <div>
      <h1>Interview Session</h1>
      
      {/* Error message */}
      {error && (
        <div className="alert alert-danger">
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
      <div className="card mt-lg">
        <h3>Your Answer</h3>
        
        {/* Audio recorder */}
        <AudioRecorder
          onTranscriptionComplete={handleTranscriptionComplete}
          isRecording={isRecording}
          setIsRecording={setIsRecording}
        />
        
        {/* Text answer */}
        <div className="form-group mt-md">
          <label htmlFor="answer">Your answer (type or speak):</label>
          <textarea
            id="answer"
            value={answer}
            onChange={handleAnswerChange}
            placeholder="Type your answer here or use the recorder above..."
            rows={6}
            disabled={isRecording || isSubmitting}
          />
        </div>
        
        {/* Action buttons */}
        <div className="flex justify-between mt-lg">
          <button
            onClick={handleFinishInterview}
            className="btn btn-outline"
            disabled={isSubmitting}
          >
            End Interview
          </button>
          
          <button
            onClick={handleSubmitAnswer}
            className="btn btn-primary"
            disabled={!answer.trim() || isSubmitting}
          >
            {isSubmitting ? (
              <>
                <div className="spinner" style={{ width: '16px', height: '16px', marginRight: '8px' }}></div>
                Submitting...
              </>
            ) : 'Submit Answer'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default Interview;

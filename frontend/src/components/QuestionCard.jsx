import { useEffect, useRef } from 'react';

/**
 * Question card component for displaying interview questions
 * Supports text-to-speech if enabled
 * 
 * @param {Object} props
 * @param {string} props.question - Question text to display
 * @param {boolean} props.ttsEnabled - Whether text-to-speech is enabled
 * @param {number} props.currentRound - Current interview round
 * @param {number} props.totalRounds - Total number of interview rounds
 */
const QuestionCard = ({ question, ttsEnabled, currentRound, totalRounds }) => {
  // Reference to track if speech synthesis is in progress
  const isSpeakingRef = useRef(false);
  
  // Use speech synthesis if enabled
  useEffect(() => {
    if (ttsEnabled && question && !isSpeakingRef.current) {
      // Create speech synthesis utterance
      const utterance = new SpeechSynthesisUtterance(question);
      
      // Set speaking flag
      isSpeakingRef.current = true;
      
      // Configure voice (optional)
      utterance.rate = 0.9; // Slightly slower than default
      utterance.pitch = 1;
      
      // Try to use a more natural voice if available
      const voices = window.speechSynthesis.getVoices();
      const preferredVoice = voices.find(voice => 
        voice.name.includes('Samantha') || // macOS
        voice.name.includes('Google') ||   // Chrome
        voice.name.includes('Microsoft')   // Windows
      );
      
      if (preferredVoice) {
        utterance.voice = preferredVoice;
      }
      
      // Handle speech end
      utterance.onend = () => {
        isSpeakingRef.current = false;
      };
      
      // Start speaking
      window.speechSynthesis.speak(utterance);
      
      // Cleanup function to cancel speech if component unmounts
      return () => {
        if (isSpeakingRef.current) {
          window.speechSynthesis.cancel();
          isSpeakingRef.current = false;
        }
      };
    }
  }, [question, ttsEnabled]);
  
  return (
    <div className="card">
      {/* Progress indicator */}
      <div className="flex justify-between items-center mb-md">
        <span className="text-secondary font-medium">
          Question {currentRound} of {totalRounds}
        </span>
        
        {/* TTS indicator */}
        {ttsEnabled && (
          <span className="text-secondary text-sm">
            {isSpeakingRef.current ? 'Speaking...' : 'Text-to-speech enabled'}
          </span>
        )}
      </div>
      
      {/* Question display - Enhanced styling */}
      <div className="bg-background p-lg rounded-md border border-border shadow-sm" 
           style={{ 
             boxShadow: '0 4px 6px rgba(0, 0, 0, 0.05)', 
             padding: '1.5rem',
           }}>
        <h3 className="mb-md text-primary font-bold" style={{ 
          fontSize: '1.25rem', 
          color: '#2563eb',
          borderBottom: '2px solid #e5e7eb',
          paddingBottom: '0.5rem',
          marginBottom: '1rem'
        }}>
          Interviewer asks:
        </h3>
        <p className="text-xl font-medium" style={{ 
          lineHeight: '1.6',
          fontSize: '1.35rem',
          color: '#111827',
          letterSpacing: '0.01em',
          padding: '0.5rem 0.25rem'
        }}>
          {question}
        </p>
      </div>
    </div>
  );
};

export default QuestionCard;

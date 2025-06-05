import { useState } from 'react';
import { AudioRecorder as VoiceRecorder } from 'react-audio-voice-recorder';
import { transcribeAudio } from '../api/audioApi';
import '../styles/audioRecorder.css';

/**
 * Audio recorder component for interview answers
 * Uses react-audio-voice-recorder to record audio and send for transcription
 * 
 * @param {Object} props
 * @param {Function} props.onTranscriptionComplete - Callback when transcription is complete
 * @param {boolean} props.isRecording - Whether recording is active
 * @param {Function} props.setIsRecording - Function to update recording state
 */
const AudioRecorder = ({ onTranscriptionComplete, isRecording, setIsRecording }) => {
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState(null);
  
  // Process recorded audio
  const processAudio = async (audioBlob) => {
    try {
      setIsProcessing(true);
      setIsRecording(false);
      
      // Create a FormData object to send the audio file
      const formData = new FormData();
      formData.append('file', audioBlob, 'recording.wav');
      
      // Send for transcription
      const response = await transcribeAudio(formData);
      
      // Call the callback with the transcription
      if (response && response.text) {
        onTranscriptionComplete(response.text);
      } else {
        throw new Error('Transcription failed');
      }
    } catch (err) {
      console.error('Error processing audio:', err);
      setError('Failed to transcribe audio. Please try again.');
    } finally {
      setIsProcessing(false);
    }
  };
  
  // Handler for when recording starts
  const handleRecordingStart = () => {
    setError(null);
    setIsRecording(true);
  };
  
  return (
    <div className={`audio-recorder-container ${isRecording ? 'audio-recorder-recording' : ''}`}>
      {error && (
        <div className="audio-recorder-error">
          {error}
        </div>
      )}
      
      <div className="recorder-controls-container">
        <VoiceRecorder 
          onRecordingComplete={processAudio}
          onStartRecording={handleRecordingStart}
          audioTrackConstraints={{
            noiseSuppression: true,
            echoCancellation: true,
          }}
          downloadOnSavePress={false}
          downloadFileExtension="wav"
          showVisualizer={true}
        />
        
        {isProcessing && (
          <div className="processing-indicator">
            <div className="audio-recorder-spinner"></div>
            <span>Transcribing audio...</span>
          </div>
        )}
      </div>
      
      {/* Instructions */}
      <div className="instructions-container">
        <p className="instructions-text">
          <svg 
            className="instructions-icon"
            width="16" 
            height="16" 
            viewBox="0 0 24 24" 
            fill="none" 
            xmlns="http://www.w3.org/2000/svg"
          >
            <path 
              d="M12 15.5a3.5 3.5 0 100-7 3.5 3.5 0 000 7z" 
              stroke="currentColor" 
              strokeWidth="1.5" 
              strokeLinecap="round" 
              strokeLinejoin="round"
            />
            <path 
              d="M19.4 12H21M3 12h1.6M12 4.6V3M12 21v-1.6M18.354 5.646l1.06 1.06M4.586 19.414l1.06 1.06M4.586 5.646l1.06-1.06M18.354 19.414l1.06-1.06" 
              stroke="currentColor" 
              strokeWidth="1.5" 
              strokeLinecap="round" 
              strokeLinejoin="round"
            />
          </svg>
          Click the microphone icon to start recording and the stop button when finished.
        </p>
      </div>
    </div>
  );
};

export default AudioRecorder;

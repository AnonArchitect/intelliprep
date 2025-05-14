import { useState, useRef } from 'react';
import { transcribeAudio } from '../api/audioApi';

/**
 * Audio recorder component for interview answers
 * Uses MediaRecorder API to record audio and send for transcription
 * 
 * @param {Object} props
 * @param {Function} props.onTranscriptionComplete - Callback when transcription is complete
 * @param {boolean} props.isRecording - Whether recording is active
 * @param {Function} props.setIsRecording - Function to update recording state
 */
const AudioRecorder = ({ onTranscriptionComplete, isRecording, setIsRecording }) => {
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  
  // Start recording audio
  const startRecording = async () => {
    try {
      // Reset state
      setError(null);
      audioChunksRef.current = [];
      
      // Request microphone access
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      // Create media recorder
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;
      
      // Set up event handlers
      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };
      
      mediaRecorder.onstop = async () => {
        // Create audio blob from chunks
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        
        // Process the audio
        await processAudio(audioBlob);
        
        // Stop all tracks in the stream
        stream.getTracks().forEach(track => track.stop());
      };
      
      // Start recording
      mediaRecorder.start();
      setIsRecording(true);
    } catch (err) {
      console.error('Error starting recording:', err);
      setError('Microphone access denied. Please allow microphone access and try again.');
      setIsRecording(false);
    }
  };
  
  // Stop recording audio
  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };
  
  // Process recorded audio
  const processAudio = async (audioBlob) => {
    try {
      setIsProcessing(true);
      
      // Create file from blob
      const audioFile = new File([audioBlob], 'recording.wav', { type: 'audio/wav' });
      
      // Send to API for transcription
      const result = await transcribeAudio(audioFile);
      
      // Call callback with transcribed text
      onTranscriptionComplete(result.text);
    } catch (err) {
      console.error('Error processing audio:', err);
      setError('Failed to transcribe audio. Please try again or type your answer instead.');
      onTranscriptionComplete(''); // Call with empty string to allow manual entry
    } finally {
      setIsProcessing(false);
    }
  };
  
  return (
    <div className="card">
      <h3>Voice Recording</h3>
      
      <div className="flex flex-col items-center gap-md">
        {/* Recording button */}
        {!isRecording ? (
          <button 
            onClick={startRecording}
            disabled={isProcessing}
            className="btn btn-primary"
          >
            Start Recording
          </button>
        ) : (
          <button 
            onClick={stopRecording}
            className="btn btn-danger"
          >
            Stop Recording
          </button>
        )}
        
        {/* Status indicators */}
        {isRecording && (
          <div className="flex items-center gap-sm">
            <div className="spinner" style={{ borderTopColor: 'var(--danger)' }}></div>
            <span>Recording...</span>
          </div>
        )}
        
        {isProcessing && (
          <div className="flex items-center gap-sm">
            <div className="spinner"></div>
            <span>Transcribing audio...</span>
          </div>
        )}
        
        {/* Error message */}
        {error && (
          <div className="alert alert-danger">
            {error}
          </div>
        )}
        
        {/* Instructions */}
        <p className="text-secondary text-sm">
          Click "Start Recording" and speak your answer clearly. 
          Click "Stop Recording" when you're finished.
        </p>
      </div>
    </div>
  );
};

export default AudioRecorder;

import { useState } from 'react';
import { AudioRecorder as VoiceRecorder } from 'react-audio-voice-recorder';
import { transcribeAudio } from '../api/audioApi';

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
      formData.append('audio', audioBlob, 'recording.wav');
      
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
    <div className="audio-recorder">
      {error && <div className="error-message">{error}</div>}
      
      <div className="recorder-controls">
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
            <div className="spinner"></div>
            <span>Transcribing audio...</span>
          </div>
        )}
      </div>
      
      {/* Instructions */}
      <p className="text-secondary text-sm">
        Click the microphone icon to start recording and the stop button when finished.
      </p>
    </div>
  );
};

export default AudioRecorder;

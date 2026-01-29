import React, { useEffect, useRef } from 'react';
import SpeechRecognition, { useSpeechRecognition } from 'react-speech-recognition';
import { Mic, MicOff } from 'lucide-react';

function VoiceInput({ onTranscriptChange, onStopListening, disabled = false, currentInputValue = '' }) {
  const {
    transcript,
    listening,
    resetTranscript,
    browserSupportsSpeechRecognition,
    isMicrophoneAvailable
  } = useSpeechRecognition();
  
  // Track previous transcript to only update on actual new speech
  const prevTranscriptRef = useRef('');
  const baseTextRef = useRef(''); // Store the text when voice starts
  const lastInputValueRef = useRef(''); // Track last known input value

  // Detect when user manually changes the input (not via voice) or when input is cleared
  useEffect(() => {
    if (!listening) {
      // When not listening, if input changes (manual edit or cleared after send)
      if (currentInputValue !== lastInputValueRef.current) {
        lastInputValueRef.current = currentInputValue;
        prevTranscriptRef.current = '';
        baseTextRef.current = '';
        resetTranscript();
      }
    }
  }, [currentInputValue, listening, resetTranscript]);

  // Update parent component only when NEW speech is detected
  useEffect(() => {
    if (listening && transcript && transcript !== prevTranscriptRef.current) {
      prevTranscriptRef.current = transcript;
      if (onTranscriptChange) {
        // Append new transcript to the base text (user's manually edited text)
        const combinedText = baseTextRef.current ? `${baseTextRef.current} ${transcript}`.trim() : transcript;
        onTranscriptChange(combinedText);
        lastInputValueRef.current = combinedText;
      }
    }
  }, [transcript, listening, onTranscriptChange]);

  const startListening = () => {
    // Store current input value as base text (in case user manually edited it)
    baseTextRef.current = currentInputValue.trim();
    lastInputValueRef.current = currentInputValue;
    prevTranscriptRef.current = '';
    resetTranscript();
    SpeechRecognition.startListening({ 
      continuous: true,
      language: 'en-IN', // Better for Indian English accents
      interimResults: true, // Show results as you speak
    });
  };

  const stopListening = () => {
    SpeechRecognition.stopListening();
    // Signal parent that listening stopped - parent will use its current input value
    if (onStopListening) {
      onStopListening();
    }
    // Reset all transcript state for next voice input
    resetTranscript();
    prevTranscriptRef.current = '';
    baseTextRef.current = '';
    lastInputValueRef.current = '';
  };

  const toggleListening = () => {
    if (listening) {
      stopListening();
    } else {
      startListening();
    }
  };

  // Browser compatibility check
  if (!browserSupportsSpeechRecognition) {
    return (
      <div className="relative group">
        <button
          disabled
          className="p-2 rounded-full bg-gray-200 text-gray-400 cursor-not-allowed"
          title="Speech recognition not supported in this browser"
        >
          <MicOff size={20} />
        </button>
        <div className="absolute bottom-full right-0 mb-2 hidden group-hover:block bg-gray-800 text-white text-xs rounded py-1 px-2 whitespace-nowrap z-10">
          Voice input not supported in this browser
        </div>
      </div>
    );
  }

  // Microphone permission check
  if (!isMicrophoneAvailable) {
    return (
      <div className="relative group">
        <button
          disabled
          className="p-2 rounded-full bg-red-100 text-red-400 cursor-not-allowed"
          title="Microphone access denied"
        >
          <MicOff size={20} />
        </button>
        <div className="absolute bottom-full right-0 mb-2 hidden group-hover:block bg-gray-800 text-white text-xs rounded py-1 px-2 whitespace-nowrap z-10">
          Please allow microphone access
        </div>
      </div>
    );
  }

  return (
    <div className="relative">
      <button
        type="button"
        onClick={toggleListening}
        disabled={disabled}
        className={`p-2 rounded-full transition-all duration-200 ${
          listening
            ? 'bg-red-500 text-white animate-pulse shadow-lg'
            : disabled
            ? 'bg-gray-200 text-gray-400 cursor-not-allowed'
            : 'bg-blue-500 text-white hover:bg-blue-600 active:scale-95'
        }`}
        title={listening ? 'Stop recording' : 'Start voice input'}
      >
        {listening ? <Mic size={20} className="animate-pulse" /> : <Mic size={20} />}
      </button>
      
      {listening && (
        <div className="absolute bottom-full right-0 mb-2 bg-red-500 text-white text-xs rounded py-1 px-3 whitespace-nowrap animate-bounce">
          Listening...
        </div>
      )}
    </div>
  );
}

export default VoiceInput;

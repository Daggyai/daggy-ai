import os
from google.cloud import speech_v1
from google.oauth2 import service_account
import librosa
import numpy as np
from typing import Dict, List, Tuple
import io

class AudioAnalyzer:
    """
    Audio Analyzer for medical sound detection and transcription
    Using Google Cloud Speech-to-Text API
    """
    
    def __init__(self):
        """Initialize audio analyzer with Google Cloud credentials"""
        try:
            # Initialize Google Cloud Speech client
            credentials_path = os.getenv("GOOGLE_CLOUD_CREDENTIALS")
            if credentials_path and os.path.exists(credentials_path):
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_path
                )
                self.speech_client = speech_v1.SpeechClient(credentials=credentials)
            else:
                # Fallback to default credentials
                self.speech_client = speech_v1.SpeechClient()
        except Exception as e:
            print(f"Warning: Google Cloud initialization failed: {e}")
            self.speech_client = None
    
    def analyze_audio(self, audio_data: bytes, content_type: str = "audio/wav") -> Dict:
        """
        Analyze audio file and return transcription + sound detection
        
        Args:
            audio_data: Raw audio bytes
            content_type: MIME type of audio (audio/wav, audio/mp3, etc.)
        
        Returns:
            Dict with transcription, detected sounds, and confidence scores
        """
        try:
            # Step 1: Extract audio features
            audio_features = self._extract_audio_features(audio_data)
            
            # Step 2: Classify medical sounds
            detected_sounds = self._classify_medical_sounds(audio_features)
            
            # Step 3: Transcribe audio
            transcript = self._transcribe_audio(audio_data, content_type)
            
            # Step 4: Calculate confidence
            confidence = self._calculate_confidence(detected_sounds)
            
            return {
                "transcript": transcript,
                "detected_sounds": detected_sounds,
                "confidence": confidence,
                "audio_features": self._format_features(audio_features)
            }
        
        except Exception as e:
            raise Exception(f"Audio analysis failed: {str(e)}")
    
    def _extract_audio_features(self, audio_data: bytes) -> Dict:
        """
        Extract audio features using librosa
        """
        try:
            # Convert bytes to audio array
            audio_io = io.BytesIO(audio_data)
            y, sr = librosa.load(audio_io, sr=None)
            
            # Extract features
            features = {
                "mfcc": librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13),
                "spectral_centroid": librosa.feature.spectral_centroid(y=y, sr=sr),
                "zero_crossing_rate": librosa.feature.zero_crossing_rate(y),
                "chroma": librosa.feature.chroma_cqt(y=y, sr=sr),
                "rms": librosa.feature.rms(y=y),
                "sample_rate": sr,
                "duration": librosa.get_duration(y=y, sr=sr)
            }
            
            return features
        
        except Exception as e:
            print(f"Feature extraction failed: {e}")
            return {}
    
    def _classify_medical_sounds(self, audio_features: Dict) -> List[Dict]:
        """
        Classify detected medical sounds
        Uses acoustic features to identify respiratory, cardiovascular, and GI sounds
        """
        detected_sounds = []
        
        if not audio_features:
            return detected_sounds
        
        try:
            mfcc = audio_features.get("mfcc", [])
            spectral_centroid = audio_features.get("spectral_centroid", [])
            zero_crossing_rate = audio_features.get("zero_crossing_rate", [])
            rms = audio_features.get("rms", [])
            
            # Respiratory sound detection (high frequency, high energy variation)
            if len(spectral_centroid) > 0 and len(rms) > 0:
                avg_centroid = np.mean(spectral_centroid)
                rms_variance = np.var(rms)
                
                if avg_centroid > 3000 and rms_variance > 0.01:
                    detected_sounds.append({
                        "type": "respiratory",
                        "sounds": self._detect_respiratory_sounds(audio_features),
                        "confidence": min(0.95, 0.6 + (rms_variance / 100))
                    })
            
            # Cardiovascular sound detection (rhythmic patterns, lower frequency)
            if len(spectral_centroid) > 0:
                avg_centroid = np.mean(spectral_centroid)
                
                if avg_centroid < 2000:
                    detected_sounds.append({
                        "type": "cardiovascular",
                        "sounds": self._detect_cardiovascular_sounds(audio_features),
                        "confidence": min(0.85, 0.5 + (1000 / (avg_centroid + 1)))
                    })
            
            # GI sound detection (intermittent, low frequency)
            if len(rms) > 0:
                rms_mean = np.mean(rms)
                rms_peaks = np.sum(rms > rms_mean * 1.5)
                
                if rms_peaks > 5 and rms_peaks < len(rms) / 4:
                    detected_sounds.append({
                        "type": "gastrointestinal\",\n                        \"sounds\": self._detect_gi_sounds(audio_features),
                        \"confidence\": min(0.8, 0.4 + (rms_peaks / len(rms)))
                    })
            
            return detected_sounds
        
        except Exception as e:
            print(f"Sound classification error: {e}")
            return detected_sounds
    
    def _detect_respiratory_sounds(self, audio_features: Dict) -> List[str]:
        \"\"\"\n        Identify specific respiratory sounds\n        \"\"\"\n        sounds = []\n        \n        try:\n            spectral_centroid = audio_features.get(\"spectral_centroid\", [])\n            zero_crossing_rate = audio_features.get(\"zero_crossing_rate\", [])\n            rms = audio_features.get(\"rms\", [])\n            \n            if len(rms) > 0:\n                rms_mean = np.mean(rms)\n                high_energy_ratio = np.sum(rms > rms_mean * 1.3) / len(rms)\n                \n                if high_energy_ratio > 0.3:\n                    sounds.append(\"cough\")\n                \n                if high_energy_ratio > 0.5:\n                    sounds.append(\"wheezing\")\n            \n            if len(zero_crossing_rate) > 0:\n                zcr_mean = np.mean(zero_crossing_rate)\n                if zcr_mean > 0.1:\n                    sounds.append(\"stridor\")\n            \n            if len(spectral_centroid) > 0:\n                if np.std(spectral_centroid) > 1000:\n                    sounds.append(\"crackling\")\n            \n            return sounds if sounds else [\"normal_breathing\"]\n        \n        except Exception as e:\n            print(f\"Respiratory detection error: {e}\")\n            return [\"unknown\"]\n    \n    def _detect_cardiovascular_sounds(self, audio_features: Dict) -> List[str]:\n        \"\"\"\n        Identify specific cardiovascular sounds\n        \"\"\"\n        sounds = []\n        \n        try:\n            rms = audio_features.get(\"rms\", [])\n            \n            if len(rms) > 0:\n                # Detect rhythmic patterns (S1/S2 heart sounds)\n                rms_normalized = (rms - np.mean(rms)) / (np.std(rms) + 1e-6)\n                peaks = np.sum(rms_normalized > 1.5)\n                \n                if peaks > 0:\n                    sounds.append(\"normal_heart_sounds\")\n                \n                if peaks > len(rms) * 0.2:\n                    sounds.append(\"arrhythmia\")\n                \n                # Detect murmurs (continuous sound)\n                if np.std(rms) > 0.1:\n                    sounds.append(\"murmur\")\n            \n            return sounds if sounds else [\"unknown\"]\n        \n        except Exception as e:\n            print(f\"Cardiovascular detection error: {e}\")\n            return [\"unknown\"]\n    \n    def _detect_gi_sounds(self, audio_features: Dict) -> List[str]:\n        \"\"\"\n        Identify specific gastrointestinal sounds\n        \"\"\"\n        sounds = []\n        \n        try:\n            rms = audio_features.get(\"rms\", [])\n            \n            if len(rms) > 0:\n                rms_mean = np.mean(rms)\n                peak_count = np.sum(rms > rms_mean * 1.5)\n                \n                if peak_count > 0 and peak_count < len(rms) / 5:\n                    sounds.append(\"bowel_sounds\")\n                \n                if np.std(rms) < 0.05:\n                    sounds.append(\"silent_abdomen\")\n            \n            return sounds if sounds else [\"unknown\"]\n        \n        except Exception as e:\n            print(f\"GI detection error: {e}\")\n            return [\"unknown\"]\n    \n    def _transcribe_audio(self, audio_data: bytes, content_type: str) -> str:\n        \"\"\"\n        Transcribe audio using Google Cloud Speech-to-Text\n        \"\"\"\n        if not self.speech_client:\n            return \"[Audio transcription unavailable - Google Cloud not configured]\"\n        \n        try:\n            # Determine encoding from content type\n            encoding_map = {\n                \"audio/wav\": speech_v1.RecognitionConfig.AudioEncoding.LINEAR16,\n                \"audio/mp3\": speech_v1.RecognitionConfig.AudioEncoding.MP3,\n                \"audio/flac\": speech_v1.RecognitionConfig.AudioEncoding.FLAC,\n                \"audio/ogg\": speech_v1.RecognitionConfig.AudioEncoding.OGG_OPUS,\n            }\n            \n            encoding = encoding_map.get(\n                content_type, \n                speech_v1.RecognitionConfig.AudioEncoding.LINEAR16\n            )\n            \n            # Create audio object\n            audio = speech_v1.RecognitionAudio(content=audio_data)\n            \n            # Create config\n            config = speech_v1.RecognitionConfig(\n                encoding=encoding,\n                sample_rate_hertz=16000,\n                language_code=\"en-US\",\n                enable_automatic_punctuation=True,\n            )\n            \n            # Transcribe\n            response = self.speech_client.recognize(config=config, audio=audio)\n            \n            # Extract transcript\n            transcript = \"\"\n            for result in response.results:\n                transcript += result.alternatives[0].transcript\n            \n            return transcript if transcript else \"[No speech detected in audio]\"\n        \n        except Exception as e:\n            print(f\"Transcription error: {e}\")\n            return f\"[Transcription failed: {str(e)}]\"\n    \n    def _calculate_confidence(self, detected_sounds: List[Dict]) -> float:\n        \"\"\"\n        Calculate overall confidence score\n        \"\"\"\n        if not detected_sounds:\n            return 0.0\n        \n        confidences = [sound.get(\"confidence\", 0) for sound in detected_sounds]\n        return min(1.0, np.mean(confidences))\n    \n    def _format_features(self, audio_features: Dict) -> Dict:\n        \"\"\"\n        Format audio features for response\n        \"\"\"\n        formatted = {}\n        \n        if \"duration\" in audio_features:\n            formatted[\"duration_seconds\"] = round(audio_features[\"duration\"], 2)\n        \n        if \"sample_rate\" in audio_features:\n            formatted[\"sample_rate_hz\"] = audio_features[\"sample_rate\"]\n        \n        if \"spectral_centroid\" in audio_features:\n            spectral = audio_features[\"spectral_centroid\"]\n            formatted[\"spectral_centroid_hz\"] = round(float(np.mean(spectral)), 2)\n        \n        if \"zero_crossing_rate\" in audio_features:\n            zcr = audio_features[\"zero_crossing_rate\"]\n            formatted[\"zero_crossing_rate\"] = round(float(np.mean(zcr)), 4)\n        \n        return formatted

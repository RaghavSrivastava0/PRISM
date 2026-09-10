import React, { useRef, useState, useEffect } from 'react';
import { Camera, RefreshCw, AlertCircle, CheckCircle2 } from 'lucide-react';

export default function CameraCapture({ onCapture, isProcessing }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const [stream, setStream] = useState(null);
  const [cameraError, setCameraError] = useState(null);
  const [isCameraActive, setIsCameraActive] = useState(false);

  const startCamera = async () => {
    setCameraError(null);
    try {
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        throw new Error('Camera API (getUserMedia) is not supported in this browser or context.');
      }
      const mediaStream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: 'environment' },
          width: { ideal: 1920 },
          height: { ideal: 1080 }
        },
        audio: false
      });
      setStream(mediaStream);
      if (videoRef.current) {
        videoRef.current.srcObject = mediaStream;
      }
      setIsCameraActive(true);
    } catch (err) {
      console.warn('Camera access issue:', err);
      setCameraError(err.message || 'Unable to access camera.');
      setIsCameraActive(false);
    }
  };

  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach(track => track.stop());
      setStream(null);
    }
    setIsCameraActive(false);
  };

  useEffect(() => {
    startCamera();
    return () => stopCamera();
  }, []);

  const handleCapture = () => {
    if (!videoRef.current || !canvasRef.current) return;
    const video = videoRef.current;
    const canvas = canvasRef.current;

    canvas.width = video.videoWidth || 1280;
    canvas.height = video.videoHeight || 720;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob((blob) => {
      if (blob) {
        const file = new File([blob], 'camera_capture.png', { type: 'image/png' });
        onCapture(file);
      }
    }, 'image/png');
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {cameraError && (
        <div style={{
          backgroundColor: 'rgba(239, 68, 68, 0.15)',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          borderRadius: '8px',
          padding: '0.85rem 1rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          color: '#fca5a5',
          fontSize: '0.9rem'
        }}>
          <AlertCircle size={20} />
          <div>
            <strong>Camera Notice:</strong> {cameraError}
            <div style={{ fontSize: '0.8rem', color: '#f87171', marginTop: '0.2rem' }}>
              Note: You can proceed instantly using the 1-Click "Load Demo Sample" buttons or the File Upload option below.
            </div>
          </div>
        </div>
      )}

      <div style={{
        position: 'relative',
        width: '100%',
        height: '420px',
        backgroundColor: '#000',
        borderRadius: '12px',
        overflow: 'hidden',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        border: '1px solid var(--border-color)'
      }}>
        {isCameraActive ? (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            style={{ width: '100%', height: '100%', objectFit: 'cover' }}
          />
        ) : (
          <div style={{ textAlign: 'center', color: 'var(--text-muted)', padding: '2rem' }}>
            <Camera size={48} style={{ opacity: 0.4, marginBottom: '0.75rem' }} />
            <p>Camera is currently inactive</p>
            <button
              type="button"
              onClick={startCamera}
              className="btn-secondary"
              style={{ marginTop: '1rem', fontSize: '0.85rem' }}
            >
              Retry Camera
            </button>
          </div>
        )}

        {/* Alignment Guide Overlay */}
        {isCameraActive && (
          <div style={{
            position: 'absolute',
            top: 0,
            left: 0,
            right: 0,
            bottom: 0,
            pointerEvents: 'none',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            {/* Outer Reference Card Boundary Guide */}
            <div style={{
              width: '80%',
              height: '75%',
              border: '2px dashed rgba(59, 130, 246, 0.7)',
              borderRadius: '8px',
              position: 'relative'
            }}>
              {/* Corner ArUco Targets */}
              <div style={{ position: 'absolute', top: '10px', left: '10px', width: '36px', height: '36px', border: '2px solid #60a5fa' }} />
              <div style={{ position: 'absolute', top: '10px', right: '10px', width: '36px', height: '36px', border: '2px solid #60a5fa' }} />
              <div style={{ position: 'absolute', bottom: '10px', right: '10px', width: '36px', height: '36px', border: '2px solid #60a5fa' }} />
              <div style={{ position: 'absolute', bottom: '10px', left: '10px', width: '36px', height: '36px', border: '2px solid #60a5fa' }} />

              {/* Central Vial Ring Guide */}
              <div style={{
                position: 'absolute',
                top: '55%',
                left: '50%',
                transform: 'translate(-50%, -50%)',
                width: '70px',
                height: '70px',
                border: '3px solid #10b981',
                borderRadius: '50%',
                boxShadow: '0 0 10px rgba(16, 185, 129, 0.5)'
              }} />

              <div style={{
                position: 'absolute',
                bottom: '12px',
                width: '100%',
                textAlign: 'center',
                color: 'rgba(255, 255, 255, 0.85)',
                fontSize: '0.8rem',
                textShadow: '0 1px 3px rgba(0,0,0,0.8)'
              }}>
                Align reference card corners in blue boxes & vial in green circle
              </div>
            </div>
          </div>
        )}
      </div>

      <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
        <button
          type="button"
          onClick={handleCapture}
          disabled={!isCameraActive || isProcessing}
          className="btn-primary"
          style={{ padding: '0.75rem 2rem', fontSize: '1rem' }}
        >
          <Camera size={18} />
          {isProcessing ? 'Processing Reaction...' : 'Capture & Analyze'}
        </button>

        {isCameraActive && (
          <button
            type="button"
            onClick={startCamera}
            className="btn-secondary"
            title="Restart Camera"
          >
            <RefreshCw size={16} />
          </button>
        )}
      </div>

      <canvas ref={canvasRef} style={{ display: 'none' }} />
    </div>
  );
}

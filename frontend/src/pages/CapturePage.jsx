import React, { useState, useEffect } from 'react';
import { Camera, Upload, Sparkles, MapPin, User, AlertCircle, CheckCircle2, FileText, ArrowRight } from 'lucide-react';
import CameraCapture from '../components/CameraCapture';
import ResultCard from '../components/ResultCard';
import RecordDetail from '../components/RecordDetail';
import { submitTest, getDemoSamples, fetchSampleBlob } from '../api';

export default function CapturePage() {
  const [operatorId, setOperatorId] = useState('OFFICER-4192');
  const [latitude, setLatitude] = useState('28.6139');
  const [longitude, setLongitude] = useState('77.2090');
  const [gpsStatus, setGpsStatus] = useState('default'); // 'requesting' | 'acquired' | 'fallback' | 'default'

  const [activeTab, setActiveTab] = useState('demo'); // 'demo' | 'camera' | 'upload'
  const [demoSamples, setDemoSamples] = useState([]);
  const [selectedFile, setSelectedFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);
  const [isDragging, setIsDragging] = useState(false);

  const [isProcessing, setIsProcessing] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);
  const [lastResult, setLastResult] = useState(null);
  const [detailModalRecord, setDetailModalRecord] = useState(null);

  // Load demo samples list
  useEffect(() => {
    getDemoSamples()
      .then(setDemoSamples)
      .catch((err) => console.warn('Could not load demo samples manifest:', err));
  }, []);

  // Gracefully attempt Geolocation (5 second short timeout, never stalls demo)
  useEffect(() => {
    if (navigator.geolocation) {
      setGpsStatus('requesting');
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          setLatitude(pos.coords.latitude.toFixed(6));
          setLongitude(pos.coords.longitude.toFixed(6));
          setGpsStatus('acquired');
        },
        (err) => {
          console.warn('Geolocation unavailable/denied, falling back to default:', err.message);
          setGpsStatus('fallback');
        },
        { timeout: 5000, maximumAge: 60000 }
      );
    } else {
      setGpsStatus('fallback');
    }
  }, []);

  // Handler for running test
  const executePipeline = async (imageFile) => {
    if (!imageFile) {
      setErrorMessage('No image provided for analysis.');
      return;
    }
    if (!operatorId.trim()) {
      setErrorMessage('Operator ID is required.');
      return;
    }

    setIsProcessing(true);
    setErrorMessage(null);

    try {
      const formData = new FormData();
      formData.append('image', imageFile);
      formData.append('operator_id', operatorId.trim());
      if (latitude && !isNaN(parseFloat(latitude))) {
        formData.append('latitude', parseFloat(latitude));
      }
      if (longitude && !isNaN(parseFloat(longitude))) {
        formData.append('longitude', parseFloat(longitude));
      }

      const result = await submitTest(formData);
      setLastResult(result);
    } catch (err) {
      setErrorMessage(err.message || 'Pipeline processing failed.');
    } finally {
      setIsProcessing(false);
    }
  };

  // 1-Click demo sample loader
  const handleLoadDemoSample = async (sample) => {
    setIsProcessing(true);
    setErrorMessage(null);
    try {
      const blob = await fetchSampleBlob(sample.filename);
      const file = new File([blob], sample.filename, { type: 'image/png' });
      await executePipeline(file);
    } catch (err) {
      setErrorMessage(`Failed to load demo sample: ${err.message}`);
      setIsProcessing(false);
    }
  };

  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setFilePreview(URL.createObjectURL(file));
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer?.files?.[0];
    if (file) {
      setSelectedFile(file);
      setFilePreview(URL.createObjectURL(file));
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  return (
    <div className="container" style={{ maxWidth: '1000px' }}>
      {/* Page Title & Context Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.75rem' }}>
        <div>
          <div style={{ fontSize: '0.85rem', color: '#60a5fa', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Smart India Hackathon • Problem 26231
          </div>
          <h1 style={{ fontSize: '2rem', fontWeight: 800, marginTop: '0.2rem' }}>
            Field Reagent Capture & Sealing
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginTop: '0.35rem' }}>
            Real-time colorimetric analysis for Marquis reagent. Computer-vision calibration, CIELAB ΔE00 classification, and tamper-evident Ed25519 digital sealing.
          </p>
        </div>

        {/* Printable Card Downloads */}
        <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <a
            href="/api/reference-card/pdf"
            download="PRISM_Reference_Card.pdf"
            className="btn-secondary"
            style={{ textDecoration: 'none', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}
            title="Download printable A4 reference card PDF"
          >
            <FileText size={15} color="#60a5fa" /> Reference Card (PDF)
          </a>
          <a
            href="/api/reference-card/png"
            download="PRISM_Reference_Card.png"
            className="btn-secondary"
            style={{ textDecoration: 'none', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}
            title="Download 300 DPI reference card PNG"
          >
            PNG
          </a>
        </div>
      </div>

      {/* Operator & GPS Input Strip */}
      <div className="prism-card" style={{ marginBottom: '1.5rem', backgroundColor: '#0f172a' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1.25rem', alignItems: 'center' }}>
          <div>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.4rem', fontWeight: 500 }}>
              <User size={15} /> Officer / Operator ID
            </label>
            <input
              type="text"
              value={operatorId}
              onChange={(e) => setOperatorId(e.target.value)}
              placeholder="e.g. OFFICER-4192"
              style={{ width: '100%' }}
            />
          </div>

          <div>
            <label style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '0.4rem', fontWeight: 500 }}>
              <MapPin size={15} /> Latitude / Longitude
              {gpsStatus === 'acquired' && <span style={{ color: '#10b981', fontSize: '0.75rem' }}>(Live GPS Acquired)</span>}
              {gpsStatus === 'fallback' && <span style={{ color: '#fb923c', fontSize: '0.75rem' }}>(Manual / Fallback)</span>}
            </label>
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <input
                type="text"
                value={latitude}
                onChange={(e) => setLatitude(e.target.value)}
                placeholder="Lat"
                style={{ width: '50%' }}
              />
              <input
                type="text"
                value={longitude}
                onChange={(e) => setLongitude(e.target.value)}
                placeholder="Lng"
                style={{ width: '50%' }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Capture Method Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', borderBottom: '1px solid var(--border-color)', marginBottom: '1.5rem' }}>
        <button
          onClick={() => setActiveTab('demo')}
          style={{
            padding: '0.75rem 1.25rem',
            backgroundColor: activeTab === 'demo' ? 'var(--bg-card)' : 'transparent',
            color: activeTab === 'demo' ? '#fff' : 'var(--text-secondary)',
            borderBottom: activeTab === 'demo' ? '2px solid #3b82f6' : 'none',
            borderRadius: '6px 6px 0 0',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}
        >
          <Sparkles size={16} color="#60a5fa" />
          <strong>1-Click Demo Samples (Primary Demo)</strong>
        </button>

        <button
          onClick={() => setActiveTab('camera')}
          style={{
            padding: '0.75rem 1.25rem',
            backgroundColor: activeTab === 'camera' ? 'var(--bg-card)' : 'transparent',
            color: activeTab === 'camera' ? '#fff' : 'var(--text-secondary)',
            borderBottom: activeTab === 'camera' ? '2px solid #3b82f6' : 'none',
            borderRadius: '6px 6px 0 0',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}
        >
          <Camera size={16} />
          Live Camera Capture
        </button>

        <button
          onClick={() => setActiveTab('upload')}
          style={{
            padding: '0.75rem 1.25rem',
            backgroundColor: activeTab === 'upload' ? 'var(--bg-card)' : 'transparent',
            color: activeTab === 'upload' ? '#fff' : 'var(--text-secondary)',
            borderBottom: activeTab === 'upload' ? '2px solid #3b82f6' : 'none',
            borderRadius: '6px 6px 0 0',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}
        >
          <Upload size={16} />
          Upload Image File
        </button>
      </div>

      {/* Error Alert */}
      {errorMessage && (
        <div style={{
          backgroundColor: 'rgba(239, 68, 68, 0.15)',
          border: '1px solid rgba(239, 68, 68, 0.4)',
          borderRadius: '8px',
          padding: '1rem',
          marginBottom: '1.5rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.75rem',
          color: '#fca5a5'
        }}>
          <AlertCircle size={22} style={{ flexShrink: 0 }} />
          <div>
            <strong>Processing Error:</strong> {errorMessage}
          </div>
        </div>
      )}

      {/* Tab 1: 1-Click Demo Samples */}
      {activeTab === 'demo' && (
        <div className="prism-card">
          <div style={{ marginBottom: '1.25rem' }}>
            <h3 style={{ fontSize: '1.15rem', fontWeight: 600 }}>Instant Demonstration Triggers</h3>
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '0.25rem' }}>
              Select any reaction class below to feed its synthetic reference sample through the complete end-to-end computer-vision, color-science, and cryptographic sealing pipeline.
            </p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1rem' }}>
            {/* Opioid button */}
            <div style={{
              backgroundColor: '#0f172a',
              border: '1px solid rgba(168, 85, 247, 0.4)',
              borderRadius: '10px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                  <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#a855f7' }} />
                  <span className="badge badge-opioid">Positive – Opioid</span>
                </div>
                <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Purple Reaction</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                  Simulates Marquis reagent turning deep purple upon exposure to morphine, codeine, or heroin.
                </p>
              </div>
              <button
                type="button"
                disabled={isProcessing}
                onClick={() => handleLoadDemoSample({ filename: 'sample_positive_opioid.png' })}
                className="btn-primary"
                style={{ marginTop: '1rem', backgroundColor: '#7e22ce' }}
              >
                {isProcessing ? 'Processing...' : 'Run Opioid Sample'}
              </button>
            </div>

            {/* Amphetamine button */}
            <div style={{
              backgroundColor: '#0f172a',
              border: '1px solid rgba(249, 115, 22, 0.4)',
              borderRadius: '10px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                  <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#f97316' }} />
                  <span className="badge badge-amphetamine">Positive – Amphetamine</span>
                </div>
                <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Orange/Brown Reaction</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                  Simulates Marquis reagent turning reddish-orange upon contact with amphetamine or methamphetamine.
                </p>
              </div>
              <button
                type="button"
                disabled={isProcessing}
                onClick={() => handleLoadDemoSample({ filename: 'sample_positive_amphetamine.png' })}
                className="btn-primary"
                style={{ marginTop: '1rem', backgroundColor: '#ea580c' }}
              >
                {isProcessing ? 'Processing...' : 'Run Amphetamine Sample'}
              </button>
            </div>

            {/* Negative button */}
            <div style={{
              backgroundColor: '#0f172a',
              border: '1px solid rgba(16, 185, 129, 0.4)',
              borderRadius: '10px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                  <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#10b981' }} />
                  <span className="badge badge-negative">Negative</span>
                </div>
                <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Unreacted Pale Reagent</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                  Simulates unreacted baseline reagent showing pale yellowish appearance (negative presumptive test).
                </p>
              </div>
              <button
                type="button"
                disabled={isProcessing}
                onClick={() => handleLoadDemoSample({ filename: 'sample_negative.png' })}
                className="btn-primary"
                style={{ marginTop: '1rem', backgroundColor: '#059669' }}
              >
                {isProcessing ? 'Processing...' : 'Run Negative Sample'}
              </button>
            </div>

            {/* Inconclusive reaction button */}
            <div style={{
              backgroundColor: '#0f172a',
              border: '1px solid rgba(234, 179, 8, 0.4)',
              borderRadius: '10px',
              padding: '1.25rem',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between'
            }}>
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.4rem' }}>
                  <span style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: '#eab308' }} />
                  <span className="badge badge-inconclusive">Inconclusive Reaction</span>
                </div>
                <h4 style={{ fontSize: '1rem', fontWeight: 600 }}>Ambiguous Reaction</h4>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
                  Simulates reaction color with 5.0 ≤ ΔE00 &lt; 15.0 requiring secondary confirmatory referral.
                </p>
              </div>
              <button
                type="button"
                disabled={isProcessing}
                onClick={() => handleLoadDemoSample({ filename: 'sample_inconclusive.png' })}
                className="btn-primary"
                style={{ marginTop: '1rem', backgroundColor: '#ca8a04' }}
              >
                {isProcessing ? 'Processing...' : 'Run Inconclusive Sample'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Live Camera Capture */}
      {activeTab === 'camera' && (
        <div className="prism-card">
          <CameraCapture onCapture={executePipeline} isProcessing={isProcessing} />
        </div>
      )}

      {/* Tab 3: Upload Image File */}
      {activeTab === 'upload' && (
        <div className="prism-card">
          <div
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            style={{
              border: isDragging ? '2px dashed #60a5fa' : '2px dashed var(--border-color)',
              borderRadius: '10px',
              padding: '2.5rem',
              textAlign: 'center',
              backgroundColor: isDragging ? 'rgba(59, 130, 246, 0.1)' : '#0f172a',
              cursor: 'pointer',
              transition: 'background-color 0.2s, border-color 0.2s'
            }}
          >
            <input
              type="file"
              accept="image/*"
              id="file-upload"
              onChange={handleFileChange}
              style={{ display: 'none' }}
            />
            <label htmlFor="file-upload" style={{ cursor: 'pointer', display: 'block' }}>
              <Upload size={40} style={{ color: isDragging ? '#93c5fd' : '#60a5fa', marginBottom: '0.75rem' }} />
              <div style={{ fontSize: '1rem', fontWeight: 600 }}>
                {isDragging ? 'Drop Image Here to Analyze' : 'Choose or drag & drop image file'}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '0.25rem' }}>
                Supports PNG, JPEG photographs with visible PRISM reference card
              </div>
            </label>
          </div>

          {filePreview && (
            <div style={{ marginTop: '1.25rem', display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <img
                src={filePreview}
                alt="Selected preview"
                style={{ width: '90px', height: '60px', objectFit: 'cover', borderRadius: '6px', border: '1px solid var(--border-color)' }}
              />
              <div style={{ flex: 1 }}>
                <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{selectedFile?.name}</div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  {(selectedFile?.size / 1024).toFixed(1)} KB
                </div>
              </div>
              <button
                type="button"
                onClick={() => executePipeline(selectedFile)}
                disabled={isProcessing}
                className="btn-primary"
              >
                {isProcessing ? 'Processing...' : 'Analyze & Seal'}
              </button>
            </div>
          )}
        </div>
      )}

      {/* Result Card (shown after analysis) */}
      {lastResult && (
        <ResultCard
          record={lastResult}
          onOpenDetail={(rec) => setDetailModalRecord(rec)}
        />
      )}

      {/* Detail Modal */}
      {detailModalRecord && (
        <RecordDetail
          record={detailModalRecord}
          onClose={() => setDetailModalRecord(null)}
        />
      )}
    </div>
  );
}

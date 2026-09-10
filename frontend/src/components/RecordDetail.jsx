import React, { useState } from 'react';
import { X, ShieldCheck, CheckCircle2, XCircle, AlertTriangle, Copy, Check, MapPin, User, Clock, Hash, Key } from 'lucide-react';
import { verifyTestSignature } from '../api';

export default function RecordDetail({ record, onClose }) {
  const [verificationResult, setVerificationResult] = useState(null);
  const [isVerifying, setIsVerifying] = useState(false);
  const [copiedKey, setCopiedKey] = useState(null);

  if (!record) return null;

  const handleVerify = async () => {
    setIsVerifying(true);
    try {
      const res = await verifyTestSignature(record.id);
      setVerificationResult(res);
    } catch (err) {
      setVerificationResult({
        valid: false,
        message: err.message || 'Signature verification request failed',
        signature_valid: false,
        image_hash_matches: false,
      });
    } finally {
      setIsVerifying(false);
    }
  };

  const copyToClipboard = (text, key) => {
    navigator.clipboard.writeText(text);
    setCopiedKey(key);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const getBadge = (classification) => {
    switch (classification) {
      case 'positive_opioid':
        return <span className="badge badge-opioid">● Positive – Opioid (Purple)</span>;
      case 'positive_amphetamine':
        return <span className="badge badge-amphetamine">● Positive – Amphetamine (Orange/Brown)</span>;
      case 'negative':
        return <span className="badge badge-negative">● Negative (Unreacted)</span>;
      default:
        return <span className="badge badge-inconclusive">● Inconclusive</span>;
    }
  };

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        {/* Modal Header */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem', marginBottom: '1.5rem' }}>
          <div>
            <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
              Forensic Evidence Record
            </div>
            <h2 style={{ fontSize: '1.5rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.75rem', marginTop: '0.25rem' }}>
              Test ID: {record.id.slice(0, 8)}...
              {getBadge(record.classification)}
            </h2>
          </div>
          <button
            onClick={onClose}
            style={{ background: 'transparent', color: 'var(--text-muted)', padding: '0.5rem' }}
          >
            <X size={24} />
          </button>
        </div>

        {/* Verification Status Card / Action */}
        <div style={{
          backgroundColor: '#0f172a',
          border: '1px solid var(--border-color)',
          borderRadius: '10px',
          padding: '1.25rem',
          marginBottom: '1.5rem',
          display: 'flex',
          flexDirection: 'column',
          gap: '1rem'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div>
              <div style={{ fontSize: '0.95rem', fontWeight: 600 }}>
                Server-Side Cryptographic Seal (Ed25519 + SHA-256)
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
                Recomputes disk image hash, canonical payload, and verifies digital signature.
              </div>
            </div>

            <button
              onClick={handleVerify}
              disabled={isVerifying}
              className="btn-primary"
              style={{ padding: '0.65rem 1.25rem' }}
            >
              <ShieldCheck size={18} />
              {isVerifying ? 'Verifying Cryptographic Seal...' : 'Verify Signature'}
            </button>
          </div>

          {verificationResult && (
            <div style={{
              backgroundColor: verificationResult.valid ? 'rgba(16, 185, 129, 0.12)' : 'rgba(239, 68, 68, 0.12)',
              border: `1px solid ${verificationResult.valid ? 'rgba(16, 185, 129, 0.4)' : 'rgba(239, 68, 68, 0.4)'}`,
              borderRadius: '8px',
              padding: '1rem',
              marginTop: '0.5rem'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.5rem' }}>
                {verificationResult.valid ? (
                  <CheckCircle2 size={24} style={{ color: '#10b981' }} />
                ) : (
                  <XCircle size={24} style={{ color: '#ef4444' }} />
                )}
                <div>
                  <div style={{ fontWeight: 700, fontSize: '1.05rem', color: verificationResult.valid ? '#34d399' : '#f87171' }}>
                    {verificationResult.valid ? '✅ Cryptographic Seal Authentic & Verified' : '❌ Cryptographic Seal Tampered or Invalid'}
                  </div>
                  <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                    {verificationResult.message}
                  </div>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.5rem', marginTop: '0.75rem', fontSize: '0.8rem' }}>
                <div style={{ color: verificationResult.image_hash_matches ? '#34d399' : '#f87171' }}>
                  {verificationResult.image_hash_matches ? '✓' : '✗'} Image Disk Hash Match
                </div>
                <div style={{ color: verificationResult.signature_valid ? '#34d399' : '#f87171' }}>
                  {verificationResult.signature_valid ? '✓' : '✗'} Ed25519 Signature Match
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Side-by-Side Images */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem', marginBottom: '1.5rem' }}>
          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>
              1. Raw Captured Image:
            </div>
            <div style={{
              borderRadius: '8px',
              overflow: 'hidden',
              border: '1px solid var(--border-color)',
              backgroundColor: '#000',
              height: '240px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <img
                src={record.image_path}
                alt="Raw test capture"
                style={{ width: '100%', height: '100%', objectFit: 'contain' }}
              />
            </div>
          </div>

          <div>
            <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>
              2. Homography Warped & Calibrated Canonical Card (800×500):
            </div>
            <div style={{
              borderRadius: '8px',
              overflow: 'hidden',
              border: '1px solid var(--border-color)',
              backgroundColor: '#000',
              height: '240px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}>
              <img
                src={record.corrected_image_path}
                alt="Warped and calibrated test card"
                style={{ width: '100%', height: '100%', objectFit: 'contain' }}
              />
            </div>
          </div>
        </div>

        {/* Metadata Grid */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.5rem' }}>
          <div style={{ backgroundColor: '#0f172a', padding: '0.85rem', borderRadius: '8px' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Officer / Operator ID</div>
            <div style={{ fontWeight: 600, fontSize: '1rem', marginTop: '0.2rem' }}>{record.operator_id}</div>
          </div>

          <div style={{ backgroundColor: '#0f172a', padding: '0.85rem', borderRadius: '8px' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Capture Timestamp (UTC)</div>
            <div style={{ fontWeight: 600, fontSize: '0.95rem', marginTop: '0.2rem' }}>
              {new Date(record.created_at).toISOString()}
            </div>
          </div>

          <div style={{ backgroundColor: '#0f172a', padding: '0.85rem', borderRadius: '8px' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>GPS Geolocation</div>
            <div style={{ fontWeight: 600, fontSize: '0.95rem', marginTop: '0.2rem' }}>
              {record.latitude && record.longitude ? (
                <a
                  href={`https://www.google.com/maps?q=${record.latitude},${record.longitude}`}
                  target="_blank"
                  rel="noreferrer"
                  style={{ color: '#60a5fa', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: '0.35rem' }}
                >
                  <MapPin size={14} /> {record.latitude.toFixed(4)}, {record.longitude.toFixed(4)}
                </a>
              ) : (
                'Unavailable'
              )}
            </div>
          </div>

          <div style={{ backgroundColor: '#0f172a', padding: '0.85rem', borderRadius: '8px' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>ΔE00 Metric Breakdown</div>
            <div style={{ fontSize: '0.85rem', marginTop: '0.2rem' }}>
              O: <strong>{record.delta_e_opioid.toFixed(1)}</strong> | A: <strong>{record.delta_e_amphetamine.toFixed(1)}</strong> | N: <strong>{record.delta_e_negative.toFixed(1)}</strong>
            </div>
          </div>
        </div>

        {/* Cryptographic Artifacts */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <Hash size={14} /> SHA-256 Canonical Image Hash:
              </div>
              <button
                onClick={() => copyToClipboard(record.image_hash, 'hash')}
                style={{ background: 'transparent', color: 'var(--text-muted)', fontSize: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}
              >
                {copiedKey === 'hash' ? <Check size={12} color="#10b981" /> : <Copy size={12} />}
                {copiedKey === 'hash' ? 'Copied' : 'Copy'}
              </button>
            </div>
            <div className="mono" style={{ backgroundColor: '#0f172a', padding: '0.65rem 0.85rem', borderRadius: '6px', fontSize: '0.85rem', color: '#93c5fd', wordBreak: 'break-all' }}>
              {record.image_hash}
            </div>
          </div>

          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <Key size={14} /> Deterministic Signed Payload (ISO / BSA §63 Format):
              </div>
              <button
                onClick={() => copyToClipboard(record.canonical_payload, 'payload')}
                style={{ background: 'transparent', color: 'var(--text-muted)', fontSize: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}
              >
                {copiedKey === 'payload' ? <Check size={12} color="#10b981" /> : <Copy size={12} />}
                {copiedKey === 'payload' ? 'Copied' : 'Copy'}
              </button>
            </div>
            <div className="mono" style={{ backgroundColor: '#0f172a', padding: '0.65rem 0.85rem', borderRadius: '6px', fontSize: '0.8rem', color: '#cbd5e1', wordBreak: 'break-all' }}>
              {record.canonical_payload}
            </div>
          </div>

          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                <ShieldCheck size={14} /> Ed25519 Digital Signature:
              </div>
              <button
                onClick={() => copyToClipboard(record.signature, 'sig')}
                style={{ background: 'transparent', color: 'var(--text-muted)', fontSize: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.25rem' }}
              >
                {copiedKey === 'sig' ? <Check size={12} color="#10b981" /> : <Copy size={12} />}
                {copiedKey === 'sig' ? 'Copied' : 'Copy'}
              </button>
            </div>
            <div className="mono" style={{ backgroundColor: '#0f172a', padding: '0.65rem 0.85rem', borderRadius: '6px', fontSize: '0.75rem', color: '#c084fc', wordBreak: 'break-all' }}>
              {record.signature}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

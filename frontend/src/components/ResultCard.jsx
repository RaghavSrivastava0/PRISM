import React from 'react';
import { ShieldCheck, ArrowRight, CheckCircle2, AlertTriangle, XCircle, MapPin, User, Clock, Hash } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function ResultCard({ record, onOpenDetail }) {
  if (!record) return null;

  const getBadge = (classification) => {
    switch (classification) {
      case 'positive_opioid':
        return <span className="badge badge-opioid">● Positive – Opioid (Purple)</span>;
      case 'positive_amphetamine':
        return <span className="badge badge-amphetamine">● Positive – Amphetamine (Orange/Brown)</span>;
      case 'negative':
        return <span className="badge badge-negative">● Negative (Unreacted)</span>;
      default:
        return <span className="badge badge-inconclusive">● Inconclusive Reaction</span>;
    }
  };

  return (
    <div className="prism-card" style={{ marginTop: '1.5rem', border: '1px solid #3b82f6' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '1rem', marginBottom: '1.25rem' }}>
        <div>
          <div style={{ fontSize: '0.85rem', color: 'var(--text-muted)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            Analysis & Sealing Complete
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginTop: '0.35rem' }}>
            <h3 style={{ fontSize: '1.4rem', fontWeight: 700 }}>Classification Result</h3>
            {getBadge(record.classification)}
          </div>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button
            onClick={() => onOpenDetail && onOpenDetail(record)}
            className="btn-primary"
            style={{ fontSize: '0.85rem', padding: '0.5rem 1rem' }}
          >
            <ShieldCheck size={16} />
            Inspect & Verify Record
          </button>
          <Link
            to="/dashboard"
            className="btn-secondary"
            style={{ fontSize: '0.85rem', padding: '0.5rem 1rem', textDecoration: 'none' }}
          >
            All Records <ArrowRight size={14} />
          </Link>
        </div>
      </div>

      {/* ΔE2000 Breakdown Grid */}
      <div style={{ marginBottom: '1.5rem' }}>
        <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
          Color Science Decision Metrics (CIELAB ΔE00 vs Reference Profiles):
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '0.75rem' }}>
          <div style={{
            backgroundColor: '#0f172a',
            padding: '0.75rem 1rem',
            borderRadius: '8px',
            border: record.classification === 'positive_opioid' ? '1px solid #a855f7' : '1px solid var(--border-color)'
          }}>
            <div style={{ fontSize: '0.75rem', color: '#c084fc' }}>ΔE00 Opioid (Purple)</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 700 }}>{record.delta_e_opioid.toFixed(2)}</div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Target: dE &lt; 5.0</div>
          </div>

          <div style={{
            backgroundColor: '#0f172a',
            padding: '0.75rem 1rem',
            borderRadius: '8px',
            border: record.classification === 'positive_amphetamine' ? '1px solid #f97316' : '1px solid var(--border-color)'
          }}>
            <div style={{ fontSize: '0.75rem', color: '#fb923c' }}>ΔE00 Amphetamine (Orange)</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 700 }}>{record.delta_e_amphetamine.toFixed(2)}</div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Target: dE &lt; 5.0</div>
          </div>

          <div style={{
            backgroundColor: '#0f172a',
            padding: '0.75rem 1rem',
            borderRadius: '8px',
            border: record.classification === 'negative' ? '1px solid #10b981' : '1px solid var(--border-color)'
          }}>
            <div style={{ fontSize: '0.75rem', color: '#34d399' }}>ΔE00 Negative (Pale)</div>
            <div style={{ fontSize: '1.25rem', fontWeight: 700 }}>{record.delta_e_negative.toFixed(2)}</div>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Target: dE &lt; 5.0</div>
          </div>
        </div>
      </div>

      {/* Images & Cryptographic Seal Summary */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '1.25rem' }}>
        <div>
          <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.4rem', fontWeight: 600 }}>
            Calibrated Canonical Image (Warped 800×500):
          </div>
          <div style={{
            borderRadius: '8px',
            overflow: 'hidden',
            border: '1px solid var(--border-color)',
            backgroundColor: '#000',
            height: '180px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <img
              src={record.corrected_image_path}
              alt="Calibrated test record"
              style={{ width: '100%', height: '100%', objectFit: 'contain' }}
            />
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.65rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <Hash size={12} /> SHA-256 Image Hash:
            </div>
            <div className="mono" style={{ fontSize: '0.8rem', color: '#60a5fa', wordBreak: 'break-all', backgroundColor: '#0f172a', padding: '0.4rem 0.6rem', borderRadius: '6px', marginTop: '0.2rem' }}>
              {record.image_hash}
            </div>
          </div>

          <div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <ShieldCheck size={12} /> Ed25519 Digital Seal Signature:
            </div>
            <div className="mono" style={{ fontSize: '0.75rem', color: '#a78bfa', wordBreak: 'break-all', backgroundColor: '#0f172a', padding: '0.4rem 0.6rem', borderRadius: '6px', marginTop: '0.2rem' }}>
              {record.signature.slice(0, 48)}...
            </div>
          </div>

          <div style={{ display: 'flex', gap: '1.5rem', fontSize: '0.8rem', color: 'var(--text-secondary)', marginTop: '0.2rem' }}>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <User size={14} /> {record.operator_id}
            </span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <MapPin size={14} /> {record.latitude && record.longitude ? `${record.latitude.toFixed(4)}, ${record.longitude.toFixed(4)}` : 'No GPS'}
            </span>
            <span style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <Clock size={14} /> {new Date(record.created_at).toLocaleTimeString()}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

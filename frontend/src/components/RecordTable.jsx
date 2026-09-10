import React from 'react';
import { Eye, ShieldCheck, MapPin, Hash } from 'lucide-react';

export default function RecordTable({ records, onSelectRecord, isLoading }) {
  const getBadge = (classification) => {
    switch (classification) {
      case 'positive_opioid':
        return <span className="badge badge-opioid">Opioid (+)</span>;
      case 'positive_amphetamine':
        return <span className="badge badge-amphetamine">Amphetamine (+)</span>;
      case 'negative':
        return <span className="badge badge-negative">Negative (-)</span>;
      default:
        return <span className="badge badge-inconclusive">Inconclusive</span>;
    }
  };

  if (isLoading) {
    return (
      <div style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-muted)' }}>
        Loading forensic test records...
      </div>
    );
  }

  if (!records || records.length === 0) {
    return (
      <div style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-muted)' }}>
        No matching presumptive test records found.
      </div>
    );
  }

  return (
    <div style={{ overflowX: 'auto' }}>
      <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
        <thead>
          <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)', fontSize: '0.8rem', textTransform: 'uppercase' }}>
            <th style={{ padding: '0.75rem 1rem' }}>Timestamp (UTC)</th>
            <th style={{ padding: '0.75rem 1rem' }}>Classification</th>
            <th style={{ padding: '0.75rem 1rem' }}>ΔE00 Metrics</th>
            <th style={{ padding: '0.75rem 1rem' }}>Operator</th>
            <th style={{ padding: '0.75rem 1rem' }}>Location</th>
            <th style={{ padding: '0.75rem 1rem' }}>Image Hash</th>
            <th style={{ padding: '0.75rem 1rem', textAlign: 'right' }}>Actions</th>
          </tr>
        </thead>
        <tbody>
          {records.map((rec) => (
            <tr
              key={rec.id}
              style={{
                borderBottom: '1px solid rgba(51, 65, 85, 0.5)',
                transition: 'background-color 0.15s'
              }}
              onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'rgba(30, 41, 59, 0.5)'}
              onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
            >
              <td style={{ padding: '0.85rem 1rem', whiteSpace: 'nowrap' }}>
                <div style={{ fontWeight: 500 }}>
                  {new Date(rec.created_at).toLocaleDateString()}
                </div>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                  {new Date(rec.created_at).toLocaleTimeString()}
                </div>
              </td>

              <td style={{ padding: '0.85rem 1rem' }}>
                {getBadge(rec.classification)}
              </td>

              <td style={{ padding: '0.85rem 1rem' }}>
                <div style={{ fontSize: '0.8rem', display: 'flex', gap: '0.6rem' }}>
                  <span title="ΔE00 Opioid" style={{ color: '#c084fc' }}>
                    O: {rec.delta_e_opioid.toFixed(1)}
                  </span>
                  <span title="ΔE00 Amphetamine" style={{ color: '#fb923c' }}>
                    A: {rec.delta_e_amphetamine.toFixed(1)}
                  </span>
                  <span title="ΔE00 Negative" style={{ color: '#34d399' }}>
                    N: {rec.delta_e_negative.toFixed(1)}
                  </span>
                </div>
              </td>

              <td style={{ padding: '0.85rem 1rem', fontWeight: 500 }}>
                {rec.operator_id}
              </td>

              <td style={{ padding: '0.85rem 1rem', color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
                {rec.latitude && rec.longitude ? (
                  <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
                    <MapPin size={13} /> {rec.latitude.toFixed(2)}, {rec.longitude.toFixed(2)}
                  </span>
                ) : (
                  <span style={{ color: 'var(--text-muted)' }}>—</span>
                )}
              </td>

              <td style={{ padding: '0.85rem 1rem' }}>
                <span className="mono" style={{ fontSize: '0.75rem', backgroundColor: '#0f172a', padding: '0.2rem 0.4rem', borderRadius: '4px', color: '#93c5fd' }}>
                  {rec.image_hash.slice(0, 10)}…
                </span>
              </td>

              <td style={{ padding: '0.85rem 1rem', textAlign: 'right' }}>
                <button
                  onClick={() => onSelectRecord(rec)}
                  className="btn-secondary"
                  style={{ fontSize: '0.8rem', padding: '0.4rem 0.75rem' }}
                >
                  <Eye size={14} /> View & Verify
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

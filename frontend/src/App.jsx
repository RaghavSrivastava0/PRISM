import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import { ShieldCheck, Camera, LayoutDashboard, ExternalLink, Key } from 'lucide-react';
import CapturePage from './pages/CapturePage';
import DashboardPage from './pages/DashboardPage';
import { getPublicKey } from './api';

function Navigation() {
  const location = useLocation();
  const [showKeyModal, setShowKeyModal] = useState(false);
  const [pubKey, setPubKey] = useState(null);

  const openKeyModal = async () => {
    setShowKeyModal(true);
    if (!pubKey) {
      try {
        const res = await getPublicKey();
        setPubKey(res);
      } catch (err) {
        console.error('Failed to get public key:', err);
      }
    }
  };

  return (
    <>
      <header className="app-header">
        <Link to="/capture" className="logo-container">
          <span className="logo-badge">PRISM</span>
          <div>
            <div style={{ fontWeight: 700, fontSize: '1.05rem', letterSpacing: '-0.2px' }}>
              Digital Companion for Field Drug Testing
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
              SIH Problem Statement 26231 • Marquis Reagent
            </div>
          </div>
        </Link>

        <nav className="nav-links">
          <Link
            to="/capture"
            className={`nav-btn ${location.pathname === '/capture' ? 'active' : ''}`}
          >
            <Camera size={16} /> Capture
          </Link>
          <Link
            to="/dashboard"
            className={`nav-btn ${location.pathname === '/dashboard' ? 'active' : ''}`}
          >
            <LayoutDashboard size={16} /> Dashboard
          </Link>
          <button
            onClick={openKeyModal}
            className="nav-btn"
            title="Inspect Server Ed25519 Public Key"
          >
            <Key size={15} /> Public Key
          </button>
          <a
            href="/docs"
            target="_blank"
            rel="noreferrer"
            className="nav-btn"
            title="FastAPI Swagger Interactive Documentation"
          >
            API Docs <ExternalLink size={13} />
          </a>
        </nav>
      </header>

      {/* Public Key Inspector Modal */}
      {showKeyModal && (
        <div className="modal-overlay" onClick={() => setShowKeyModal(false)}>
          <div className="modal-content" style={{ maxWidth: '650px' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
              <h3 style={{ fontSize: '1.25rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Key size={20} color="#60a5fa" /> Server Ed25519 Public Key
              </h3>
              <button onClick={() => setShowKeyModal(false)} style={{ background: 'transparent', color: 'var(--text-muted)' }}>
                ✕
              </button>
            </div>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: '1rem' }}>
              This public key is published by PRISM to allow any external agency or courtroom to independently verify the digital signature of presumptive evidence records.
            </p>
            {pubKey ? (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Algorithm</div>
                  <div style={{ fontWeight: 600 }}>{pubKey.algorithm}</div>
                </div>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Public Key (Hex)</div>
                  <div className="mono" style={{ backgroundColor: '#0f172a', padding: '0.5rem', borderRadius: '6px', fontSize: '0.8rem', color: '#93c5fd', wordBreak: 'break-all' }}>
                    {pubKey.public_key_hex}
                  </div>
                </div>
                <div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>Public Key (PEM)</div>
                  <pre className="mono" style={{ backgroundColor: '#0f172a', padding: '0.75rem', borderRadius: '6px', fontSize: '0.75rem', color: '#cbd5e1', overflowX: 'auto' }}>
                    {pubKey.public_key_pem}
                  </pre>
                </div>
              </div>
            ) : (
              <div>Loading public key...</div>
            )}
          </div>
        </div>
      )}
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Navigation />
      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/capture" replace />} />
          <Route path="/capture" element={<CapturePage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="*" element={<Navigate to="/capture" replace />} />
        </Routes>
      </main>
    </BrowserRouter>
  );
}

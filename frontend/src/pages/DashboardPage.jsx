import React, { useState, useEffect } from 'react';
import { Search, Filter, RefreshCw, Shield, FileDown, Plus } from 'lucide-react';
import { Link } from 'react-router-dom';
import RecordTable from '../components/RecordTable';
import RecordDetail from '../components/RecordDetail';
import { listTests } from '../api';

export default function DashboardPage() {
  const [records, setRecords] = useState([]);
  const [totalCount, setTotalCount] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [operatorFilter, setOperatorFilter] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');
  const [selectedClassification, setSelectedClassification] = useState('all');
  const [selectedRecord, setSelectedRecord] = useState(null);

  const fetchRecords = async () => {
    setIsLoading(true);
    try {
      const data = await listTests({
        classification: selectedClassification,
        operator_id: operatorFilter.trim() || undefined,
        start_date: startDate || undefined,
        end_date: endDate || undefined,
        search: searchTerm.trim() || undefined,
        limit: 100,
      });
      setRecords(data.records || []);
      setTotalCount(data.total || 0);
    } catch (err) {
      console.error('Failed to load records:', err);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchRecords();
  }, [selectedClassification, operatorFilter, startDate, endDate]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchRecords();
  };

  const handleResetFilters = () => {
    setSelectedClassification('all');
    setSearchTerm('');
    setOperatorFilter('');
    setStartDate('');
    setEndDate('');
  };

  return (
    <div className="container">
      {/* Top Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.75rem' }}>
        <div>
          <div style={{ fontSize: '0.85rem', color: '#60a5fa', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.5px' }}>
            PRISM Audit Ledger
          </div>
          <h1 style={{ fontSize: '2rem', fontWeight: 800, marginTop: '0.2rem' }}>
            Field Presumptive Records ({totalCount})
          </h1>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginTop: '0.25rem' }}>
            Cryptographically sealed and tamper-evident presumptive drug test ledger (Marquis Reagent).
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
          <button
            onClick={fetchRecords}
            className="btn-secondary"
            title="Refresh Ledger"
            style={{ padding: '0.65rem 0.85rem' }}
          >
            <RefreshCw size={16} />
          </button>
          <Link
            to="/capture"
            className="btn-primary"
            style={{ textDecoration: 'none' }}
          >
            <Plus size={16} /> New Field Test
          </Link>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="prism-card" style={{ marginBottom: '1.5rem', padding: '1.25rem' }}>
        {/* Row 1: Classification Pills & Search */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1rem', borderBottom: '1px solid rgba(51, 65, 85, 0.5)', paddingBottom: '1rem' }}>
          {/* Classification Pills */}
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {[
              { id: 'all', label: 'All Records' },
              { id: 'positive_opioid', label: 'Opioid (+)' },
              { id: 'positive_amphetamine', label: 'Amphetamine (+)' },
              { id: 'negative', label: 'Negative (-)' },
              { id: 'inconclusive', label: 'Inconclusive' },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setSelectedClassification(tab.id)}
                style={{
                  fontSize: '0.85rem',
                  padding: '0.4rem 0.85rem',
                  borderRadius: '9999px',
                  backgroundColor: selectedClassification === tab.id ? '#3b82f6' : '#1e293b',
                  color: selectedClassification === tab.id ? '#fff' : 'var(--text-secondary)',
                  border: '1px solid var(--border-color)',
                  fontWeight: 500
                }}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Search Form */}
          <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '0.5rem', flex: '1 1 260px', maxWidth: '380px' }}>
            <div style={{ position: 'relative', width: '100%' }}>
              <input
                type="text"
                placeholder="Search operator, ID, hash..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                style={{ width: '100%', paddingLeft: '2.2rem' }}
              />
              <Search size={16} style={{ position: 'absolute', left: '0.75rem', top: '50%', transform: 'translateY(-50%)', color: 'var(--text-muted)' }} />
            </div>
            <button type="submit" className="btn-secondary" style={{ padding: '0.5rem 0.85rem' }}>
              Search
            </button>
          </form>
        </div>

        {/* Row 2: Operator Filter & Date Range Filter */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', fontSize: '0.85rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
            {/* Operator Filter */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>Operator:</span>
              <input
                type="text"
                placeholder="e.g. OFFICER-4192"
                value={operatorFilter}
                onChange={(e) => setOperatorFilter(e.target.value)}
                style={{ padding: '0.35rem 0.65rem', fontSize: '0.85rem', width: '160px' }}
              />
            </div>

            {/* Date Range: From / To */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>From:</span>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                style={{ padding: '0.35rem 0.65rem', fontSize: '0.85rem', backgroundColor: '#0f172a', color: '#fff' }}
              />
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>To:</span>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                style={{ padding: '0.35rem 0.65rem', fontSize: '0.85rem', backgroundColor: '#0f172a', color: '#fff' }}
              />
            </div>
          </div>

          {/* Reset Filters button */}
          {(selectedClassification !== 'all' || searchTerm || operatorFilter || startDate || endDate) && (
            <button
              type="button"
              onClick={handleResetFilters}
              className="btn-secondary"
              style={{ fontSize: '0.8rem', padding: '0.35rem 0.75rem', color: '#f87171' }}
            >
              Reset All Filters
            </button>
          )}
        </div>
      </div>

      {/* Main Table */}
      <div className="prism-card" style={{ padding: 0, overflow: 'hidden' }}>
        <RecordTable
          records={records}
          isLoading={isLoading}
          onSelectRecord={(rec) => setSelectedRecord(rec)}
        />
      </div>

      {/* Detail Modal */}
      {selectedRecord && (
        <RecordDetail
          record={selectedRecord}
          onClose={() => setSelectedRecord(null)}
        />
      )}
    </div>
  );
}

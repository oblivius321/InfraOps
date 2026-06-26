import { useState, useEffect } from 'react'
import { fetchAlerts } from '../api'

const RISK_LEVELS = ['all', 'critical', 'high', 'medium', 'low']

export default function Alerts() {
  const [alerts, setAlerts] = useState([])
  const [filter, setFilter] = useState('all')
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState(null)

  const loadAlerts = async () => {
    try {
      const data = await fetchAlerts(filter, search)
      setAlerts(data)
    } catch { /* empty */ }
  }

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { loadAlerts() }, [filter, search])
  useEffect(() => {
    const interval = setInterval(loadAlerts, 10000)
    return () => clearInterval(interval)
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filter, search])

  const formatTime = (iso) => {
    if (!iso) return '--'
    const d = new Date(iso)
    return d.toLocaleString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit', day: '2-digit', month: '2-digit' })
  }

  return (
    <>
      {/* Filters */}
      <div className="filter-bar">
        {RISK_LEVELS.map(level => (
          <button
            key={level}
            className={`filter-btn ${filter === level ? 'active' : ''}`}
            onClick={() => setFilter(level)}
          >
            {level === 'all' ? 'Todos' : level.charAt(0).toUpperCase() + level.slice(1)}
          </button>
        ))}
        <input
          className="search-input"
          placeholder="🔍 Buscar por host ou trigger..."
          value={search}
          onChange={e => setSearch(e.target.value)}
        />
        <span style={{ marginLeft: 'auto', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          {alerts.length} resultado(s)
        </span>
      </div>

      {/* Table */}
      <div className="glass-panel">
        {alerts.length === 0 ? (
          <div className="empty-state">
            <span className="empty-icon">📋</span>
            <span className="empty-text">
              Nenhum alerta processado ainda. Use o Playground na aba Overview para enviar seu primeiro alerta.
            </span>
          </div>
        ) : (
          <div className="data-table-wrapper">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Timestamp</th>
                  <th>Host</th>
                  <th>Trigger</th>
                  <th>Category</th>
                  <th>Risk</th>
                  <th>Priority</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {alerts.map(alert => (
                  <tr key={alert.id} onClick={() => setSelected(alert)} style={{ cursor: 'pointer' }}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.72rem' }}>#{alert.id}</td>
                    <td>{formatTime(alert.received_at)}</td>
                    <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{alert.host}</td>
                    <td>{alert.trigger}</td>
                    <td><span className="badge badge-muted">{alert.category}</span></td>
                    <td><span className={`badge badge-${alert.risk}`}>{alert.risk}</span></td>
                    <td style={{ fontFamily: 'var(--font-mono)' }}>{alert.priority?.toUpperCase()}</td>
                    <td>
                      <span className={`badge ${alert.status === 'resolved' ? 'badge-success' : 'badge-high'}`}>
                        {alert.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Detail Modal */}
      {selected && (
        <div className="modal-overlay" onClick={() => setSelected(null)}>
          <div className="modal-content" onClick={e => e.stopPropagation()}>
            <div className="modal-header">
              <span className="panel-title">Alert #{selected.id} — Detalhes</span>
              <button className="modal-close" onClick={() => setSelected(null)}>✕</button>
            </div>
            <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
              <span className={`badge badge-${selected.risk}`}>{selected.risk}</span>
              <span className="badge badge-muted">{selected.priority?.toUpperCase()}</span>
              <span className={`badge ${selected.status === 'resolved' ? 'badge-success' : 'badge-high'}`}>{selected.status}</span>
            </div>
            <div className="form-group">
              <label className="form-label">Host</label>
              <span style={{ fontSize: '0.85rem' }}>{selected.host}</span>
            </div>
            <div className="form-group">
              <label className="form-label">Trigger</label>
              <span style={{ fontSize: '0.85rem' }}>{selected.trigger}</span>
            </div>
            <div className="form-group">
              <label className="form-label">Recommended Action</label>
              <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                {selected.analysis?.decision?.recommended_action || '--'}
              </span>
            </div>
            <div className="form-group">
              <label className="form-label">Channels</label>
              <div style={{ display: 'flex', gap: '0.3rem', flexWrap: 'wrap' }}>
                {(selected.active_channels || []).map(ch => (
                  <span key={ch} className="badge badge-low">{ch}</span>
                ))}
              </div>
            </div>
            <div className="form-group">
              <label className="form-label">Raw Analysis (JSON)</label>
              <pre style={{
                background: 'var(--bg-main)', padding: '0.75rem', borderRadius: 'var(--radius-sm)',
                fontSize: '0.7rem', color: 'var(--accent)', overflow: 'auto', maxHeight: '250px',
                fontFamily: 'var(--font-mono)',
              }}>
                {JSON.stringify(selected.analysis, null, 2)}
              </pre>
            </div>
          </div>
        </div>
      )}
    </>
  )
}

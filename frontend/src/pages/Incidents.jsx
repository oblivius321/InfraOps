import { useState, useEffect } from 'react'
import { fetchIncidents, acknowledgeIncident } from '../api'

const STATUS_FILTERS = ['all', 'open', 'acknowledged', 'resolved']

export default function Incidents({ showToast }) {
  const [incidents, setIncidents] = useState([])
  const [filter, setFilter] = useState('all')

  const loadIncidents = async () => {
    try {
      const data = await fetchIncidents(filter)
      setIncidents(data)
    } catch { /* empty */ }
  }

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { loadIncidents() }, [filter])
  useEffect(() => {
    const interval = setInterval(loadIncidents, 10000)
    return () => clearInterval(interval)
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filter])

  const handleAcknowledge = async (id) => {
    try {
      await acknowledgeIncident(id)
      showToast('Incidente reconhecido com sucesso!')
      loadIncidents()
    } catch {
      showToast('Falha ao reconhecer incidente.', true)
    }
  }

  const formatTime = (iso) => {
    if (!iso) return '--'
    return new Date(iso).toLocaleString('pt-BR', {
      day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
    })
  }

  const statusIcon = (status) => {
    if (status === 'resolved') return '✅'
    if (status === 'acknowledged') return '👁️'
    return '🔴'
  }

  return (
    <>
      <div className="filter-bar">
        {STATUS_FILTERS.map(s => (
          <button
            key={s}
            className={`filter-btn ${filter === s ? 'active' : ''}`}
            onClick={() => setFilter(s)}
          >
            {s === 'all' ? 'Todos' : s.charAt(0).toUpperCase() + s.slice(1)}
          </button>
        ))}
        <span style={{ marginLeft: 'auto', fontSize: '0.75rem', color: 'var(--text-muted)' }}>
          {incidents.length} incidente(s)
        </span>
      </div>

      {incidents.length === 0 ? (
        <div className="glass-panel">
          <div className="empty-state">
            <span className="empty-icon">📁</span>
            <span className="empty-text">
              Nenhum incidente registrado. Incidentes são criados automaticamente quando alertas são processados pelo pipeline.
            </span>
          </div>
        </div>
      ) : (
        <div className="cards-grid">
          {incidents.map(inc => (
            <div key={inc.id} className="info-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
                <div>
                  <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>INC-{String(inc.id).padStart(3, '0')}</span>
                  <div className="card-name" style={{ marginTop: '0.2rem' }}>
                    {statusIcon(inc.status)} {inc.host}
                  </div>
                </div>
                <span className={`badge badge-${inc.severity}`}>{inc.severity}</span>
              </div>

              <div className="card-desc">{inc.trigger}</div>

              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '0.75rem' }}>
                <span className="badge badge-muted">{inc.category}</span>
                <span className={`badge ${inc.status === 'resolved' ? 'badge-success' : inc.status === 'acknowledged' ? 'badge-low' : 'badge-high'}`}>
                  {inc.status}
                </span>
                <span className="badge badge-muted">{inc.alert_count} alerta(s)</span>
              </div>

              <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
                <div>Primeiro: {formatTime(inc.first_occurrence)}</div>
                <div>Último: {formatTime(inc.last_occurrence)}</div>
                {inc.acknowledged_by && <div>Reconhecido por: {inc.acknowledged_by}</div>}
                {inc.resolved_at && <div>Resolvido em: {formatTime(inc.resolved_at)}</div>}
              </div>

              {inc.status === 'open' && (
                <button
                  className="btn-primary btn-sm"
                  style={{ width: '100%' }}
                  onClick={() => handleAcknowledge(inc.id)}
                >
                  👁️ Acknowledge
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </>
  )
}

import { useState, useEffect } from 'react'
import { fetchPipelineLogs } from '../api'

export default function Automation() {
  const [logs, setLogs] = useState([])

  const loadLogs = async () => {
    try {
      const data = await fetchPipelineLogs()
      setLogs(data)
    } catch { /* empty */ }
  }

  useEffect(() => { loadLogs() }, [])
  useEffect(() => {
    const interval = setInterval(loadLogs, 10000)
    return () => clearInterval(interval)
  }, [])

  const formatTime = (iso) => {
    if (!iso) return '--'
    return new Date(iso).toLocaleString('pt-BR', {
      day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit'
    })
  }

  const llmCount = logs.filter(l => l.used_llm).length
  const totalCount = logs.length

  return (
    <>
      {/* Pipeline Stats */}
      <div className="metrics-row" style={{ gridTemplateColumns: 'repeat(3, 1fr)' }}>
        <div className="metric-card">
          <span className="card-label">Total Executions</span>
          <span className="card-value">{totalCount}</span>
          <span className="card-sub">Pipeline runs</span>
        </div>
        <div className="metric-card">
          <span className="card-label">LLM Calls</span>
          <span className="card-value" style={{ color: 'var(--accent)' }}>{llmCount}</span>
          <span className="card-sub">{totalCount > 0 ? `${Math.round(llmCount / totalCount * 100)}% com IA` : '--'}</span>
        </div>
        <div className="metric-card">
          <span className="card-label">Fallback Rate</span>
          <span className="card-value" style={{ color: 'var(--color-medium)' }}>
            {totalCount > 0 ? `${Math.round((totalCount - llmCount) / totalCount * 100)}%` : '--'}
          </span>
          <span className="card-sub">Sem polimento da LLM</span>
        </div>
      </div>

      {/* Pipeline Architecture */}
      <div className="glass-panel" style={{ marginBottom: '1rem' }}>
        <div className="panel-header">
          <span className="panel-title">🔧 Pipeline Architecture</span>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', justifyContent: 'center', padding: '0.5rem 0' }}>
          {['Normalize', 'Validate', 'Classify', 'Correlate', 'Context', 'Decide', 'Policy', 'Render', 'LLM', 'Output'].map((stage, i) => (
            <div key={stage} style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <div className="stage-chip">
                <span className="stage-icon">✓</span>
                {stage}
              </div>
              {i < 9 && <span style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>→</span>}
            </div>
          ))}
        </div>
      </div>

      {/* Execution Log */}
      <div className="glass-panel">
        <div className="panel-header">
          <span className="panel-title">📜 Execution Log</span>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>Auto-refresh: 10s</span>
        </div>

        {logs.length === 0 ? (
          <div className="empty-state">
            <span className="empty-icon">⚙️</span>
            <span className="empty-text">
              Nenhuma execução registrada. Envie um alerta pela aba Overview para ver o pipeline em ação.
            </span>
          </div>
        ) : (
          <div className="timeline">
            {logs.map(log => (
              <div key={log.id} className="timeline-item">
                <div className={`timeline-dot ${log.risk === 'critical' ? 'error' : log.risk === 'high' ? 'warning' : 'success'}`} />
                <div className="timeline-body">
                  <div className="timeline-title">
                    Alert #{log.alert_id} — {log.host}
                  </div>
                  <div className="timeline-detail" style={{ marginBottom: '0.4rem' }}>
                    {log.trigger}
                  </div>
                  <div className="stages-list">
                    {log.stages.map((s, i) => (
                      <span key={i} className="stage-chip">
                        <span className="stage-icon">✓</span>
                        {s.name}
                      </span>
                    ))}
                    {log.used_llm && (
                      <span className="stage-chip" style={{ background: 'rgba(6,182,212,0.1)', color: 'var(--accent)', borderColor: 'rgba(6,182,212,0.2)' }}>
                        🧠 LLM
                      </span>
                    )}
                  </div>
                </div>
                <div className="timeline-meta">
                  <div className={`badge badge-${log.risk}`}>{log.risk}</div>
                  <div style={{ marginTop: '0.3rem', fontSize: '0.65rem' }}>{formatTime(log.timestamp)}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </>
  )
}

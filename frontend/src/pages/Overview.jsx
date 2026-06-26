import { useState, useEffect } from 'react'
import { fetchAlertStats, processAlert } from '../api'

const PRESETS = {
  cpu: {
    host: 'web-02.prod', trigger: 'High CPU usage on Web-02 (current load: 98%)',
    severity: 'disaster', timestamp: new Date().toISOString(),
    details: { ip: '10.0.2.15', cpu_usage: 98 }
  },
  errors: {
    host: 'api-gw.prod', trigger: 'Elevated error rate in API Gateway (rate: 5.4%)',
    severity: 'high', timestamp: new Date().toISOString(),
    details: { ip: '10.0.1.8', error_rate: 5.4 }
  },
  storage: {
    host: 'db-01.prod', trigger: 'Disk space low on DB-01 (94% utilization)',
    severity: 'average', timestamp: new Date().toISOString(),
    details: { ip: '10.0.3.22', mount_point: '/var/lib/postgresql', used_percent: 94 }
  },
  backup: {
    host: 'backup.prod', trigger: 'Backup job failed (Return code: 1)',
    severity: 'warning', timestamp: new Date().toISOString(),
    details: { ip: '10.0.4.11', job_name: 'daily_pg_dump' }
  },
}

export default function Overview({ showToast }) {
  const [stats, setStats] = useState(null)
  const [lastResult, setLastResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [playgroundOpen, setPlaygroundOpen] = useState(false)
  const [editorValue, setEditorValue] = useState(JSON.stringify(PRESETS.cpu, null, 2))

  const loadStats = async () => {
    try {
      const data = await fetchAlertStats()
      setStats(data)
    } catch { /* stats endpoint may be empty */ }
  }

  useEffect(() => {
    loadStats()
    const interval = setInterval(loadStats, 15000)
    return () => clearInterval(interval)
  }, [])

  const handleAnalyze = async (payload) => {
    setLoading(true)
    try {
      const result = await processAlert(payload)
      setLastResult(result)
      await loadStats()
      showToast('Análise concluída com sucesso!')
    } catch (err) {
      showToast('Falha ao processar alerta: ' + (err.message || 'Erro'), true)
    } finally {
      setLoading(false)
    }
  }

  const decision = lastResult?.analysis_result?.decision

  return (
    <>
      {/* Metric Cards */}
      <div className="metrics-row">
        <div className="metric-card">
          <span className="card-label">Total Alerts</span>
          <span className="card-value">{stats?.total ?? '--'}</span>
          <span className="card-sub">{stats ? 'Dados ao vivo' : 'Aguardando dados'}</span>
        </div>
        <div className="metric-card">
          <span className="card-label">Critical</span>
          <span className="card-value" style={{ color: 'var(--color-critical)' }}>
            {stats?.critical ?? '--'}
          </span>
          <span className="card-sub">{stats?.high ? `+ ${stats.high} high` : 'Aguardando dados'}</span>
        </div>
        <div className="metric-card">
          <span className="card-label">Resolved</span>
          <span className="card-value" style={{ color: 'var(--color-success)' }}>
            {stats?.resolved ?? '--'}
          </span>
          <span className="card-sub">{stats ? 'Eventos recuperados' : 'Aguardando dados'}</span>
        </div>
        <div className="metric-card">
          <span className="card-label">Open</span>
          <span className="card-value" style={{ color: 'var(--color-medium)' }}>
            {stats?.open ?? '--'}
          </span>
          <span className="card-sub">{stats ? 'Alertas em aberto' : 'Aguardando dados'}</span>
        </div>
      </div>

      {/* Quick Send Alerts */}
      <div className="glass-panel" style={{ marginBottom: '1rem' }}>
        <div className="panel-header">
          <span className="panel-title">⚡ Quick Alert Simulator</span>
          <button className="btn-secondary btn-sm" onClick={() => setPlaygroundOpen(!playgroundOpen)}>
            {playgroundOpen ? 'Fechar Editor' : '📝 JSON Playground'}
          </button>
        </div>
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          {Object.entries(PRESETS).map(([key, preset]) => (
            <button
              key={key}
              className="btn-primary btn-sm"
              disabled={loading}
              onClick={() => handleAnalyze(preset)}
            >
              {loading ? '⏳' : key === 'cpu' ? '🚨' : key === 'errors' ? '⚠️' : key === 'storage' ? '💾' : 'ℹ️'}
              {' '}{key.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {/* JSON Playground */}
      {playgroundOpen && (
        <div className="glass-panel" style={{ marginBottom: '1rem' }}>
          <div className="panel-header">
            <span className="panel-title">📝 Playground Console (JSON Editor)</span>
          </div>
          <textarea
            className="json-editor"
            value={editorValue}
            onChange={e => setEditorValue(e.target.value)}
            spellCheck={false}
          />
          <div style={{ marginTop: '0.75rem', display: 'flex', gap: '0.5rem' }}>
            {['cpu', 'storage', 'errors', 'backup'].map(key => (
              <button key={key} className="filter-btn" onClick={() => setEditorValue(JSON.stringify(PRESETS[key], null, 2))}>
                {key}
              </button>
            ))}
            <button
              className="btn-primary"
              disabled={loading}
              style={{ marginLeft: 'auto' }}
              onClick={() => {
                try {
                  handleAnalyze(JSON.parse(editorValue))
                } catch {
                  showToast('JSON inválido!', true)
                }
              }}
            >
              {loading ? 'Processando...' : 'Analisar Payload ⚡'}
            </button>
          </div>
        </div>
      )}

      {/* AI Result Panel */}
      <div className="two-col">
        <div className="glass-panel">
          <div className="panel-header">
            <span className="panel-title">🤖 AI Assistant</span>
            {decision && <span className={`badge badge-${decision.risk}`}>{decision.risk}</span>}
          </div>
          {lastResult ? (
            <>
              <div style={{ marginBottom: '0.75rem' }}>
                <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                  <strong>Risco {decision?.risk?.toUpperCase()}:</strong>{' '}
                  {decision?.recommended_action}
                </span>
              </div>
              <div className="section-title">Correlações</div>
              <ul style={{ paddingLeft: '1.2rem', fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                {lastResult.analysis_result.correlations.map((c, i) => (
                  <li key={i} style={{ marginBottom: '0.3rem' }}>{c}</li>
                ))}
              </ul>
            </>
          ) : (
            <div className="empty-state">
              <span className="empty-icon">💡</span>
              <span className="empty-text">Envie um alerta acima para ver a análise da IA.</span>
            </div>
          )}
        </div>

        <div className="glass-panel">
          <div className="panel-header">
            <span className="panel-title">🔀 Intelligent Routing</span>
          </div>
          {lastResult ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {['telegram', 'teams', 'pdf', 'dashboard', 'api'].map(channel => {
                const active = lastResult.active_channels.includes(channel)
                return (
                  <div key={channel} style={{
                    display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                    padding: '0.5rem 0.75rem', borderRadius: 'var(--radius-sm)',
                    background: active ? 'rgba(99, 102, 241, 0.08)' : 'transparent',
                    border: `1px solid ${active ? 'var(--border-active)' : 'var(--border-color)'}`,
                  }}>
                    <span style={{ fontSize: '0.8rem', fontWeight: 500 }}>
                      {channel === 'telegram' ? '💬' : channel === 'teams' ? '👥' : channel === 'pdf' ? '📄' : channel === 'dashboard' ? '📊' : '🔌'}
                      {' '}{channel.charAt(0).toUpperCase() + channel.slice(1)}
                    </span>
                    <span className={`badge ${active ? 'badge-success' : 'badge-muted'}`}>
                      {active ? 'Active' : 'Inactive'}
                    </span>
                  </div>
                )
              })}
            </div>
          ) : (
            <div className="empty-state">
              <span className="empty-icon">🔀</span>
              <span className="empty-text">As rotas serão ativadas após processar um alerta.</span>
            </div>
          )}
        </div>
      </div>
    </>
  )
}

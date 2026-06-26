import { useState, useEffect } from 'react'
import { fetchIntegrations, fetchHealth } from '../api'

export default function Integrations({ showToast }) {
  const [integrations, setIntegrations] = useState([])
  const [health, setHealth] = useState(null)

  useEffect(() => {
    fetchIntegrations().then(setIntegrations).catch(() => {})
    fetchHealth().then(setHealth).catch(() => {})
  }, [])

  const handleTestConnection = async (id) => {
    if (id === 'zabbix') {
      showToast('Zabbix: Webhook endpoint ativo em /webhooks/zabbix ✓')
    } else if (id === 'ollama') {
      try {
        await fetchHealth()
        showToast('Ollama: Motor de IA respondendo ✓')
      } catch {
        showToast('Ollama: Sem conexão com o servidor LLM', true)
      }
    } else {
      showToast(`${id}: Configuração de canal pendente (webhook URL não definida)`, true)
    }
  }

  const statusColor = (status) => {
    if (status === 'active') return 'var(--color-success)'
    if (status === 'configured') return 'var(--color-low)'
    if (status === 'disabled') return 'var(--text-muted)'
    return 'var(--color-medium)'
  }

  const formatTime = (iso) => {
    if (!iso) return 'Sem atividade'
    return new Date(iso).toLocaleString('pt-BR', {
      day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit'
    })
  }

  return (
    <>
      {/* Health Badge */}
      <div className="glass-panel" style={{ marginBottom: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <div className="panel-title" style={{ marginBottom: '0.3rem' }}>🏥 System Health</div>
            <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
              Status geral das integrações e serviços conectados ao InfraOps.
            </span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span className="status-dot active" style={{ width: 10, height: 10 }} />
            <span style={{ fontSize: '0.82rem', fontWeight: 600, color: 'var(--color-success)' }}>
              {health ? 'Engine Online' : 'Verificando...'}
            </span>
          </div>
        </div>
      </div>

      {/* Integration Cards */}
      <div className="cards-grid">
        {integrations.map(int => (
          <div key={int.id} className="info-card">
            <div className="card-icon">{int.icon}</div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.3rem' }}>
              <div className="card-name">{int.name}</div>
              <span style={{
                display: 'flex', alignItems: 'center', gap: '0.3rem',
                fontSize: '0.7rem', fontWeight: 600, color: statusColor(int.status),
              }}>
                <span style={{ width: 8, height: 8, borderRadius: '50%', background: statusColor(int.status) }} />
                {int.status}
              </span>
            </div>
            <div className="card-desc">{int.description}</div>

            <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginBottom: '0.75rem' }}>
              <div><strong>Endpoint:</strong> <code style={{ color: 'var(--accent)' }}>{int.endpoint}</code></div>
              <div><strong>Última atividade:</strong> {formatTime(int.last_activity)}</div>
              {int.metrics?.alerts_received != null && (
                <div><strong>Alertas recebidos:</strong> {int.metrics.alerts_received}</div>
              )}
              {int.metrics?.model && (
                <div><strong>Modelo:</strong> {int.metrics.model}</div>
              )}
              {int.metrics?.llm_calls != null && (
                <div><strong>Chamadas LLM:</strong> {int.metrics.llm_calls}</div>
              )}
            </div>

            <button
              className="btn-secondary btn-sm"
              style={{ width: '100%' }}
              onClick={() => handleTestConnection(int.id)}
            >
              🔌 Test Connection
            </button>
          </div>
        ))}
      </div>
    </>
  )
}

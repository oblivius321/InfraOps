import { useState, useEffect } from 'react'
import { fetchPolicies } from '../api'

const CHANNEL_ICONS = {
  telegram: '💬', teams: '👥', pdf: '📄', dashboard: '📊', api: '🔌'
}

export default function Policies() {
  const [policies, setPolicies] = useState([])

  useEffect(() => {
    fetchPolicies().then(setPolicies).catch(() => {})
  }, [])

  return (
    <>
      <div className="glass-panel" style={{ marginBottom: '1rem' }}>
        <div className="panel-header">
          <span className="panel-title">📋 Policy Engine — Regras de Roteamento</span>
        </div>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', lineHeight: 1.6 }}>
          As políticas abaixo determinam quais canais de notificação são acionados com base no nível de risco
          calculado pelo motor de decisão. Essas regras são avaliadas automaticamente a cada alerta processado.
        </p>
      </div>

      {policies.length === 0 ? (
        <div className="glass-panel">
          <div className="empty-state">
            <span className="empty-icon">🛡️</span>
            <span className="empty-text">Carregando políticas...</span>
          </div>
        </div>
      ) : (
        <div className="cards-grid">
          {policies.map(policy => (
            <div key={policy.id} className="info-card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                <div className="card-name">{policy.name}</div>
                <span className={`badge ${policy.enabled ? 'badge-success' : 'badge-muted'}`}>
                  {policy.enabled ? 'Ativa' : 'Inativa'}
                </span>
              </div>

              <div className="card-desc">{policy.description}</div>

              <div className="form-group" style={{ marginBottom: '0.5rem' }}>
                <label className="form-label">Condição</label>
                <code style={{
                  display: 'block', padding: '0.4rem 0.6rem', borderRadius: 'var(--radius-sm)',
                  background: 'var(--bg-main)', color: 'var(--accent)', fontSize: '0.75rem',
                  fontFamily: 'var(--font-mono)',
                }}>
                  {policy.condition}
                </code>
              </div>

              <div className="form-group" style={{ marginBottom: 0 }}>
                <label className="form-label">Canais Ativados</label>
                <div style={{ display: 'flex', gap: '0.35rem', flexWrap: 'wrap' }}>
                  {policy.channels.map(ch => (
                    <span key={ch} className="badge badge-low">
                      {CHANNEL_ICONS[ch] || '📦'} {ch}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Visual Matrix */}
      <div className="glass-panel" style={{ marginTop: '1rem' }}>
        <div className="panel-header">
          <span className="panel-title">📊 Matriz de Roteamento</span>
        </div>
        <div className="data-table-wrapper">
          <table className="data-table">
            <thead>
              <tr>
                <th>Risk Level</th>
                {Object.keys(CHANNEL_ICONS).map(ch => (
                  <th key={ch} style={{ textAlign: 'center' }}>{CHANNEL_ICONS[ch]} {ch}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {[
                { risk: 'Critical / High', channels: ['telegram', 'teams', 'pdf', 'dashboard', 'api'] },
                { risk: 'Medium', channels: ['telegram', 'dashboard', 'api'] },
                { risk: 'Low', channels: ['telegram', 'api'] },
                { risk: 'Resolved', channels: ['telegram', 'api'] },
              ].map(row => (
                <tr key={row.risk}>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{row.risk}</td>
                  {Object.keys(CHANNEL_ICONS).map(ch => (
                    <td key={ch} style={{ textAlign: 'center' }}>
                      {row.channels.includes(ch) ? (
                        <span style={{ color: 'var(--color-success)', fontWeight: 700 }}>✓</span>
                      ) : (
                        <span style={{ color: 'var(--text-muted)' }}>—</span>
                      )}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  )
}

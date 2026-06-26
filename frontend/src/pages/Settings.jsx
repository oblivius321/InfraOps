import { useState, useEffect } from 'react'
import { fetchSettings, updateSettings, fetchHealth, clearSystemData, resetSystemSettings } from '../api'

const CHANNELS = ['telegram', 'teams', 'pdf', 'dashboard', 'api']

export default function Settings({ showToast }) {
  const [settings, setSettings] = useState(null)
  const [saving, setSaving] = useState(false)
  const [health, setHealth] = useState(null)
  const [activeTab, setActiveTab] = useState('general') // general, llm, channels, system

  useEffect(() => {
    fetchSettings().then(setSettings).catch(() => {})
    fetchHealth().then(setHealth).catch(() => {})
  }, [])

  const handleChange = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }))
  }

  const handleChannelToggle = (channel) => {
    setSettings(prev => {
      const channels = prev.active_channels || []
      const newChannels = channels.includes(channel)
        ? channels.filter(c => c !== channel)
        : [...channels, channel]
      return { ...prev, active_channels: newChannels }
    })
  }

  const handleSave = async () => {
    setSaving(true)
    try {
      const result = await updateSettings(settings)
      setSettings(result)
      showToast('Configurações salvas com sucesso!')
    } catch (err) {
      showToast('Falha ao salvar configurações.', true)
    } finally {
      setSaving(false)
    }
  }

  const handleClearData = async () => {
    if (confirm('Tem certeza que deseja apagar TODOS os alertas e incidentes em memória? Esta ação não pode ser desfeita.')) {
      try {
        await clearSystemData()
        showToast('Dados limpos com sucesso!')
      } catch (err) {
        showToast('Erro ao limpar dados.', true)
      }
    }
  }

  const handleResetSettings = async () => {
    if (confirm('Tem certeza que deseja restaurar as configurações padrão de fábrica?')) {
      try {
        const response = await resetSystemSettings()
        if (response.settings) {
          setSettings(response.settings)
        }
        showToast('Configurações restauradas!')
      } catch (err) {
        showToast('Erro ao restaurar configurações.', true)
      }
    }
  }

  if (!settings) {
    return (
      <div className="glass-panel">
        <div className="empty-state">
          <span className="empty-icon">🔧</span>
          <span className="empty-text">Carregando configurações...</span>
        </div>
      </div>
    )
  }

  const tabStyle = (tabId) => ({
    display: 'flex',
    alignItems: 'center',
    gap: '0.75rem',
    padding: '0.8rem 1rem',
    border: 'none',
    borderLeft: activeTab === tabId ? '3px solid var(--primary)' : '3px solid transparent',
    background: activeTab === tabId ? 'rgba(99, 102, 241, 0.08)' : 'transparent',
    color: activeTab === tabId ? 'var(--text-primary)' : 'var(--text-muted)',
    cursor: 'pointer',
    textAlign: 'left',
    borderRadius: '0 var(--radius-md) var(--radius-md) 0',
    fontSize: '0.82rem',
    fontWeight: 600,
    transition: 'all 0.2s ease',
    width: '100%',
  })

  return (
    <div style={{ display: 'flex', gap: '2rem', alignItems: 'flex-start' }}>
      
      {/* Settings Sub-Sidebar Tabs */}
      <div style={{ 
        width: '240px', 
        display: 'flex', 
        flexDirection: 'column', 
        gap: '0.25rem', 
        flexShrink: 0,
        background: 'var(--bg-card)',
        border: '1px solid var(--border-color)',
        borderRadius: 'var(--radius-lg)',
        padding: '0.75rem 0',
      }}>
        <button style={tabStyle('general')} onClick={() => setActiveTab('general')}>
          ⚙️ Gerais & Engine
        </button>
        <button style={tabStyle('llm')} onClick={() => setActiveTab('llm')}>
          🧠 Inteligência Artificial
        </button>
        <button style={tabStyle('channels')} onClick={() => setActiveTab('channels')}>
          📡 Canais & Notificações
        </button>
        <button style={tabStyle('system')} onClick={() => setActiveTab('system')}>
          🛡️ Administração & Sistema
        </button>
      </div>

      {/* Main Settings Panel */}
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
        
        <div className="glass-panel" style={{ minHeight: '400px' }}>
          
          {/* TAB 1: GENERAL ENGINE SETTINGS */}
          {activeTab === 'general' && (
            <div>
              <div className="panel-header" style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
                <span className="panel-title" style={{ fontSize: '1rem', color: 'var(--text-primary)' }}>⚙️ Gerais & Regras da Engine</span>
              </div>

              <div className="two-col">
                <div className="form-group">
                  <label className="form-label">Janela de Deduplicação (segundos)</label>
                  <input
                    type="number"
                    className="form-input"
                    value={settings.deduplication_time_window_seconds}
                    onChange={e => handleChange('deduplication_time_window_seconds', parseInt(e.target.value) || 0)}
                  />
                  <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                    Ignora alertas idênticos do mesmo host/trigger dentro deste tempo.
                  </span>
                </div>

                <div className="form-group">
                  <label className="form-label">Janela de Correlação (segundos)</label>
                  <input
                    type="number"
                    className="form-input"
                    value={settings.correlation_time_window_seconds}
                    onChange={e => handleChange('correlation_time_window_seconds', parseInt(e.target.value) || 0)}
                  />
                  <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                    Agrupa alertas diferentes do mesmo host dentro deste tempo sob o mesmo incidente.
                  </span>
                </div>
              </div>

              <div className="form-group" style={{ marginTop: '0.75rem' }}>
                <label className="form-label">Auto-acknowledge eventos resolvidos</label>
                <div className="toggle-wrapper">
                  <input
                    type="checkbox"
                    className="toggle"
                    checked={settings.auto_acknowledge_resolved}
                    onChange={e => handleChange('auto_acknowledge_resolved', e.target.checked)}
                  />
                  <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                    Marcar automaticamente incidentes como resolvidos se o Zabbix enviar um payload "OK".
                  </span>
                </div>
              </div>

              <div className="form-group" style={{ marginTop: '1.5rem' }}>
                <label className="form-label">Token de Webhook do Zabbix</label>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <input
                    type="text"
                    className="form-input"
                    style={{ fontFamily: 'monospace', fontSize: '0.75rem', background: 'rgba(0, 0, 0, 0.2)', color: 'var(--accent)' }}
                    value={settings.zabbix_webhook_token}
                    readOnly
                  />
                  <button className="btn-secondary" onClick={() => {
                    navigator.clipboard.writeText(settings.zabbix_webhook_token);
                    showToast('Token do Zabbix copiado!');
                  }}>
                    📋 Copiar
                  </button>
                </div>
                <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'block', marginTop: '0.25rem' }}>
                  Informe este token no header <code>X-InfraOps-Token</code> ao configurar a integração no Zabbix.
                </span>
              </div>

              <div style={{ marginTop: '1.5rem' }}>
                <label className="form-label" style={{ marginBottom: '0.75rem' }}>Limites de Pontuação de Risco (Risco Determinado)</label>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
                  <div className="form-group">
                    <label className="form-label" style={{ fontSize: '0.72rem' }}>Limiar Crítico (80-100)</label>
                    <input
                      type="number"
                      className="form-input"
                      value={settings.risk_critical_threshold}
                      onChange={e => handleChange('risk_critical_threshold', parseInt(e.target.value) || 80)}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label" style={{ fontSize: '0.72rem' }}>Limiar Alto (60-79)</label>
                    <input
                      type="number"
                      className="form-input"
                      value={settings.risk_high_threshold}
                      onChange={e => handleChange('risk_high_threshold', parseInt(e.target.value) || 60)}
                    />
                  </div>
                  <div className="form-group">
                    <label className="form-label" style={{ fontSize: '0.72rem' }}>Limiar Médio (40-59)</label>
                    <input
                      type="number"
                      className="form-input"
                      value={settings.risk_medium_threshold}
                      onChange={e => handleChange('risk_medium_threshold', parseInt(e.target.value) || 40)}
                    />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 2: OLLAMA AI SETTINGS */}
          {activeTab === 'llm' && (
            <div>
              <div className="panel-header" style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
                <span className="panel-title" style={{ fontSize: '1rem', color: 'var(--text-primary)' }}>🧠 Inteligência Artificial (Ollama LLM)</span>
              </div>

              <div className="form-group">
                <label className="form-label">Habilitar IA no Pipeline</label>
                <div className="toggle-wrapper">
                  <input
                    type="checkbox"
                    className="toggle"
                    checked={settings.llm_enabled}
                    onChange={e => handleChange('llm_enabled', e.target.checked)}
                  />
                  <span style={{ fontSize: '0.78rem', color: 'var(--text-secondary)' }}>
                    {settings.llm_enabled ? 'LLM Ativa — relatórios serão estruturados e polidos' : 'LLM Inativa — fallback em texto estático'}
                  </span>
                </div>
              </div>

              <div className="two-col" style={{ marginTop: '1rem' }}>
                <div className="form-group">
                  <label className="form-label">Ollama Base URL</label>
                  <input
                    type="text"
                    className="form-input"
                    value={settings.ollama_base_url}
                    onChange={e => handleChange('ollama_base_url', e.target.value)}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Modelo de IA (Local)</label>
                  <input
                    type="text"
                    className="form-input"
                    value={settings.ollama_model}
                    onChange={e => handleChange('ollama_model', e.target.value)}
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Timeout do Modelo (segundos)</label>
                <input
                  type="number"
                  className="form-input"
                  style={{ maxWidth: '200px' }}
                  value={settings.ollama_timeout}
                  onChange={e => handleChange('ollama_timeout', parseInt(e.target.value) || 60)}
                />
              </div>

              <div className="form-group" style={{ marginTop: '1rem' }}>
                <label className="form-label">Prompt do Sistema (System Instructions)</label>
                <textarea
                  className="form-input"
                  style={{ 
                    fontFamily: 'monospace', 
                    fontSize: '0.75rem', 
                    minHeight: '120px', 
                    resize: 'vertical',
                    lineHeight: '1.5',
                  }}
                  value={settings.ollama_system_prompt}
                  onChange={e => handleChange('ollama_system_prompt', e.target.value)}
                />
                <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', display: 'block', marginTop: '0.25rem' }}>
                  Define a personalidade e comportamento da IA ao criar as descrições e ações recomendadas para os incidentes.
                </span>
              </div>
            </div>
          )}

          {/* TAB 3: CHANNELS & NOTIFICATIONS */}
          {activeTab === 'channels' && (
            <div>
              <div className="panel-header" style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
                <span className="panel-title" style={{ fontSize: '1rem', color: 'var(--text-primary)' }}>📡 Canais de Notificação & Webhooks</span>
              </div>

              <div className="form-group">
                <label className="form-label">Canais Habilitados para Envio</label>
                <div className="checkbox-group" style={{ gap: '1.25rem' }}>
                  {CHANNELS.map(ch => (
                    <label key={ch} className="checkbox-label" style={{ fontSize: '0.85rem' }}>
                      <input
                        type="checkbox"
                        checked={(settings.active_channels || []).includes(ch)}
                        onChange={() => handleChannelToggle(ch)}
                      />
                      <span>
                        {ch === 'telegram' ? '💬' : ch === 'teams' ? '👥' : ch === 'pdf' ? '📄' : ch === 'dashboard' ? '📊' : '🔌'}
                        {' '}{ch.charAt(0).toUpperCase() + ch.slice(1)}
                      </span>
                    </label>
                  ))}
                </div>
              </div>

              <div style={{ marginTop: '2rem', borderTop: '1px solid var(--border-color)', paddingTop: '1.25rem' }}>
                <span style={{ fontSize: '0.85rem', fontWeight: 600, display: 'block', marginBottom: '1rem', color: 'var(--text-primary)' }}>💬 Configurações do Telegram Bot</span>
                
                <div className="two-col">
                  <div className="form-group">
                    <label className="form-label">Token do Bot (API Token)</label>
                    <input
                      type="password"
                      className="form-input"
                      value={settings.telegram_bot_token}
                      onChange={e => handleChange('telegram_bot_token', e.target.value)}
                    />
                  </div>

                  <div className="form-group">
                    <label className="form-label">Chat ID do Canal / Grupo</label>
                    <input
                      type="text"
                      className="form-input"
                      value={settings.telegram_chat_id}
                      onChange={e => handleChange('telegram_chat_id', e.target.value)}
                    />
                  </div>
                </div>
              </div>

              <div style={{ marginTop: '1.5rem', borderTop: '1px solid var(--border-color)', paddingTop: '1.25rem' }}>
                <span style={{ fontSize: '0.85rem', fontWeight: 600, display: 'block', marginBottom: '1rem', color: 'var(--text-primary)' }}>👥 Configurações do Microsoft Teams</span>

                <div className="form-group">
                  <label className="form-label">Incoming Webhook URL</label>
                  <input
                    type="text"
                    className="form-input"
                    value={settings.teams_webhook_url}
                    onChange={e => handleChange('teams_webhook_url', e.target.value)}
                  />
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: SYSTEM & RESET CONTROLS */}
          {activeTab === 'system' && (
            <div>
              <div className="panel-header" style={{ marginBottom: '1.5rem', borderBottom: '1px solid var(--border-color)', paddingBottom: '0.5rem' }}>
                <span className="panel-title" style={{ fontSize: '1rem', color: 'var(--text-primary)' }}>🛡️ Administração & Status do Sistema</span>
              </div>

              <div className="two-col">
                <div className="form-group">
                  <label className="form-label">E-mail do Administrador</label>
                  <input
                    type="email"
                    className="form-input"
                    value={settings.admin_email}
                    onChange={e => handleChange('admin_email', e.target.value)}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Ambiente do Sistema</label>
                  <select
                    className="form-input"
                    value={settings.environment}
                    onChange={e => handleChange('environment', e.target.value)}
                    style={{ background: 'var(--bg-input)' }}
                  >
                    <option value="Desenvolvimento">💻 Desenvolvimento (Local)</option>
                    <option value="Homologação">🧪 Homologação (Staging)</option>
                    <option value="Produção">🚀 Produção (Company Server)</option>
                  </select>
                </div>
              </div>

              {/* System Metadata Details */}
              <div style={{ marginTop: '1.5rem', background: 'rgba(255, 255, 255, 0.02)', padding: '1rem', borderRadius: 'var(--radius-md)', border: '1px solid var(--border-color)' }}>
                <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-primary)', display: 'block', marginBottom: '0.75rem' }}>ℹ️ Informações de Infraestrutura</span>
                
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem', fontSize: '0.78rem' }}>
                  <div>
                    <span style={{ color: 'var(--text-muted)', display: 'block', marginBottom: '0.2rem' }}>Versão Dashboard</span>
                    <span style={{ fontWeight: 600 }}>1.0.0-Vite</span>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)', display: 'block', marginBottom: '0.2rem' }}>FastAPI Status</span>
                    <span style={{ fontWeight: 600, color: 'var(--color-success)' }}>{health?.status ? `${health.status.toUpperCase()} (${health.engine})` : 'CHECKING...'}</span>
                  </div>
                  <div>
                    <span style={{ color: 'var(--text-muted)', display: 'block', marginBottom: '0.2rem' }}>Database Type</span>
                    <span style={{ fontWeight: 600, color: 'var(--color-low)' }}>In-Memory Store</span>
                  </div>
                </div>
              </div>

              {/* Danger Zone Controls */}
              <div style={{ 
                marginTop: '2rem', 
                border: '1px solid rgba(239, 68, 68, 0.2)', 
                background: 'rgba(239, 68, 68, 0.03)',
                padding: '1.25rem', 
                borderRadius: 'var(--radius-lg)' 
              }}>
                <span style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--color-critical)', display: 'block', marginBottom: '0.5rem' }}>⚠️ Zona de Perigo</span>
                <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', display: 'block', marginBottom: '1.25rem' }}>
                  Essas ações apagam dados em memória ou modificam de forma global as configurações do motor.
                </span>

                <div style={{ display: 'flex', gap: '1rem' }}>
                  <button 
                    onClick={handleClearData} 
                    style={{
                      background: 'rgba(239, 68, 68, 0.1)',
                      border: '1px solid var(--color-critical)',
                      color: 'var(--color-critical)',
                      padding: '0.55rem 1rem',
                      borderRadius: 'var(--radius-md)',
                      fontSize: '0.78rem',
                      fontWeight: 600,
                      cursor: 'pointer',
                      transition: 'all var(--transition)',
                    }}
                    onMouseOver={e => e.target.style.background = 'rgba(239, 68, 68, 0.2)'}
                    onMouseOut={e => e.target.style.background = 'rgba(239, 68, 68, 0.1)'}
                  >
                    🗑️ Limpar Todos os Alertas & Incidentes
                  </button>

                  <button 
                    onClick={handleResetSettings} 
                    style={{
                      background: 'transparent',
                      border: '1px solid var(--border-color)',
                      color: 'var(--text-secondary)',
                      padding: '0.55rem 1rem',
                      borderRadius: 'var(--radius-md)',
                      fontSize: '0.78rem',
                      fontWeight: 500,
                      cursor: 'pointer',
                      transition: 'all var(--transition)',
                    }}
                    onMouseOver={e => { e.target.style.borderColor = 'var(--text-primary)'; e.target.style.color = 'var(--text-primary)'; }}
                    onMouseOut={e => { e.target.style.borderColor = 'var(--border-color)'; e.target.style.color = 'var(--text-secondary)'; }}
                  >
                    🔄 Restaurar Configurações Padrão
                  </button>
                </div>
              </div>
            </div>
          )}

        </div>

        {/* Global Save Button bar */}
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem' }}>
          <button className="btn-secondary" onClick={() => fetchSettings().then(setSettings)}>
            Descartar Alterações
          </button>
          <button className="btn-primary" onClick={handleSave} disabled={saving}>
            {saving ? 'Salvando...' : '💾 Salvar Configurações'}
          </button>
        </div>

      </div>
    </div>
  )
}

import { useState, useEffect, useRef } from 'react'
import { fetchAnalytics } from '../api'

const CHART_COLORS = ['#6366f1', '#06b6d4', '#22c55e', '#eab308', '#f97316', '#ef4444', '#ec4899', '#8b5cf6']

function BarChart({ data, title }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas || !data || Object.keys(data).length === 0) return

    const ctx = canvas.getContext('2d')
    const dpr = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    canvas.width = rect.width * dpr
    canvas.height = rect.height * dpr
    ctx.scale(dpr, dpr)

    const entries = Object.entries(data).slice(-12)
    const maxVal = Math.max(...entries.map(([, v]) => v), 1)
    const padding = { top: 20, right: 20, bottom: 40, left: 40 }
    const w = rect.width - padding.left - padding.right
    const h = rect.height - padding.top - padding.bottom
    const barW = Math.min(w / entries.length * 0.6, 40)
    const gap = w / entries.length

    ctx.clearRect(0, 0, rect.width, rect.height)

    // Grid lines
    ctx.strokeStyle = 'rgba(255,255,255,0.05)'
    ctx.lineWidth = 1
    for (let i = 0; i <= 4; i++) {
      const y = padding.top + (h / 4) * i
      ctx.beginPath()
      ctx.moveTo(padding.left, y)
      ctx.lineTo(rect.width - padding.right, y)
      ctx.stroke()
    }

    // Bars
    entries.forEach(([label, val], i) => {
      const barH = (val / maxVal) * h
      const x = padding.left + gap * i + (gap - barW) / 2
      const y = padding.top + h - barH

      const grad = ctx.createLinearGradient(x, y, x, y + barH)
      grad.addColorStop(0, CHART_COLORS[i % CHART_COLORS.length])
      grad.addColorStop(1, CHART_COLORS[i % CHART_COLORS.length] + '40')
      ctx.fillStyle = grad
      ctx.beginPath()
      ctx.roundRect(x, y, barW, barH, [4, 4, 0, 0])
      ctx.fill()

      // Value on top
      ctx.fillStyle = '#94a3b8'
      ctx.font = '10px Inter'
      ctx.textAlign = 'center'
      ctx.fillText(val, x + barW / 2, y - 5)

      // Label
      ctx.fillStyle = '#475569'
      ctx.font = '9px Inter'
      const shortLabel = label.length > 8 ? label.slice(-5) : label
      ctx.fillText(shortLabel, x + barW / 2, rect.height - padding.bottom + 15)
    })
  }, [data])

  return (
    <div className="glass-panel">
      <div className="panel-header">
        <span className="panel-title">{title}</span>
      </div>
      <div className="chart-container">
        <canvas ref={canvasRef} style={{ width: '100%', height: '100%' }} />
      </div>
    </div>
  )
}

function DonutChart({ data, title }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas || !data || Object.keys(data).length === 0) return

    const ctx = canvas.getContext('2d')
    const dpr = window.devicePixelRatio || 1
    const rect = canvas.getBoundingClientRect()
    canvas.width = rect.width * dpr
    canvas.height = rect.height * dpr
    ctx.scale(dpr, dpr)

    const entries = Object.entries(data)
    const total = entries.reduce((s, [, v]) => s + v, 0)
    const cx = rect.width * 0.35
    const cy = rect.height / 2
    const r = Math.min(cx, cy) - 20
    const innerR = r * 0.6

    ctx.clearRect(0, 0, rect.width, rect.height)

    let angle = -Math.PI / 2
    entries.forEach(([_label, val], i) => {
      const slice = (val / total) * Math.PI * 2
      ctx.beginPath()
      ctx.arc(cx, cy, r, angle, angle + slice)
      ctx.arc(cx, cy, innerR, angle + slice, angle, true)
      ctx.closePath()
      ctx.fillStyle = CHART_COLORS[i % CHART_COLORS.length]
      ctx.fill()
      angle += slice
    })

    // Center text
    ctx.fillStyle = '#f8fafc'
    ctx.font = 'bold 18px Inter'
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText(total, cx, cy - 6)
    ctx.fillStyle = '#64748b'
    ctx.font = '10px Inter'
    ctx.fillText('total', cx, cy + 12)

    // Legend
    const legendX = rect.width * 0.65
    let legendY = 30
    entries.forEach(([label, val], i) => {
      ctx.fillStyle = CHART_COLORS[i % CHART_COLORS.length]
      ctx.beginPath()
      ctx.arc(legendX, legendY, 5, 0, Math.PI * 2)
      ctx.fill()

      ctx.fillStyle = '#94a3b8'
      ctx.font = '11px Inter'
      ctx.textAlign = 'left'
      ctx.fillText(`${label} (${val})`, legendX + 14, legendY + 4)
      legendY += 22
    })
  }, [data])

  return (
    <div className="glass-panel">
      <div className="panel-header">
        <span className="panel-title">{title}</span>
      </div>
      <div className="chart-container">
        <canvas ref={canvasRef} style={{ width: '100%', height: '100%' }} />
      </div>
    </div>
  )
}

export default function Analytics() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetchAnalytics().then(setData).catch(() => {})
    const interval = setInterval(() => fetchAnalytics().then(setData).catch(() => {}), 15000)
    return () => clearInterval(interval)
  }, [])

  if (!data || data.total === 0) {
    return (
      <div className="glass-panel">
        <div className="empty-state">
          <span className="empty-icon">📈</span>
          <span className="empty-text">
            Nenhum dado analítico disponível. Processe alguns alertas na aba Overview para gerar as métricas e gráficos.
          </span>
        </div>
      </div>
    )
  }

  const riskData = {}
  if (data.critical) riskData['Critical'] = data.critical
  if (data.high) riskData['High'] = data.high
  if (data.medium) riskData['Medium'] = data.medium
  if (data.low) riskData['Low'] = data.low

  return (
    <>
      {/* KPIs */}
      <div className="metrics-row">
        <div className="metric-card">
          <span className="card-label">Total Alerts</span>
          <span className="card-value">{data.total}</span>
        </div>
        <div className="metric-card">
          <span className="card-label">Resolution Rate</span>
          <span className="card-value" style={{ color: 'var(--color-success)' }}>
            {data.total > 0 ? Math.round(data.resolved / data.total * 100) : 0}%
          </span>
        </div>
        <div className="metric-card">
          <span className="card-label">Open</span>
          <span className="card-value" style={{ color: 'var(--color-high)' }}>{data.open}</span>
        </div>
        <div className="metric-card">
          <span className="card-label">Categories</span>
          <span className="card-value">{Object.keys(data.categories || {}).length}</span>
        </div>
      </div>

      {/* Charts */}
      <div className="charts-grid">
        <BarChart data={data.top_hosts} title="📊 Top Hosts Afetados" />
        <DonutChart data={data.categories} title="🏷️ Distribuição por Categoria" />
        <DonutChart data={riskData} title="⚠️ Distribuição por Risco" />
        <BarChart data={data.alerts_by_hour} title="📈 Alertas por Hora" />
      </div>
    </>
  )
}

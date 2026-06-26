import './Sidebar.css'

const MENU_ITEMS = [
  { key: 'overview', icon: '📊', label: 'Overview' },
  { key: 'alerts', icon: '⚠️', label: 'Alerts' },
  { key: 'incidents', icon: '📁', label: 'Incidents' },
  { key: 'policies', icon: '🛡️', label: 'Policies' },
  { key: 'automation', icon: '⚙️', label: 'Automation' },
  { key: 'integrations', icon: '🔌', label: 'Integrations' },
  { key: 'analytics', icon: '📈', label: 'Analytics' },
  { key: 'settings', icon: '🔧', label: 'Settings' },
]

export default function Sidebar({ activePage, onNavigate }) {
  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <span className="brand-icon">🤖</span>
        <span className="brand-name">InfraOps</span>
      </div>

      <nav className="sidebar-menu">
        {MENU_ITEMS.map(item => (
          <button
            key={item.key}
            className={`menu-item ${activePage === item.key ? 'active' : ''}`}
            onClick={() => onNavigate(item.key)}
          >
            <span className="menu-icon">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="version-badge">v1.0.0</div>
      </div>
    </aside>
  )
}

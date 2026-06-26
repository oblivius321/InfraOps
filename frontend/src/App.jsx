import { useState } from 'react'
import Sidebar from './components/Sidebar'
import Overview from './pages/Overview'
import Alerts from './pages/Alerts'
import Incidents from './pages/Incidents'
import Policies from './pages/Policies'
import Automation from './pages/Automation'
import Integrations from './pages/Integrations'
import Analytics from './pages/Analytics'
import Settings from './pages/Settings'
import Toast from './components/Toast'
import './App.css'

const PAGES = {
  overview: { component: Overview, title: 'Overview' },
  alerts: { component: Alerts, title: 'Alerts' },
  incidents: { component: Incidents, title: 'Incidents' },
  policies: { component: Policies, title: 'Policies' },
  automation: { component: Automation, title: 'Automation' },
  integrations: { component: Integrations, title: 'Integrations' },
  analytics: { component: Analytics, title: 'Analytics' },
  settings: { component: Settings, title: 'Settings' },
}

export default function App() {
  const [activePage, setActivePage] = useState('overview')
  const [toast, setToast] = useState(null)

  const showToast = (message, isError = false) => {
    setToast({ message, isError })
    setTimeout(() => setToast(null), 3000)
  }

  const PageComponent = PAGES[activePage]?.component || Overview

  return (
    <div className="dashboard-layout">
      <Sidebar activePage={activePage} onNavigate={setActivePage} />
      <main className="main-content">
        <header className="top-header">
          <h1 className="page-title">{PAGES[activePage]?.title || 'Overview'}</h1>
          <div className="header-actions">
            <div className="header-status">
              <span className="status-dot active" />
              <span className="status-text">Engine Online</span>
            </div>
          </div>
        </header>
        <div className="page-content">
          <PageComponent showToast={showToast} />
        </div>
      </main>
      {toast && <Toast message={toast.message} isError={toast.isError} />}
    </div>
  )
}

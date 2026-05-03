import { Outlet, NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, FileText, Columns, BarChart3,
  Settings, Building2, Bell, Search, ChevronRight
} from 'lucide-react'
import styles from './Layout.module.css'

const NAV = [
  { to: '/dashboard',     icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/manifestacoes', icon: FileText,         label: 'Manifestações' },
  { to: '/kanban',        icon: Columns,          label: 'Kanban' },
  { to: '/relatorios',    icon: BarChart3,         label: 'Relatórios' },
  { to: '/configuracoes', icon: Settings,          label: 'Configurações' },
]

export default function Layout() {
  const location = useLocation()

  const pageTitle = NAV.find(n => location.pathname.startsWith(n.to))?.label || 'Ouvidoria'

  return (
    <div className={styles.layout}>
      {/* Sidebar */}
      <aside className={styles.sidebar}>
        <div className={styles.brand}>
          <div className={styles.brandIcon}>
            <Building2 size={20} color="#fff" />
          </div>
          <div>
            <div className={styles.brandOrg}>ANTAQ</div>
            <div className={styles.brandName}>Ouvidoria</div>
          </div>
        </div>

        <nav className={styles.nav}>
          <div className={styles.navSection}>Menu principal</div>
          {NAV.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `${styles.navItem} ${isActive ? styles.navActive : ''}`
              }
            >
              <Icon size={16} className={styles.navIcon} />
              <span>{label}</span>
              <ChevronRight size={12} className={styles.navArrow} />
            </NavLink>
          ))}
        </nav>

        <div className={styles.sidebarFooter}>
          <div className={styles.footerVersion}>v2.0 — 2026</div>
        </div>
      </aside>

      {/* Main */}
      <div className={styles.main}>
        <header className={styles.topbar}>
          <h1 className={styles.topbarTitle}>{pageTitle}</h1>

          <div className={styles.topbarSearch}>
            <Search size={14} className={styles.searchIcon} />
            <input
              type="text"
              placeholder="Buscar manifestações, protocolos..."
              className={styles.searchInput}
            />
          </div>

          <div className={styles.topbarActions}>
            <button className={styles.iconBtn} title="Notificações">
              <Bell size={16} />
              <span className={styles.notifDot} />
            </button>
            <div className={styles.avatar}>OV</div>
          </div>
        </header>

        <main className={styles.content}>
          <Outlet />
        </main>
      </div>
    </div>
  )
}

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Layout from './components/layout/Layout.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Manifestacoes from './pages/Manifestacoes.jsx'
import Kanban from './pages/Kanban.jsx'
import Detalhe from './pages/Detalhe.jsx'
import Relatorios from './pages/Relatorios.jsx'
import Configuracoes from './pages/Configuracoes.jsx'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="dashboard"      element={<Dashboard />} />
          <Route path="manifestacoes"  element={<Manifestacoes />} />
          <Route path="manifestacoes/:id" element={<Detalhe />} />
          <Route path="kanban"         element={<Kanban />} />
          <Route path="relatorios"     element={<Relatorios />} />
          <Route path="configuracoes"  element={<Configuracoes />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

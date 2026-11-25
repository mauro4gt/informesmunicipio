import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { getSession } from './services/api'
import Login from './pages/Login'
import Historial from './pages/Historial'
import InformeForm from './pages/InformeForm'
import Catalogos from './pages/Catalogos'
import Usuarios from './pages/Usuarios'

function Private({ children }) {
  return getSession()?.access_token ? children : <Navigate to="/login" replace />
}
function AdminOnly({ children }) {
  const s = getSession()
  if (!s?.access_token) return <Navigate to="/login" replace />
  return s.rol === 'Administrador' ? children : <Navigate to="/" replace />
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/" element={<Private><Historial /></Private>} />
        <Route path="/informes/nuevo" element={<Private><InformeForm /></Private>} />
        <Route path="/informes/:id/editar" element={<Private><InformeForm /></Private>} />
        <Route path="/catalogos" element={<AdminOnly><Catalogos /></AdminOnly>} />
        <Route path="/usuarios" element={<AdminOnly><Usuarios /></AdminOnly>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

import { Link, NavLink, useNavigate } from 'react-router-dom'
import { clearSession, getSession } from '../services/api'

export default function Layout({ children }) {
  const nav = useNavigate()
  const session = getSession()
  const logout = () => { clearSession(); nav('/login') }
  return (
    <>
      <nav className="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
        <div className="container-fluid">
          <Link className="navbar-brand" to="/">Informes Producción</Link>
          <button className="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navMain">
            <span className="navbar-toggler-icon"></span>
          </button>
          <div className="collapse navbar-collapse" id="navMain">
            <ul className="navbar-nav me-auto mb-2 mb-lg-0">
              <li className="nav-item"><NavLink className="nav-link" to="/">Historial</NavLink></li>
              <li className="nav-item"><NavLink className="nav-link" to="/informes/nuevo">Nuevo informe</NavLink></li>
              {session?.rol === 'Administrador' && (
                <>
                  <li className="nav-item"><NavLink className="nav-link" to="/catalogos">Catálogos</NavLink></li>
                  <li className="nav-item"><NavLink className="nav-link" to="/usuarios">Usuarios</NavLink></li>
                </>
              )}
            </ul>
            <span className="navbar-text text-light me-3 small">{session?.nombre_completo} ({session?.rol})</span>
            <button className="btn btn-outline-light btn-sm" onClick={logout}>Salir</button>
          </div>
        </div>
      </nav>
      <main className="container-fluid px-4 pb-4">{children}</main>
    </>
  )
}

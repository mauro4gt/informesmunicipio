import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api, setSession } from '../services/api'

export default function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const nav = useNavigate()

  const submit = async (e) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      const data = await api.login(username, password)
      setSession(data)
      nav('/')
    } catch (err) {
      setError(err.message || 'Error de autenticación')
    } finally { setLoading(false) }
  }

  return (
    <div className="container py-5">
      <div className="row justify-content-center">
        <div className="col-md-5">
          <div className="card shadow-sm">
            <div className="card-body p-4">
              <h1 className="h4 mb-3 text-center">Generador de Informes<br/>de Paso a Producción</h1>
              <p className="text-muted text-center small">Acceso interno - Infraestructura</p>
              {error && <div className="alert alert-danger py-2">{error}</div>}
              <form onSubmit={submit}>
                <div className="mb-3">
                  <label className="form-label">Usuario</label>
                  <input className="form-control" value={username} onChange={e=>setUsername(e.target.value)} required autoFocus />
                </div>
                <div className="mb-3">
                  <label className="form-label">Contraseña</label>
                  <input type="password" className="form-control" value={password} onChange={e=>setPassword(e.target.value)} required />
                </div>
                <button className="btn btn-primary w-100" disabled={loading}>{loading ? 'Ingresando...' : 'Ingresar'}</button>
              </form>
              <p className="text-muted text-center small mt-3 mb-0">Cada pestaña mantiene su propia sesión.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

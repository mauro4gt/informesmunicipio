import { useEffect, useState } from 'react'
import Layout from '../components/Layout'
import { api } from '../services/api'

const empty = { username:'', nombre_completo:'', rol:'Tecnico', activo:true, password:'' }
export default function Usuarios() {
  const [items, setItems] = useState([])
  const [form, setForm] = useState(empty)
  const [editing, setEditing] = useState(null)
  const [err, setErr] = useState('')
  const load = async () => { try { setItems(await api.usuarios.list()) } catch(e){ setErr(e.message) } }
  useEffect(()=>{ load() }, [])
  const submit = async (e) => {
    e.preventDefault(); setErr('')
    try {
      const payload = {...form}
      if (editing && !payload.password) delete payload.password
      editing ? await api.usuarios.update(editing, payload) : await api.usuarios.create(payload)
      setForm(empty); setEditing(null); load()
    } catch(e){ setErr(e.message) }
  }
  return (
    <Layout>
      <h2 className="h4 mb-3">Usuarios</h2>
      {err && <div className="alert alert-danger">{err}</div>}
      <div className="card mb-4"><div className="card-body">
        <form className="row g-2" onSubmit={submit}>
          <div className="col-md-2"><input className="form-control" placeholder="Usuario" value={form.username} onChange={e=>setForm({...form,username:e.target.value})} required disabled={!!editing}/></div>
          <div className="col-md-3"><input className="form-control" placeholder="Nombre completo" value={form.nombre_completo} onChange={e=>setForm({...form,nombre_completo:e.target.value})} required /></div>
          <div className="col-md-2"><select className="form-select" value={form.rol} onChange={e=>setForm({...form,rol:e.target.value})}><option>Administrador</option><option>Tecnico</option></select></div>
          <div className="col-md-2"><input className="form-control" type="password" placeholder={editing?'Nueva contraseña (opcional)':'Contraseña'} value={form.password} onChange={e=>setForm({...form,password:e.target.value})} required={!editing} minLength={6}/></div>
          <div className="col-md-1"><div className="form-check mt-2"><input className="form-check-input" type="checkbox" checked={form.activo} onChange={e=>setForm({...form,activo:e.target.checked})} id="uact"/><label className="form-check-label" htmlFor="uact">Activo</label></div></div>
          <div className="col-md-2"><button className="btn btn-primary w-100">{editing?'Actualizar':'Crear'}</button></div>
          {editing && <div className="col-12"><button type="button" className="btn btn-sm btn-secondary" onClick={()=>{setEditing(null);setForm(empty)}}>Cancelar edición</button></div>}
        </form>
      </div></div>
      <div className="card"><div className="table-responsive"><table className="table table-sm mb-0"><thead><tr><th>Usuario</th><th>Nombre</th><th>Rol</th><th>Activo</th><th></th></tr></thead><tbody>
        {items.map(u=>(<tr key={u.id}><td>{u.username}</td><td>{u.nombre_completo}</td><td>{u.rol}</td><td>{u.activo?'Sí':'No'}</td><td><button className="btn btn-sm btn-outline-primary" onClick={()=>{setEditing(u.id); setForm({username:u.username,nombre_completo:u.nombre_completo,rol:u.rol,activo:u.activo,password:''})}}>Editar</button></td></tr>))}
      </tbody></table></div></div>
    </Layout>
  )
}

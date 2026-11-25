import { useEffect, useState } from 'react'
import Layout from '../components/Layout'
import { api } from '../services/api'

function CrudTable({ title, items, columns, empty, onSave, onDelete }) {
  const [form, setForm] = useState(empty)
  const [editing, setEditing] = useState(null)
  const [err, setErr] = useState('')
  const submit = async (e) => {
    e.preventDefault(); setErr('')
    try { await onSave(form, editing); setForm(empty); setEditing(null) } catch (e) { setErr(e.message) }
  }
  return (
    <div className="card mb-4"><div className="card-header fw-semibold">{title}</div>
      <div className="card-body">
        {err && <div className="alert alert-danger py-2">{err}</div>}
        <form className="row g-2 mb-3" onSubmit={submit}>
          {columns.map(c => (
            <div className={c.col || 'col-md-4'} key={c.key}>
              {c.type === 'checkbox'
                ? <div className="form-check mt-2"><input className="form-check-input" type="checkbox" checked={!!form[c.key]} onChange={e=>setForm({...form,[c.key]:e.target.checked})} id={`${title}-${c.key}`}/><label className="form-check-label" htmlFor={`${title}-${c.key}`}>{c.label}</label></div>
                : <input className="form-control" placeholder={c.label} value={form[c.key]||''} onChange={e=>setForm({...form,[c.key]:e.target.value})} required={c.required} />}
            </div>
          ))}
          <div className="col-md-2"><button className="btn btn-primary w-100" type="submit">{editing ? 'Actualizar' : 'Agregar'}</button></div>
          {editing && <div className="col-md-2"><button type="button" className="btn btn-secondary w-100" onClick={()=>{setEditing(null);setForm(empty)}}>Cancelar</button></div>}
        </form>
        <div className="table-responsive"><table className="table table-sm table-striped align-middle mb-0"><thead><tr>{columns.map(c=><th key={c.key}>{c.label}</th>)}<th>Acciones</th></tr></thead><tbody>
          {items.map(it => (<tr key={it.id}>{columns.map(c=><td key={c.key}>{c.type==='checkbox' ? (it[c.key]?'Sí':'No') : it[c.key]}</td>)}<td>
            <button className="btn btn-sm btn-outline-primary me-1" onClick={()=>{setEditing(it.id); setForm({...empty,...it})}}>Editar</button>
            <button className="btn btn-sm btn-outline-danger" onClick={()=>onDelete(it.id)}>Eliminar</button>
          </td></tr>))}
          {items.length===0 && <tr><td colSpan={columns.length+1} className="text-center text-muted">Sin registros</td></tr>}
        </tbody></table></div>
      </div>
    </div>
  )
}

export default function Catalogos() {
  const [personas, setPersonas] = useState([])
  const [proyectos, setProyectos] = useState([])
  const [err, setErr] = useState('')
  const load = async () => {
    try { const [p, pr] = await Promise.all([api.personas.list(), api.proyectos.list()]); setPersonas(p); setProyectos(pr) }
    catch (e) { setErr(e.message) }
  }
  useEffect(()=>{ load() }, [])
  return (
    <Layout>
      <h2 className="h4 mb-3">Catálogos</h2>
      {err && <div className="alert alert-danger">{err}</div>}
      <CrudTable title="Personas" items={personas}
        columns={[{key:'nombre',label:'Nombre',required:true,col:'col-md-4'},{key:'cargo',label:'Cargo',col:'col-md-3'},{key:'activo',label:'Activo',type:'checkbox',col:'col-md-2'}]}
        empty={{nombre:'',cargo:'',activo:true}}
        onSave={async (f, id)=>{ id ? await api.personas.update(id,f) : await api.personas.create(f); load() }}
        onDelete={async (id)=>{ if(confirm('¿Eliminar persona?')){ await api.personas.remove(id); load() } }} />
      <CrudTable title="Proyectos" items={proyectos}
        columns={[{key:'nombre',label:'Nombre',required:true,col:'col-md-5'},{key:'activo',label:'Activo',type:'checkbox',col:'col-md-2'}]}
        empty={{nombre:'',activo:true}}
        onSave={async (f, id)=>{ id ? await api.proyectos.update(id,f) : await api.proyectos.create(f); load() }}
        onDelete={async (id)=>{ if(confirm('¿Eliminar proyecto?')){ await api.proyectos.remove(id); load() } }} />
    </Layout>
  )
}

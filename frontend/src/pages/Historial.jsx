import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Layout from '../components/Layout'
import { api, getToken } from '../services/api'

export default function Historial() {
  const [items, setItems] = useState([])
  const [q, setQ] = useState('')
  const [anio, setAnio] = useState('')
  const [proyecto, setProyecto] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const nav = useNavigate()

  const load = async () => {
    setLoading(true); setError('')
    try { setItems(await api.informes.list({ q, anio, proyecto })) }
    catch (e) { setError(e.message) }
    finally { setLoading(false) }
  }
  useEffect(() => { load() }, []) // eslint-disable-line

  const anular = async (id) => {
    if (!confirm('¿Anular este informe? Si era el último número del año, quedará disponible para otro informe.')) return
    try { await api.informes.anular(id); load() } catch (e) { alert(e.message) }
  }
  const duplicar = async (id) => {
    try {
      const src = await api.informes.get(id)
      nav('/informes/nuevo', {
        state: {
          duplicar: {
            ...src,
            id: undefined,
            numero: '',
            anio: undefined,
            secuencial: undefined,
            estado: undefined,
            fecha_informe: new Date().toISOString().slice(0, 10),
          },
        },
      })
    } catch (e) { alert(e.message) }
  }

  return (
    <Layout>
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h2 className="h4 mb-0">Historial de informes</h2>
        <Link className="btn btn-primary" to="/informes/nuevo">Nuevo informe</Link>
      </div>
      <div className="card mb-3"><div className="card-body">
        <form className="row g-2" onSubmit={e=>{e.preventDefault(); load()}}>
          <div className="col-md-3"><input className="form-control" placeholder="Buscar número o proyecto" value={q} onChange={e=>setQ(e.target.value)} /></div>
          <div className="col-md-2"><input className="form-control" placeholder="Año" value={anio} onChange={e=>setAnio(e.target.value)} /></div>
          <div className="col-md-3"><input className="form-control" placeholder="Proyecto" value={proyecto} onChange={e=>setProyecto(e.target.value)} /></div>
          <div className="col-md-2"><button className="btn btn-outline-secondary w-100" type="submit">Buscar</button></div>
          <div className="col-md-2"><button className="btn btn-outline-light border w-100" type="button" onClick={()=>{setQ('');setAnio('');setProyecto(''); setTimeout(load,0)}}>Limpiar</button></div>
        </form>
      </div></div>
      {error && <div className="alert alert-danger">{error}</div>}
      <div className="card"><div className="table-responsive">
        <table className="table table-sm table-hover mb-0 align-middle">
          <thead className="table-light"><tr>
            <th>Número</th><th>Proyecto</th><th>Fecha</th><th>Tipo</th><th>Resultado</th><th>Estado</th><th>Acciones</th>
          </tr></thead>
          <tbody>
            {loading && <tr><td colSpan="7" className="text-center p-3">Cargando...</td></tr>}
            {!loading && items.length===0 && <tr><td colSpan="7" className="text-center p-3 text-muted">Sin informes</td></tr>}
            {items.map(it => (
              <tr key={it.id}>
                <td className="fw-semibold">{it.numero}</td>
                <td>{it.proyecto_nombre}</td>
                <td>{it.fecha_informe}</td>
                <td>{it.tipo_intervencion}</td>
                <td><span className={`badge ${it.resultado_final.includes('NO LIBERADO') ? 'text-bg-danger':'text-bg-success'}`}>{it.resultado_final}</span></td>
                <td><span className={`badge ${it.estado==='Anulado'?'text-bg-secondary':'text-bg-primary'}`}>{it.estado}</span></td>
                <td className="text-nowrap">
                  <button className="btn btn-sm btn-outline-secondary me-1" onClick={async()=>{try{const r=await fetch(api.informes.descargarDocxUrl(it.id),{headers:{Authorization:`Bearer ${getToken()}`}}); if(!r.ok){let m='No se pudo descargar DOCX'; try{const j=await r.json(); m=j.detail||m}catch{} throw new Error(m)} const b=await r.blob(); const u=URL.createObjectURL(b); const a=document.createElement('a'); a.href=u; a.download=`${it.numero}.docx`; a.click(); URL.revokeObjectURL(u);}catch(e){alert(e.message)}}}>DOCX</button>
                  <button className="btn btn-sm btn-outline-secondary me-1" onClick={async()=>{try{const r=await fetch(api.informes.descargarPdfUrl(it.id),{headers:{Authorization:`Bearer ${getToken()}`}}); if(!r.ok){let m='No se pudo generar/descargar PDF'; try{const j=await r.json(); m=j.detail||m}catch{} throw new Error(m)} const b=await r.blob(); const u=URL.createObjectURL(b); const a=document.createElement('a'); a.href=u; a.download=`${it.numero}.pdf`; a.click(); URL.revokeObjectURL(u);}catch(e){alert(e.message)}}}>PDF</button>
                  <button className="btn btn-sm btn-outline-primary me-1" onClick={()=>nav(`/informes/${it.id}/editar`)} disabled={it.estado==='Anulado'}>Editar</button>
                  <button className="btn btn-sm btn-outline-dark me-1" onClick={()=>duplicar(it.id)}>Duplicar</button>
                  <button className="btn btn-sm btn-outline-danger" onClick={()=>anular(it.id)} disabled={it.estado==='Anulado'}>Anular</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div></div>
    </Layout>
  )
}

import { useEffect, useState } from 'react'
import { useLocation, useNavigate, useParams } from 'react-router-dom'
import Layout from '../components/Layout'
import { api } from '../services/api'

const today = () => new Date().toISOString().slice(0,10)
const emptyComp = () => ({ componente:'', descripcion:'Intranet', urls:'', observaciones:'Componente publicado en producción' })
const emptyScript = () => ({ motor_bd:'', nombre_bd:'', script_nombre:'', ruta_script:'', descripcion:'', observaciones:'Commands completed successfully' })
const emptyCompromiso = () => ({ descripcion:'', responsable:'', fecha_maxima:'' })
const FIRMANTES_SUGERIDOS = [
  { nombre:'Alex Benavides', cargo:'Administrador IT' },
  { nombre:'Alexander Altamirano', cargo:'DBA' },
  { nombre:'Andrés Paredes', cargo:'DBA' },
  { nombre:'Byron Carpio', cargo:'Administrador IT' },
  { nombre:'Cristian Jácome', cargo:'DBA' },
  { nombre:'Daniela Morán', cargo:'Administrador IT' },
  { nombre:'Guillermo Cifuentes', cargo:'Administrador IT' },
  { nombre:'Marcelo Gallardo', cargo:'Administrador IT' },
  { nombre:'Mauricio Cuadrado', cargo:'Administrador IT' },
  { nombre:'Miryan Navas', cargo:'DBA' },
  { nombre:'David Morocho', cargo:'Jefe Infraestructura' },
]
const CARGOS_FIRMANTE = ['Administrador IT','DBA','Jefe Infraestructura']
const defaultFirmantes = () => ([
  { nombre:'Byron Carpio', cargo:'Administrador IT' },
  { nombre:'David Morocho', cargo:'Jefe Infraestructura' },
])

const NUMERO_PREFIX = 'PRD-PP'
const NUMERO_EJEMPLO = `${NUMERO_PREFIX}-2026-0286`

const partesNumero = (numero) => {
  const m = String(numero || '').match(/^PRD-PP-(\d{4})-(\d{4})$/)
  return { numero_anio: m?.[1] || '', numero_secuencial: m?.[2] || '' }
}

const armarNumero = (anio, secuencial) => `${NUMERO_PREFIX}-${anio}-${String(secuencial).padStart(4, '0')}`

const numeroDelFormulario = (f) => {
  const anio = (f.numero_anio || '').trim()
  const secuencial = (f.numero_secuencial || '').trim()
  if (!/^\d{4}$/.test(anio) || !/^\d{1,4}$/.test(secuencial)) return ''
  return armarNumero(anio, secuencial)
}

const baseForm = () => ({
  numero_anio:'', numero_secuencial:'',
  tipo_intervencion:'Requerimiento', fecha_informe: today(), numero_informe_cambios:'',
  proyecto_nombre:'', proyecto_version:'', fecha_despliegue_app:'', fecha_despliegue_bd:'',
  tecnico_aseguramiento_calidad:'', tecnico_ing_soluciones:'', tecnico_infraestructura:'',
  tecnico_base_datos:'', pm_proyecto:'',
  antecedente:'', evidencia_bd_descripcion:'', incluye_aplicativo:true, incluye_base_datos:false,
  resultado_final:'LIBERADO EN PRODUCCIÓN', notas_complementarias:'',
  componentes:[emptyComp()], scripts_bd:[], compromisos:[], firmantes: defaultFirmantes(),
})

const formDesdeDuplicado = (copia) => ({
  ...baseForm(), ...copia,
  numero: '',
  numero_anio: '', numero_secuencial: '',
  anio: undefined,
  secuencial: undefined,
  estado: undefined,
  fecha_informe: copia.fecha_informe || today(),
  componentes: copia.componentes?.length ? copia.componentes : [...(copia.incluye_aplicativo ? [emptyComp()] : [])],
  scripts_bd: copia.scripts_bd || [],
  compromisos: copia.compromisos || [],
  firmantes: copia.firmantes?.length ? copia.firmantes : defaultFirmantes(),
})

function DynTable({ title, cols, rows, setRows, emptyRow }) {
  const upd = (i,k,v)=> setRows(rows.map((r,idx)=> idx===i?{...r,[k]:v}:r))
  return <div className="mb-3">
    <div className="d-flex justify-content-between align-items-center mb-1"><strong>{title}</strong><button type="button" className="btn btn-sm btn-outline-primary" onClick={()=>setRows([...rows, emptyRow()])}>Agregar fila</button></div>
    <div className="table-responsive"><table className="table table-sm table-bordered align-middle"><thead><tr>{cols.map(c=><th key={c.key}>{c.label}</th>)}<th style={{width:70}}></th></tr></thead><tbody>
      {rows.map((r,i)=>(<tr key={i}>{cols.map(c=><td key={c.key}><input className="form-control form-control-sm" value={r[c.key]||''} onChange={e=>upd(i,c.key,e.target.value)} placeholder={c.ph||''} /></td>)}<td><button type="button" className="btn btn-sm btn-outline-danger" onClick={()=>setRows(rows.filter((_,idx)=>idx!==i))}>Quitar</button></td></tr>))}
      {rows.length===0 && <tr><td colSpan={cols.length+1} className="text-muted text-center">Sin filas</td></tr>}
    </tbody></table></div>
  </div>
}

function AdjuntosImagenes({ tipo, hayInforme, pendientes, guardados, quitarPendiente, eliminarGuardado }) {
  const pendientesTipo = pendientes.filter(p => p.tipo === tipo)
  const guardadosTipo = guardados.filter(a => a.tipo === tipo)
  if (pendientesTipo.length === 0 && guardadosTipo.length === 0) return null
  return <div className="mt-2">
    {pendientesTipo.length > 0 && <>
      <div className="fw-semibold small mb-1">Imágenes pegadas pendientes de guardar:</div>
      <div className="d-flex flex-wrap gap-2 mb-2">
        {pendientesTipo.map(p => (
          <div key={p.preview} className="border rounded p-1" style={{width:140}}>
            <img src={p.preview} alt={p.name} className="img-fluid rounded mb-1" style={{maxHeight:90, objectFit:'contain'}} />
            <div className="small text-truncate" title={p.name}>{p.name}</div>
            <button type="button" className="btn btn-sm btn-outline-danger w-100 mt-1" onClick={()=>quitarPendiente(p)}>Quitar</button>
          </div>
        ))}
      </div>
    </>}
    {guardadosTipo.length > 0 && <>
      <div className="fw-semibold small mb-1">Imágenes guardadas:</div>
      <ul className="mb-0 small">
        {guardadosTipo.map(a => (
          <li key={a.id} className="mb-1">
            {a.nombre_archivo}{a.descripcion ? ` - ${a.descripcion}` : ''}
            {hayInforme && <button type="button" className="btn btn-sm btn-outline-danger ms-2 py-0" onClick={()=>eliminarGuardado(a)}>Eliminar</button>}
          </li>
        ))}
      </ul>
    </>}
  </div>
}

export default function InformeForm() {
  const { id } = useParams()
  const nav = useNavigate()
  const location = useLocation()
  const [form, setForm] = useState(() => location.state?.duplicar ? formDesdeDuplicado(location.state.duplicar) : baseForm())
  const [personas, setPersonas] = useState([])
  const [proyectos, setProyectos] = useState([])
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const [adjuntos, setAdjuntos] = useState([]) // guardados: { id, tipo, nombre_archivo, descripcion }
  const [pendingAdjuntos, setPendingAdjuntos] = useState([]) // { tipo, file, name, preview }

  const cargarAdjuntos = async (informeId) => {
    try { setAdjuntos(await api.informes.adjuntos(informeId)) } catch { /* ignore */ }
  }

  const adjuntosDe = (tipo) => adjuntos.filter(a => a.tipo === tipo)
  const pendientesDe = (tipo) => pendingAdjuntos.filter(p => p.tipo === tipo)

  useEffect(() => { Promise.all([api.personas.list(), api.proyectos.list()]).then(([p,pr])=>{ setPersonas(p.filter(x=>x.activo)); setProyectos(pr.filter(x=>x.activo)) }).catch(()=>{}) }, [])
  useEffect(() => {
    if (!id) return
    api.informes.get(id).then(d => {
      setForm({
        ...baseForm(), ...d,
        ...partesNumero(d.numero),
        fecha_informe: d.fecha_informe||'', fecha_despliegue_app: d.fecha_despliegue_app||'', fecha_despliegue_bd: d.fecha_despliegue_bd||'', fecha_para_despliegue: d.fecha_para_despliegue||'',
        componentes: d.componentes?.length?d.componentes:[...(d.incluye_aplicativo?[emptyComp()]:[])],
        scripts_bd: d.scripts_bd?.length?d.scripts_bd:[],
        compromisos: d.compromisos||[], firmantes: d.firmantes?.length?d.firmantes:defaultFirmantes(),
      })
      cargarAdjuntos(id)
    }).catch(e=>setError(e.message))
  }, [id])

  const set = (k,v)=> setForm(f=>({...f,[k]:v}))

  const subirAdjuntos = async (informeId, items) => {
    for (let i = 0; i < items.length; i++) {
      const p = items[i]
      await api.informes.subirAdjunto(informeId, {
        tipo: p.tipo,
        descripcion: p.name || 'Imagen pegada',
        orden: i + 1,
        archivo: p.file || p,
      })
    }
  }

  const onPasteImagenes = async (e, tipo) => {
    const items = Array.from(e.clipboardData?.items || [])
    const imageItems = items.filter(it => it.type.startsWith('image/'))
    if (imageItems.length === 0) return
    e.preventDefault()
    const nuevos = imageItems.map((it, idx) => {
      const blob = it.getAsFile()
      const ext = (blob?.type.split('/')[1] || 'png').replace('jpeg', 'jpg')
      const name = `captura-${tipo}-${Date.now()}-${idx + 1}.${ext}`
      const file = new File([blob], name, { type: blob.type })
      return { tipo, file, name, preview: URL.createObjectURL(file) }
    })

    if (id) {
      try {
        await subirAdjuntos(id, nuevos)
        await cargarAdjuntos(id)
      } catch (err) { setError(err.message || 'No se pudo subir la imagen pegada.') }
      finally { nuevos.forEach(p => p.preview && URL.revokeObjectURL(p.preview)) }
    } else {
      setPendingAdjuntos(prev => [...prev, ...nuevos])
    }
  }

  const removePending = (item) => {
    setPendingAdjuntos(prev => prev.filter(p => p !== item))
    if (item?.preview) URL.revokeObjectURL(item.preview)
  }

  const eliminarGuardado = async (adj) => {
    if (!id) return
    if (!confirm(`¿Eliminar la imagen "${adj.nombre_archivo}"?`)) return
    try {
      await api.informes.eliminarAdjunto(id, adj.id)
      await cargarAdjuntos(id)
    } catch (err) { setError(err.message) }
  }

  const submit = async (e) => {
    e.preventDefault(); setError(''); setSaving(true)
    try {
      const numero = numeroDelFormulario(form)
      if (!numero) {
        throw new Error(`Ingrese el año (4 dígitos) y la numeración (hasta 4 dígitos). Ejemplo: ${NUMERO_EJEMPLO}.`)
      }
      const payload = {
        ...form,
        numero,
        fecha_despliegue_app: form.fecha_despliegue_app || null,
        fecha_despliegue_bd: form.fecha_despliegue_bd || null,
        fecha_para_despliegue: form.fecha_para_despliegue || null,
        componentes: form.incluye_aplicativo ? form.componentes : [],
        scripts_bd: form.incluye_base_datos ? form.scripts_bd : [],
      }
      if (!payload.incluye_aplicativo && !payload.incluye_base_datos) throw new Error('Seleccione al menos Aplicativo o Base de Datos.')
      const saved = id ? await api.informes.update(id, payload) : await api.informes.create(payload)
      if (!id && pendingAdjuntos.length > 0) {
        await subirAdjuntos(saved.id, pendingAdjuntos)
      }
      pendingAdjuntos.forEach(p => p.preview && URL.revokeObjectURL(p.preview))
      nav('/')
      alert(`Informe ${saved.numero} guardado correctamente.`)
    } catch (err) { setError(err.message) }
    finally { setSaving(false) }
  }

  return <Layout>
    <h2 className="h4 mb-3">{id ? `Editar informe ${form.numero || numeroDelFormulario(form)}` : 'Nuevo informe de paso a producción'}</h2>
    {error && <div className="alert alert-danger">{error}</div>}
    <form onSubmit={submit}>
      <div className="card mb-3"><div className="card-header fw-semibold">Datos generales</div><div className="card-body row g-2">
        <div className="col-md-3">
          <label className="form-label">Número</label>
          <div className="input-group">
            <span className="input-group-text">PRD-PP-</span>
            <input type="text" inputMode="numeric" maxLength={4} className="form-control text-center" aria-label="Año del número" value={form.numero_anio || ''} onChange={e=>set('numero_anio', e.target.value.replace(/\D/g,''))} placeholder="2026" required />
            <span className="input-group-text">-</span>
            <input type="text" inputMode="numeric" maxLength={4} className="form-control text-center" aria-label="Numeración" value={form.numero_secuencial || ''} onChange={e=>set('numero_secuencial', e.target.value.replace(/\D/g,''))} placeholder="0286" required />
          </div>
          <small className="form-text text-muted">Prefijo fijo. Ingrese año y numeración, ej. {NUMERO_EJEMPLO}.</small>
        </div>
        <div className="col-md-3"><label className="form-label">Tipo de intervención</label><select className="form-select" value={form.tipo_intervencion} onChange={e=>set('tipo_intervencion',e.target.value)}><option>Requerimiento</option><option>Incidente</option></select></div>
        <div className="col-md-3"><label className="form-label">Fecha de informe</label><input type="date" className="form-control" value={form.fecha_informe} onChange={e=>set('fecha_informe',e.target.value)} required /></div>
        <div className="col-md-3"><label className="form-label">N° informe de cambios</label><input className="form-control" value={form.numero_informe_cambios} onChange={e=>set('numero_informe_cambios',e.target.value)} /></div>
        <div className="col-md-4"><label className="form-label">Proyecto TIC</label><input className="form-control" list="proyectos-list" value={form.proyecto_nombre} onChange={e=>set('proyecto_nombre',e.target.value)} required /><datalist id="proyectos-list">{proyectos.map(p=><option key={p.id} value={p.nombre}/>)}</datalist></div>
        <div className="col-md-2"><label className="form-label">Versión</label><input className="form-control" value={form.proyecto_version} onChange={e=>set('proyecto_version',e.target.value)} /></div>
        <div className="col-md-3"><label className="form-label">Fecha despliegue APP</label><input type="date" className="form-control" value={form.fecha_despliegue_app} onChange={e=>set('fecha_despliegue_app',e.target.value)} /></div>
        <div className="col-md-3"><label className="form-label">Fecha despliegue BD</label><input type="date" className="form-control" value={form.fecha_despliegue_bd} onChange={e=>set('fecha_despliegue_bd',e.target.value)} /></div>
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">Responsables</div><div className="card-body row g-2">
        {[
          ['tecnico_aseguramiento_calidad','Técnico Aseguramiento de Calidad', ['Técnico Aseguramiento de Calidad']],
          ['tecnico_ing_soluciones','Técnico Ing. Soluciones', ['Técnico Ing. Soluciones']],
          ['tecnico_infraestructura','Técnico Infraestructura', ['Administrador IT']],
          ['tecnico_base_datos','Técnico Base de Datos', ['DBA']],
          ['pm_proyecto','PM del Proyecto', ['PM del Proyecto']],
        ].map(([k,label,cargos])=>{
          const opts = personas.filter(p=>cargos.includes(p.cargo)).map(p=>p.nombre)
          const listId = `dl-${k}`
          return <div className="col-md-4" key={k}>
            <label className="form-label">{label}</label>
            <input className="form-control" list={listId} value={form[k]||''} onChange={e=>set(k,e.target.value)} placeholder="Nombre(s) o N/A" />
            <datalist id={listId}>{opts.map(n=><option key={n} value={n}/>)}</datalist>
          </div>
        })}
        <div className="col-12"><small className="text-muted">Puede ingresar varios nombres separados por coma. Si no aplica, escriba N/A.</small></div>
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">1. Antecedente</div><div className="card-body">
        <label className="form-label">Descripción / resumen</label>
        <textarea className="form-control" rows="4" value={form.antecedente||''} onChange={e=>set('antecedente',e.target.value)} onPaste={e=>onPasteImagenes(e,'antecedente')} placeholder="Puede escribir el resumen y pegar imágenes (Ctrl+V) desde el portapapeles." />
        <small className="text-muted d-block mt-1">Puede pegar imágenes (Ctrl+V) y quitarlas antes o después de guardar.</small>
        <AdjuntosImagenes tipo="antecedente" hayInforme={!!id} pendientes={pendingAdjuntos} guardados={adjuntos} quitarPendiente={removePending} eliminarGuardado={eliminarGuardado} />
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">Tipo de componentes</div><div className="card-body">
        <div className="form-check form-check-inline"><input className="form-check-input" type="checkbox" checked={form.incluye_aplicativo} onChange={e=>{set('incluye_aplicativo',e.target.checked); if(e.target.checked && form.componentes.length===0) set('componentes',[emptyComp()])}} id="incApp"/><label className="form-check-label" htmlFor="incApp">Aplicativo</label></div>
        <div className="form-check form-check-inline"><input className="form-check-input" type="checkbox" checked={form.incluye_base_datos} onChange={e=>{set('incluye_base_datos',e.target.checked); if(e.target.checked && form.scripts_bd.length===0) set('scripts_bd',[emptyScript()])}} id="incBd"/><label className="form-check-label" htmlFor="incBd">Base de Datos</label></div>
        {form.incluye_aplicativo && <div className="mt-3"><DynTable title="2. Componentes aplicativos" rows={form.componentes} setRows={v=>set('componentes',v)} emptyRow={emptyComp} cols={[{key:'componente',label:'Componente (software)'},{key:'descripcion',label:'Descripción',ph:'Intranet / Internet'},{key:'urls',label:'URL(s)'},{key:'observaciones',label:'Observaciones'}]} /></div>}
        {form.incluye_base_datos && <div className="mt-3"><DynTable title="3. Base de Datos - Scripts" rows={form.scripts_bd} setRows={v=>set('scripts_bd',v)} emptyRow={emptyScript} cols={[{key:'motor_bd',label:'Motor BD'},{key:'nombre_bd',label:'Nombre BD'},{key:'script_nombre',label:'Script'},{key:'ruta_script',label:'Ruta script'},{key:'descripcion',label:'Descripción'},{key:'observaciones',label:'Observaciones'}]} />
          <label className="form-label mt-3">Descripción / resumen con evidencias</label>
          <textarea className="form-control" rows="3" value={form.evidencia_bd_descripcion||''} onChange={e=>set('evidencia_bd_descripcion',e.target.value)} onPaste={e=>onPasteImagenes(e,'evidencia_bd')} placeholder="Puede escribir el resumen y pegar imágenes (Ctrl+V) desde el portapapeles." />
          <small className="text-muted d-block mt-1">Las imágenes se guardan como evidencia BD y se incluyen en el DOCX/PDF.</small>
          <AdjuntosImagenes tipo="evidencia_bd" hayInforme={!!id} pendientes={pendingAdjuntos} guardados={adjuntos} quitarPendiente={removePending} eliminarGuardado={eliminarGuardado} />
        </div>}
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">4. Resultado final</div><div className="card-body">
        <select className="form-select" value={form.resultado_final} onChange={e=>set('resultado_final',e.target.value)}>
          <option>LIBERADO EN PRODUCCIÓN</option><option>NO LIBERADO EN PRODUCCIÓN</option>
        </select>
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">5. Compromisos complementarios</div><div className="card-body">
        <DynTable title="Compromisos post-paso a producción" rows={form.compromisos} setRows={v=>set('compromisos',v)} emptyRow={emptyCompromiso} cols={[{key:'descripcion',label:'Descripción'},{key:'responsable',label:'Responsable'},{key:'fecha_maxima',label:'Fecha máxima'}]} />
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">6. Notas complementarias</div><div className="card-body">
        <textarea className="form-control" rows="3" value={form.notas_complementarias||''} onChange={e=>set('notas_complementarias',e.target.value)} placeholder="Si queda vacío, se imprimirá 'Ninguna'" />
      </div></div>

      <div className="card mb-3"><div className="card-header fw-semibold">7. Firmas de responsabilidad</div><div className="card-body">
        <div className="mb-2">
          <small className="text-muted">Sugeridos: </small>
          {FIRMANTES_SUGERIDOS.map(f => (
            <button key={f.nombre} type="button" className="btn btn-sm btn-outline-secondary me-1 mb-1" onClick={()=>{
              if (form.firmantes.some(x => x.nombre === f.nombre && x.cargo === f.cargo)) return;
              set('firmantes', [...form.firmantes, { ...f }])
            }}>{f.nombre}</button>
          ))}
        </div>
        <div className="table-responsive"><table className="table table-sm table-bordered align-middle"><thead><tr><th>Nombre</th><th>Cargo</th><th style={{width:70}}></th></tr></thead><tbody>
          {form.firmantes.map((r,i)=>(<tr key={i}>
            <td><input className="form-control form-control-sm" list="firmantes-nombres" value={r.nombre||''} onChange={e=>set('firmantes', form.firmantes.map((x,idx)=>idx===i?{...x,nombre:e.target.value}:x))} /></td>
            <td><select className="form-select form-select-sm" value={r.cargo||''} onChange={e=>set('firmantes', form.firmantes.map((x,idx)=>idx===i?{...x,cargo:e.target.value}:x))}><option value="">Seleccione...</option>{CARGOS_FIRMANTE.map(c=><option key={c} value={c}>{c}</option>)}</select></td>
            <td><button type="button" className="btn btn-sm btn-outline-danger" onClick={()=>set('firmantes', form.firmantes.filter((_,idx)=>idx!==i))}>Quitar</button></td>
          </tr>))}
          {form.firmantes.length===0 && <tr><td colSpan={3} className="text-muted text-center">Sin firmantes</td></tr>}
        </tbody></table></div>
        <datalist id="firmantes-nombres">{FIRMANTES_SUGERIDOS.map(f=><option key={f.nombre} value={f.nombre} />)}</datalist>
        <button type="button" className="btn btn-sm btn-outline-primary" onClick={()=>set('firmantes',[...form.firmantes,{nombre:'',cargo:''}])}>Agregar firmante</button>
      </div></div>

      <div className="d-flex gap-2 mb-4">
        <button className="btn btn-primary" disabled={saving}>{saving ? 'Guardando...' : (id ? 'Guardar cambios' : 'Guardar y generar número')}</button>
        <button type="button" className="btn btn-secondary" onClick={()=>nav('/')}>Cancelar</button>
      </div>
    </form>
  </Layout>
}

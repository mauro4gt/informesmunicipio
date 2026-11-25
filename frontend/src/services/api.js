const API = '/api';

// La sesión vive en sessionStorage: cada pestaña navega con su propio token.
// Así el administrador y los técnicos pueden tener varias sesiones abiertas
// al mismo tiempo sin que un inicio de sesión o un "Salir" afecte a las demás.
export function getToken() {
  return sessionStorage.getItem('token');
}

export function getSession() {
  const raw = sessionStorage.getItem('session');
  return raw ? JSON.parse(raw) : null;
}

export function setSession(data) {
  sessionStorage.setItem('token', data.access_token);
  sessionStorage.setItem('session', JSON.stringify(data));
}

export function clearSession() {
  sessionStorage.removeItem('token');
  sessionStorage.removeItem('session');
}

async function request(path, options = {}) {
  const token = getToken();
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  if (!(options.body instanceof FormData) && options.body && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  const res = await fetch(`${API}${path}`, { ...options, headers });
  if (res.status === 401) {
    clearSession();
    window.location.href = '/login';
    throw new Error('Sesión expirada');
  }
  const text = await res.text();
  let data = null;
  try { data = text ? JSON.parse(text) : null; } catch { data = text; }
  if (!res.ok) throw new Error(data?.detail || data || `Error ${res.status}`);
  return data;
}

export const api = {
  login: (username, password) => {
    const body = new URLSearchParams({ username, password });
    return request('/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body });
  },
  me: () => request('/auth/me'),
  usuarios: {
    list: () => request('/usuarios'),
    create: (p) => request('/usuarios', { method: 'POST', body: JSON.stringify(p) }),
    update: (id, p) => request(`/usuarios/${id}`, { method: 'PUT', body: JSON.stringify(p) }),
  },
  personas: {
    list: () => request('/catalogos/personas'),
    create: (p) => request('/catalogos/personas', { method: 'POST', body: JSON.stringify(p) }),
    update: (id, p) => request(`/catalogos/personas/${id}`, { method: 'PUT', body: JSON.stringify(p) }),
    remove: (id) => request(`/catalogos/personas/${id}`, { method: 'DELETE' }),
  },
  proyectos: {
    list: () => request('/catalogos/proyectos'),
    create: (p) => request('/catalogos/proyectos', { method: 'POST', body: JSON.stringify(p) }),
    update: (id, p) => request(`/catalogos/proyectos/${id}`, { method: 'PUT', body: JSON.stringify(p) }),
    remove: (id) => request(`/catalogos/proyectos/${id}`, { method: 'DELETE' }),
  },
  informes: {
    list: (params = {}) => {
      const q = new URLSearchParams(Object.entries(params).filter(([,v]) => v !== '' && v != null));
      return request(`/informes${q.toString() ? `?${q}` : ''}`);
    },
    nextNumber: (anio) => request(`/informes/next-number${anio ? `?anio=${anio}` : ''}`),
    setNextNumber: (payload) => request('/informes/set-next-number', { method: 'POST', body: JSON.stringify(payload) }),
    get: (id) => request(`/informes/${id}`),
    create: (p) => request('/informes', { method: 'POST', body: JSON.stringify(p) }),
    update: (id, p) => request(`/informes/${id}`, { method: 'PUT', body: JSON.stringify(p) }),
    anular: (id) => request(`/informes/${id}/anular`, { method: 'POST' }),
    duplicar: (id) => request(`/informes/${id}/duplicar`, { method: 'POST' }),
    generarDocx: (id) => request(`/informes/${id}/generar-docx`, { method: 'POST' }),
    descargarDocxUrl: (id) => `${API}/informes/${id}/descargar-docx`,
    generarPdf: (id) => request(`/informes/${id}/generar-pdf`, { method: 'POST' }),
    descargarPdfUrl: (id) => `${API}/informes/${id}/descargar-pdf`,
    adjuntos: (id) => request(`/informes/${id}/adjuntos`),
    eliminarAdjunto: (id, adjuntoId) => request(`/informes/${id}/adjuntos/${adjuntoId}`, { method: 'DELETE' }),
    subirAdjunto: (id, { tipo, descripcion='', orden=1, archivo }) => {
      const fd = new FormData();
      fd.append('tipo', tipo);
      fd.append('descripcion', descripcion);
      fd.append('orden', String(orden));
      fd.append('archivo', archivo);
      return request(`/informes/${id}/adjuntos`, { method: 'POST', body: fd });
    },
  },
};

const BASE = '/api'

async function req(path, opts = {}) {
  const res = await fetch(BASE + path, {
    headers: { 'Content-Type': 'application/json', ...opts.headers },
    ...opts,
  })
  if (!res.ok) {
    const err = await res.text()
    throw new Error(err || `Erro ${res.status}`)
  }
  const ct = res.headers.get('content-type') || ''
  if (ct.includes('application/json')) return res.json()
  return res.blob()
}

// ── Manifestações ────────────────────────────────────────────────────────────
export const api = {
  manifestacoes: {
    listar: (params = {}) => {
      const qs = new URLSearchParams(params).toString()
      return req(`/manifestacoes/?${qs}`)
    },
    detalhar: (id) => req(`/manifestacoes/${IdManifestacao}`),
    tramitacoes: (id) => req(`/manifestacoes/${id}/tramitacoes`),
    responder: (id, body) => req(`/manifestacoes/${id}/responder`, {
      method: 'POST', body: JSON.stringify(body),
    }),
    situacoes: () => req('/manifestacoes/situacoes'),
    tipos: () => req('/manifestacoes/tipos'),
  },

  // ── Kanban ─────────────────────────────────────────────────────────────────
  kanban: {
    colunas: () => req('/kanban/colunas'),
    mover: (body) => req('/kanban/mover', { method: 'POST', body: JSON.stringify(body) }),
    todos_estados: () => req('/kanban/estados/todos'),
    historico: (id) => req(`/kanban/historico/${id}`),
  },

  // ── Dashboard ──────────────────────────────────────────────────────────────
  dashboard: {
    kpis: (params = {}) => req(`/dashboard/kpis?${new URLSearchParams(params)}`),
    por_tipo: () => req('/dashboard/por-tipo'),
    por_status: () => req('/dashboard/por-status'),
    tendencia: (dias = 30) => req(`/dashboard/tendencia?dias=${dias}`),
    sla: () => req('/dashboard/sla-resumo'),
    top_assuntos: () => req('/dashboard/top-assuntos'),
  },

  // ── IA ─────────────────────────────────────────────────────────────────────
  ia: {
    classificar: (body) => req('/ia/classificar', { method: 'POST', body: JSON.stringify(body) }),
    resumir: (texto) => req('/ia/resumir', { method: 'POST', body: JSON.stringify({ texto }) }),
    rascunho: (body) => req('/ia/rascunho', { method: 'POST', body: JSON.stringify(body) }),
    sugerir_encaminhamento: (body) => req('/ia/sugerir-encaminhamento', {
      method: 'POST', body: JSON.stringify(body),
    }),
    provider: () => req('/ia/provider'),
  },

  // ── Relatório ──────────────────────────────────────────────────────────────
  relatorio: {
    diario: (data) => req(`/relatorio/diario${data ? `?data=${data}` : ''}`),
    mensal: (ano, mes) => req(`/relatorio/mensal?ano=${ano}&mes=${mes}`),
    resumo: () => req('/relatorio/resumo'),
  },

  // ── SEI ────────────────────────────────────────────────────────────────────
  sei: {
    processo: (protocolo) => req(`/sei/processo/${encodeURIComponent(protocolo)}`),
    andamentos: (protocolo) => req(`/sei/processo/${encodeURIComponent(protocolo)}/andamentos`),
    unidades: () => req('/sei/unidades'),
  },
}

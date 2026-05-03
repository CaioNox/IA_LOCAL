import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Search, RefreshCw, Download, SlidersHorizontal } from 'lucide-react'
import { api } from '../services/api.js'
import {
  Card, CardHeader, TipoBadge, PrioridadeBadge,
  StatusBadge, Btn, Spinner, Empty, FilterSelect, FilterInput
} from '../components/ui/UI.jsx'
import styles from './Manifestacoes.module.css'

const TIPOS = [
  { value: 'Reclamação',                label: 'Reclamação' },
  { value: 'Denúncia',                  label: 'Denúncia' },
  { value: 'Solicitação de Informação', label: 'Solicitação' },
  { value: 'Sugestão',                  label: 'Sugestão' },
  { value: 'Elogio',                    label: 'Elogio' },
]
const PRIORIDADES = [
  { value: 'Crítica', label: 'Crítica' },
  { value: 'Alta',    label: 'Alta' },
  { value: 'Média',   label: 'Média' },
  { value: 'Baixa',   label: 'Baixa' },
]
const STATUS_LIST = [
  { value: 'Recebida',                   label: 'Recebida' },
  { value: 'Em Análise',                label: 'Em Análise' },
  { value: 'Em Resposta',               label: 'Em Resposta' },
  { value: 'Aguardando Complementação', label: 'Aguardando' },
  { value: 'Respondida',                label: 'Respondida' },
  { value: 'Encerrada',                 label: 'Encerrada' },
]

function prazoClass(prazo, respondida) {
  if (respondida) return ''
  if (!prazo) return ''
  const hoje = new Date().toISOString().slice(0, 10)
  const diff  = Math.ceil((new Date(prazo) - new Date(hoje)) / 86400000)
  if (diff < 0)  return styles.prazoVencido
  if (diff <= 5) return styles.prazoAlerta
  return styles.prazoOk
}

export default function Manifestacoes() {
  const navigate = useNavigate()

  const [items,   setItems]   = useState([])
  const [total,   setTotal]   = useState(0)
  const [loading, setLoading] = useState(true)
  const [pagina,  setPagina]  = useState(1)
  const [showFilters, setShowFilters] = useState(false)

  const [filters, setFilters] = useState({
    tipo: '', prioridade: '', status: '',
    data_inicio: '', data_fim: '', busca: ''
  })

  const setFilter = (k, v) => {
    setFilters(f => ({ ...f, [k]: v }))
    setPagina(1)
  }

  const carregar = useCallback(async () => {
    setLoading(true)
    try {
      const params = { pagina, por_pagina: 25 }
      if (filters.tipo)        params.tipo        = filters.tipo
      if (filters.prioridade)  params.prioridade  = filters.prioridade
      if (filters.status)      params.status      = filters.status
      if (filters.data_inicio) params.data_inicio = filters.data_inicio
      if (filters.data_fim)    params.data_fim    = filters.data_fim
      if (filters.busca)       params.busca       = filters.busca

      const data = await api.manifestacoes.listar(params)

      const lista = Array.isArray(data) ? data : data?.resultado || data?.manifestacoes || data?.items || []
      const qtd   = data?.totalRegistros || data?.total || lista.length
      setItems(lista)
      setTotal(qtd)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }, [pagina, filters])

  useEffect(() => { carregar() }, [carregar])

  const totalPags = Math.ceil(total / 25)

  return (
    <div className={styles.page}>
      {/* Toolbar */}
      <div className={styles.toolbar}>
        <div className={styles.searchBar}>
          <Search size={14} className={styles.searchIcon} />
          <input
            type="text"
            placeholder="Buscar por protocolo, assunto..."
            value={filters.busca}
            onChange={e => setFilter('busca', e.target.value)}
            className={styles.searchInput}
          />
        </div>
        <Btn variant="outline" size="sm" onClick={() => setShowFilters(s => !s)}>
          <SlidersHorizontal size={13} /> Filtros
          {Object.values(filters).some(Boolean) && <span className={styles.filterDot} />}
        </Btn>
        <Btn variant="ghost" size="sm" onClick={carregar}>
          <RefreshCw size={13} /> Atualizar
        </Btn>
        <Btn variant="outline" size="sm">
          <Download size={13} /> Exportar
        </Btn>
        <span className={styles.count}>{total} manifestações</span>
      </div>

      {/* Filtros expandíveis */}
      {showFilters && (
        <div className={styles.filtersRow}>
          <FilterSelect
            label="Tipo"
            value={filters.tipo}
            onChange={v => setFilter('tipo', v)}
            options={TIPOS}
            placeholder="Todos os tipos"
          />
          <FilterSelect
            label="Prioridade"
            value={filters.prioridade}
            onChange={v => setFilter('prioridade', v)}
            options={PRIORIDADES}
            placeholder="Todas"
          />
          <FilterSelect
            label="Status"
            value={filters.status}
            onChange={v => setFilter('status', v)}
            options={STATUS_LIST}
            placeholder="Todos os status"
          />
          <FilterInput
            label="Data início"
            type="date"
            value={filters.data_inicio}
            onChange={v => setFilter('data_inicio', v)}
          />
          <FilterInput
            label="Data fim"
            type="date"
            value={filters.data_fim}
            onChange={v => setFilter('data_fim', v)}
          />
          <Btn variant="ghost" size="sm" onClick={() => setFilters({
            tipo:'', prioridade:'', status:'', data_inicio:'', data_fim:'', busca:''
          })}>
            Limpar filtros
          </Btn>
        </div>
      )}

      {/* Tabela */}
      <Card>
        {loading ? (
          <Spinner />
        ) : items.length === 0 ? (
          <Empty message="Nenhuma manifestação encontrada" />
        ) : (
          <div className={styles.tableWrap}>
            <table className={styles.table}>
              <thead>
                <tr>
                  <th>Protocolo</th>
                  <th>Tipo</th>
                  <th>Assunto / Órgão</th>
                  <th>Prioridade</th>
                  <th>Status</th>
                  <th>Prazo</th>
                  <th>Recebimento</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {items.map((m, i) => {
                  const protocolo  = m.NumerosProtocolo?.[0] || `#${m.IdManifestacao}`
                  const tipo       = m.TipoManifestacao?.DescTipoManifestacao || '—'
                  const assunto    = m.Assunto?.DescAssunto || m.ResumoSolicitacao?.slice(0, 60) || '—'
                  const orgao      = m.OuvidoriaDestino?.NomOuvidoria || ''
                  const prioridade = m.prioridade || 'Média'
                  const status     = m.status_kanban || m.Situacao?.DescSituacaoManifestacao || 'Recebida'
                  const prazo      = m.PrazoAtendimento || ''
                  const data       = (m.DataCadastro || '').slice(0, 10)
                  const respondida = !!m.data_resposta

                  return (
                    <tr key={m.IdManifestacao || i} className={styles.row}>
                      <td className={styles.tdProtocolo}>{protocolo}</td>
                      <td><TipoBadge tipo={tipo} /></td>
                      <td className={styles.tdAssunto}>
                        <div className={styles.assuntoText}>{assunto}</div>
                        {orgao && <div className={styles.assuntoSub}>{orgao}</div>}
                      </td>
                      <td><PrioridadeBadge prioridade={prioridade} /></td>
                      <td><StatusBadge status={status} /></td>
                      <td>
                        {prazo ? (
                          <span className={prazoClass(prazo, respondida)}>
                            {prazo.slice(0, 10)}
                          </span>
                        ) : <span className={styles.nd}>—</span>}
                      </td>
                      <td className={styles.tdData}>{data || '—'}</td>
                      <td>
                        <Btn
                          variant="outline"
                          size="sm"
                          onClick={() => navigate(`/manifestacoes/${m.IdManifestacao}`)}
                        >
                          Ver
                        </Btn>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Paginação */}
        {totalPags > 1 && (
          <div className={styles.pagination}>
            <Btn variant="ghost" size="sm" onClick={() => setPagina(p => Math.max(1, p - 1))} disabled={pagina === 1}>
              ← Anterior
            </Btn>
            <span className={styles.paginaInfo}>Página {pagina} de {totalPags}</span>
            <Btn variant="ghost" size="sm" onClick={() => setPagina(p => Math.min(totalPags, p + 1))} disabled={pagina === totalPags}>
              Próxima →
            </Btn>
          </div>
        )}
      </Card>
    </div>
  )
}
import { useState, useEffect } from 'react'
import {
  DndContext,
  DragOverlay,
  closestCorners,
  PointerSensor,
  useSensor,
  useSensors,
} from '@dnd-kit/core'
import {
  SortableContext,
  verticalListSortingStrategy,
  useSortable,
} from '@dnd-kit/sortable'
import { CSS } from '@dnd-kit/utilities'
import { api } from '../services/api.js'
import { TipoBadge, PrioridadeBadge, Spinner } from '../components/ui/UI.jsx'
import { GripVertical, AlertTriangle, Clock } from 'lucide-react'
import styles from './Kanban.module.css'

// ── KanbanCard ────────────────────────────────────────────────────────────────
function KanbanCard({ manifestacao, isDragging }) {
  const { attributes, listeners, setNodeRef, transform, transition } = useSortable({
    id: String(manifestacao.id),
  })

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.35 : 1,
  }

  const protocolo = manifestacao.numProtocolo || manifestacao.protocolo || `#${manifestacao.id}`
  const tipo      = manifestacao.tipoProcedimento?.nome || manifestacao.tipo || '—'
  const assunto   = manifestacao.assunto || manifestacao.descricao?.slice(0, 80) || '—'
  const prioridade = manifestacao.prioridade || 'Média'
  const prazo     = manifestacao.dataPrazoResposta || manifestacao.data_prazo || ''
  const hoje      = new Date().toISOString().slice(0, 10)
  const vencido   = prazo && prazo < hoje && !manifestacao.data_resposta
  const alerta    = prazo && !vencido && Math.ceil((new Date(prazo) - new Date()) / 86400000) <= 5

  return (
    <div
      ref={setNodeRef}
      style={style}
      className={`${styles.card} ${vencido ? styles.cardVencido : alerta ? styles.cardAlerta : ''}`}
    >
      <div className={styles.cardHandle} {...attributes} {...listeners}>
        <GripVertical size={12} />
      </div>

      <div className={styles.cardBody}>
        <div className={styles.cardTop}>
          <span className={styles.cardProtocolo}>{protocolo}</span>
          <TipoBadge tipo={tipo} />
        </div>

        <p className={styles.cardAssunto}>{assunto}</p>

        <div className={styles.cardFooter}>
          <PrioridadeBadge prioridade={prioridade} />
          {prazo && (
            <span className={`${styles.cardPrazo} ${vencido ? styles.prazoVencido : alerta ? styles.prazoAlerta : ''}`}>
              {vencido && <AlertTriangle size={10} />}
              {!vencido && alerta && <Clock size={10} />}
              {prazo.slice(0, 10)}
            </span>
          )}
        </div>
      </div>
    </div>
  )
}

// ── KanbanColumn ──────────────────────────────────────────────────────────────
function KanbanColumn({ coluna, items }) {
  const ids = items.map(m => String(m.id))

  return (
    <div className={styles.column}>
      <div className={styles.colHeader} style={{ '--col-color': coluna.cor }}>
        <span className={styles.colTitle}>{coluna.titulo}</span>
        <span className={styles.colCount}>{items.length}</span>
      </div>

      <SortableContext items={ids} strategy={verticalListSortingStrategy}>
        <div className={styles.colBody}>
          {items.map(m => (
            <KanbanCard key={m.id} manifestacao={m} />
          ))}
          {items.length === 0 && (
            <div className={styles.colEmpty}>Nenhuma manifestação</div>
          )}
        </div>
      </SortableContext>
    </div>
  )
}

// ── Kanban Page ───────────────────────────────────────────────────────────────
export default function Kanban() {
  const [colunas,   setColunas]   = useState([])
  const [items,     setItems]     = useState([])
  const [estados,   setEstados]   = useState({})
  const [loading,   setLoading]   = useState(true)
  const [activeId,  setActiveId]  = useState(null)

  const sensors = useSensors(useSensor(PointerSensor, {
    activationConstraint: { distance: 6 },
  }))

  useEffect(() => {
    const load = async () => {
      try {
        const [cols, dados, est] = await Promise.all([
          api.kanban.colunas(),
          api.manifestacoes.listar({ por_pagina: 100 }),
          api.kanban.todos_estados(),
        ])
        setColunas(cols.colunas || [])
        const lista = dados?.resultado || dados?.manifestacoes || dados?.items || (Array.isArray(dados) ? dados : [])
        setItems(lista)
        setEstados(est.estados || {})
      } catch (e) {
        console.error(e)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  function getStatusItem(id) {
    return estados[String(id)] || 'Recebida'
  }

  function itemsParaColuna(statusId) {
    return items.filter(m => getStatusItem(m.id) === statusId)
  }

  function findColunaPorItem(itemId) {
    return estados[String(itemId)] || 'Recebida'
  }

  async function handleDragEnd({ active, over }) {
    setActiveId(null)
    if (!over) return

    const itemId = active.id
    // over.id pode ser o id de outro item ou o id da coluna
    let novoStatus = over.id

    // Se over.id é um item, pegar a coluna desse item
    const itemOver = items.find(m => String(m.id) === String(over.id))
    if (itemOver) {
      novoStatus = getStatusItem(itemOver.id)
    }

    const statusAtual = getStatusItem(itemId)
    if (novoStatus === statusAtual) return

    // Atualizar local optimista
    setEstados(e => ({ ...e, [String(itemId)]: novoStatus }))

    try {
      await api.kanban.mover({
        manifestacao_id: Number(itemId),
        novo_status: novoStatus,
        responsavel: 'Equipe Ouvidoria',
      })
    } catch (e) {
      console.error(e)
      // Reverter
      setEstados(e => ({ ...e, [String(itemId)]: statusAtual }))
    }
  }

  if (loading) return <Spinner />

  const activeItem = items.find(m => String(m.id) === String(activeId))

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={closestCorners}
      onDragStart={({ active }) => setActiveId(active.id)}
      onDragEnd={handleDragEnd}
      onDragCancel={() => setActiveId(null)}
    >
      <div className={styles.board}>
        {colunas.map(col => (
          <KanbanColumn
            key={col.id}
            coluna={col}
            items={itemsParaColuna(col.id)}
          />
        ))}
      </div>

      <DragOverlay>
        {activeItem && (
          <div className={`${styles.card} ${styles.cardOverlay}`}>
            <div className={styles.cardBody}>
              <span className={styles.cardProtocolo}>
                {activeItem.numProtocolo || activeItem.protocolo || `#${activeItem.id}`}
              </span>
              <p className={styles.cardAssunto}>
                {activeItem.assunto || activeItem.descricao?.slice(0, 80) || '—'}
              </p>
            </div>
          </div>
        )}
      </DragOverlay>
    </DndContext>
  )
}

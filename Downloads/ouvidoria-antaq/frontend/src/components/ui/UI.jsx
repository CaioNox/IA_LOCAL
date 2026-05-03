import { Loader2 } from 'lucide-react'
import styles from './UI.module.css'

// ── Badge de tipo de manifestação ─────────────────────────────────────────────
const TIPO_MAP = {
  'Reclamação':               { cls: 'tagReclamacao',  label: 'Reclamação' },
  'Denúncia':                 { cls: 'tagDenuncia',    label: 'Denúncia' },
  'Solicitação de Informação':{ cls: 'tagSolicitacao', label: 'Solicitação' },
  'Sugestão':                 { cls: 'tagSugestao',    label: 'Sugestão' },
  'Elogio':                   { cls: 'tagElogio',      label: 'Elogio' },
  'Outro':                    { cls: 'tagOutro',       label: 'Outro' },
}

export function TipoBadge({ tipo }) {
  const info = TIPO_MAP[tipo] || { cls: 'tagOutro', label: tipo || '—' }
  return <span className={`${styles.tag} ${styles[info.cls]}`}>{info.label}</span>
}

// ── Badge de prioridade ────────────────────────────────────────────────────────
const PRIO_MAP = {
  'Crítica': { cls: 'prioCritica',  dot: '#B91C1C' },
  'Alta':    { cls: 'prioAlta',     dot: '#C2410C' },
  'Média':   { cls: 'prioMedia',    dot: '#B45309' },
  'Baixa':   { cls: 'prioBaixa',    dot: '#15803D' },
}

export function PrioridadeBadge({ prioridade }) {
  const info = PRIO_MAP[prioridade] || { cls: 'prioBaixa', dot: '#94A3B8' }
  return (
    <span className={`${styles.prio} ${styles[info.cls]}`}>
      <span className={styles.prioDot} style={{ background: info.dot }} />
      {prioridade || '—'}
    </span>
  )
}

// ── Badge de status Kanban ─────────────────────────────────────────────────────
const STATUS_MAP = {
  'Recebida':                 { cls: 'statusRecebida',   label: 'Recebida' },
  'Em Análise':               { cls: 'statusAnalise',    label: 'Em Análise' },
  'Em Resposta':              { cls: 'statusResposta',   label: 'Em Resposta' },
  'Aguardando Complementação':{ cls: 'statusAguardando', label: 'Aguardando' },
  'Respondida':               { cls: 'statusRespondida', label: 'Respondida' },
  'Encerrada':                { cls: 'statusEncerrada',  label: 'Encerrada' },
}

export function StatusBadge({ status }) {
  const info = STATUS_MAP[status] || { cls: 'statusRecebida', label: status || '—' }
  return <span className={`${styles.status} ${styles[info.cls]}`}>{info.label}</span>
}

// ── Card container ─────────────────────────────────────────────────────────────
export function Card({ children, className = '', style }) {
  return (
    <div className={`${styles.card} ${className}`} style={style}>
      {children}
    </div>
  )
}

export function CardHeader({ title, subtitle, action, icon: Icon }) {
  return (
    <div className={styles.cardHeader}>
      {Icon && <Icon size={16} color="var(--azul-mid)" />}
      <div className={styles.cardHeaderText}>
        <div className={styles.cardTitle}>{title}</div>
        {subtitle && <div className={styles.cardSubtitle}>{subtitle}</div>}
      </div>
      {action && <div className={styles.cardAction}>{action}</div>}
    </div>
  )
}

// ── Button ────────────────────────────────────────────────────────────────────
export function Btn({ variant = 'primary', size = 'md', loading, children, ...props }) {
  return (
    <button
      className={`${styles.btn} ${styles[`btn_${variant}`]} ${styles[`btn_${size}`]}`}
      disabled={loading || props.disabled}
      {...props}
    >
      {loading && <Loader2 size={14} className="animate-spin" />}
      {children}
    </button>
  )
}

// ── Spinner ───────────────────────────────────────────────────────────────────
export function Spinner({ size = 20 }) {
  return (
    <div className={styles.spinnerWrap}>
      <Loader2 size={size} className="animate-spin" style={{ color: 'var(--azul-mid)' }} />
    </div>
  )
}

// ── Empty state ────────────────────────────────────────────────────────────────
export function Empty({ message = 'Nenhum resultado encontrado', icon }) {
  return (
    <div className={styles.empty}>
      {icon && <div className={styles.emptyIcon}>{icon}</div>}
      <p>{message}</p>
    </div>
  )
}

// ── Stat Card ──────────────────────────────────────────────────────────────────
export function StatCard({ label, value, sub, color, icon: Icon, trend }) {
  return (
    <div className={styles.statCard} style={{ '--accent': color || 'var(--azul)' }}>
      <div className={styles.statTop}>
        <span className={styles.statLabel}>{label}</span>
        {Icon && (
          <div className={styles.statIconWrap}>
            <Icon size={14} />
          </div>
        )}
      </div>
      <div className={styles.statValue}>{value ?? '—'}</div>
      {sub && <div className={styles.statSub}>{sub}</div>}
      {trend !== undefined && (
        <div className={`${styles.statTrend} ${trend >= 0 ? styles.trendUp : styles.trendDown}`}>
          {trend >= 0 ? '↑' : '↓'} {Math.abs(trend)}%
        </div>
      )}
    </div>
  )
}

// ── Filtro Select ──────────────────────────────────────────────────────────────
export function FilterSelect({ label, value, onChange, options, placeholder }) {
  return (
    <div className={styles.filterGroup}>
      {label && <label className={styles.filterLabel}>{label}</label>}
      <select value={value} onChange={e => onChange(e.target.value)} className={styles.filterSelect}>
        {placeholder && <option value="">{placeholder}</option>}
        {options.map(o => (
          <option key={o.value} value={o.value}>{o.label}</option>
        ))}
      </select>
    </div>
  )
}

// ── Filtro Input ───────────────────────────────────────────────────────────────
export function FilterInput({ label, value, onChange, placeholder, type = 'text' }) {
  return (
    <div className={styles.filterGroup}>
      {label && <label className={styles.filterLabel}>{label}</label>}
      <input
        type={type}
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder}
        className={styles.filterInput}
      />
    </div>
  )
}

import { useState, useEffect } from 'react'
import {
  BarChart2, AlertTriangle, CheckCircle2, Clock,
  TrendingUp, FileText, Timer, Percent
} from 'lucide-react'
import {
  AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, ResponsiveContainer, Legend
} from 'recharts'
import { api } from '../services/api.js'
import { StatCard, Card, CardHeader, Spinner } from '../components/ui/UI.jsx'
import styles from './Dashboard.module.css'
import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'

const TIPO_CORES = {
  'Reclamação':                '#B91C1C',
  'Denúncia':                  '#C2410C',
  'Solicitação de Informação': '#2B5EA7',
  'Sugestão':                  '#15803D',
  'Elogio':                    '#7C3AED',
  'Outro':                     '#64748B',
}

const STATUS_CORES = {
  'Recebida':    '#1C3F6E',
  'Em Análise':  '#B45309',
  'Em Resposta': '#2B5EA7',
  'Aguardando':  '#C2410C',
  'Respondida':  '#15803D',
  'Encerrada':   '#475569',
}

export default function Dashboard() {
  const [kpis,      setKpis]      = useState(null)
  const [tendencia, setTendencia] = useState([])
  const [porTipo,   setPorTipo]   = useState([])
  const [porStatus, setPorStatus] = useState([])
  const [sla,       setSla]       = useState(null)
  const [loading,   setLoading]   = useState(true)

  useEffect(() => {
    const load = async () => {
      try {
        const [k, t, pt, ps, s] = await Promise.all([
          api.dashboard.kpis(),
          api.dashboard.tendencia(30),
          api.dashboard.por_tipo(),
          api.dashboard.por_status(),
          api.dashboard.sla(),
        ])
        setKpis(k)
        setTendencia(t.map(d => ({
          ...d,
          label: format(parseISO(d.data), 'dd/MM', { locale: ptBR })
        })))
        setPorTipo(Object.entries(pt).map(([nome, total]) => ({ nome, total })))
        setPorStatus(Object.entries(ps).map(([nome, total]) => ({ nome, total })))
        setSla(s)
      } catch (e) {
        console.error(e)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <Spinner />

  return (
    <div className={styles.page} >
      {/* KPI Grid */}
      <div className={styles.kpiGrid}>
        <StatCard
          label="Total de Manifestações"
          value={kpis?.total ?? 0}
          sub={`${kpis?.total_mes ?? 0} este mês`}
          color="var(--azul)"
          icon={FileText}
        />
        <StatCard
          label="Pendentes"
          value={kpis?.pendentes ?? 0}
          sub="aguardando resposta"
          color="var(--amarelo)"
          icon={Clock}
        />
        <StatCard
          label="Respondidas"
          value={kpis?.respondidas ?? 0}
          sub={`${kpis?.taxa_resposta_pct ?? 0}% do total`}
          color="var(--verde)"
          icon={CheckCircle2}
        />
        <StatCard
          label="Vencidas / Em Alerta"
          value={`${kpis?.vencidas ?? 0} / ${kpis?.em_alerta ?? 0}`}
          sub="requerem atenção imediata"
          color="var(--vermelho)"
          icon={AlertTriangle}
        />
        <StatCard
          label="Recebidas Hoje"
          value={kpis?.total_hoje ?? 0}
          sub="novas manifestações"
          color="var(--azul-mid)"
          icon={TrendingUp}
        />
        <StatCard
          label="Tempo Médio de Resposta"
          value={kpis?.tempo_medio_resposta_dias != null ? `${kpis.tempo_medio_resposta_dias}d` : '—'}
          sub="dias úteis médios"
          color="var(--cinza)"
          icon={Timer}
        />
        <StatCard
          label="Taxa de Resposta"
          value={`${kpis?.taxa_resposta_pct ?? 0}%`}
          sub="manifestações respondidas"
          color="var(--verde)"
          icon={Percent}
        />
        <StatCard
          label="SLA — Dentro do Prazo"
          value={sla ? `${sla.percentual_dentro}%` : '—'}
          sub={sla ? `${sla.fora_prazo} fora do prazo` : ''}
          color={sla?.percentual_dentro >= 80 ? 'var(--verde)' : 'var(--vermelho)'}
          icon={BarChart2}
        />
      </div>

      {/* Charts row 1 */}
      <div className={styles.chartsRow}>
        <Card className={styles.chartCard}>
          <CardHeader title="Tendência — últimos 30 dias" subtitle="Manifestações recebidas por dia" />
          <div className={styles.chartBody}>
            <ResponsiveContainer width="100%" height={200}>
              <AreaChart data={tendencia} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
                <defs>
                  <linearGradient id="grad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%"  stopColor="var(--azul-mid)" stopOpacity={0.2} />
                    <stop offset="95%" stopColor="var(--azul-mid)" stopOpacity={0.01} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="label" tick={{ fontSize: 10, fill: 'var(--text-muted)' }} interval={4} />
                <YAxis tick={{ fontSize: 10, fill: 'var(--text-muted)' }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{ fontSize: 12, borderRadius: 8, border: '1px solid var(--border)' }}
                  labelStyle={{ fontWeight: 600 }}
                />
                <Area
                  type="monotone"
                  dataKey="total"
                  stroke="var(--azul-mid)"
                  strokeWidth={2}
                  fill="url(#grad)"
                  dot={false}
                  activeDot={{ r: 4 }}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card className={styles.chartCard}>
          <CardHeader title="Por Tipo de Manifestação" subtitle="Distribuição atual" />
          <div className={styles.chartBody}>
            <ResponsiveContainer width="100%" height={200}>
              <PieChart>
                <Pie
                  data={porTipo}
                  dataKey="total"
                  nameKey="nome"
                  cx="50%"
                  cy="50%"
                  outerRadius={75}
                  innerRadius={40}
                  paddingAngle={2}
                >
                  {porTipo.map((entry) => (
                    <Cell key={entry.nome} fill={TIPO_CORES[entry.nome] || '#94A3B8'} />
                  ))}
                </Pie>
                <Tooltip formatter={(v, n) => [v, n]} contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                <Legend
                  formatter={(v) => <span style={{ fontSize: 11, color: 'var(--text-sec)' }}>{v}</span>}
                  iconType="circle"
                  iconSize={8}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {/* Charts row 2 */}
      <div className={styles.chartsRow}>
        <Card className={styles.chartCardWide}>
          <CardHeader title="Por Status Kanban" subtitle="Quantidade em cada etapa do fluxo" />
          <div className={styles.chartBody}>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={porStatus} margin={{ top: 8, right: 8, bottom: 0, left: -20 }}>
                <XAxis dataKey="nome" tick={{ fontSize: 10, fill: 'var(--text-muted)' }} />
                <YAxis tick={{ fontSize: 10, fill: 'var(--text-muted)' }} allowDecimals={false} />
                <Tooltip contentStyle={{ fontSize: 12, borderRadius: 8 }} />
                <Bar dataKey="total" radius={[4, 4, 0, 0]}>
                  {porStatus.map((entry) => (
                    <Cell key={entry.nome} fill={STATUS_CORES[entry.nome] || '#94A3B8'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        {sla && (
          <Card className={styles.slaCard}>
            <CardHeader title="SLA Geral" subtitle="Conformidade com prazos de resposta" />
            <div className={styles.slaBody}>
              <div className={styles.slaMeter}>
                <div
                  className={styles.slaFill}
                  style={{
                    width: `${sla.percentual_dentro}%`,
                    background: sla.percentual_dentro >= 80 ? 'var(--verde)' : 'var(--vermelho)',
                  }}
                />
              </div>
              <div className={styles.slaPct}>{sla.percentual_dentro}%</div>
              <div className={styles.slaLegend}>
                <div className={styles.slaItem}>
                  <span className={styles.slaDot} style={{ background: 'var(--verde)' }} />
                  <span>{sla.dentro_prazo} dentro do prazo</span>
                </div>
                <div className={styles.slaItem}>
                  <span className={styles.slaDot} style={{ background: 'var(--vermelho)' }} />
                  <span>{sla.fora_prazo} fora do prazo</span>
                </div>
                {sla.sem_prazo > 0 && (
                  <div className={styles.slaItem}>
                    <span className={styles.slaDot} style={{ background: 'var(--text-muted)' }} />
                    <span>{sla.sem_prazo} sem prazo definido</span>
                  </div>
                )}
              </div>
            </div>
          </Card>
        )}
      </div>
    </div>
  )
}

import { useState, useEffect } from 'react'
import { Download, FileSpreadsheet, Calendar, BarChart2 } from 'lucide-react'
import { api } from '../services/api.js'
import { Card, CardHeader, Btn, StatCard } from '../components/ui/UI.jsx'
import styles from './Relatorios.module.css'

export default function Relatorios() {
  const [resumo,   setResumo]   = useState(null)
  const [loading,  setLoading]  = useState(false)
  const [dataDiario, setDataDiario] = useState(new Date().toISOString().slice(0, 10))
  const [mes, setMes]       = useState(new Date().getMonth() + 1)
  const [ano, setAno]       = useState(new Date().getFullYear())

  useEffect(() => {
    api.relatorio.resumo().then(setResumo).catch(console.error)
  }, [])

  async function baixarDiario() {
    setLoading(true)
    try {
      const blob = await api.relatorio.diario(dataDiario)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `relatorio_diario_${dataDiario}.xlsx`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) { alert('Erro ao gerar relatório: ' + e.message) }
    finally { setLoading(false) }
  }

  async function baixarMensal() {
    setLoading(true)
    try {
      const blob = await api.relatorio.mensal(ano, mes)
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `relatorio_mensal_${ano}-${String(mes).padStart(2,'0')}.xlsx`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) { alert('Erro ao gerar relatório: ' + e.message) }
    finally { setLoading(false) }
  }

  const meses = [
    'Janeiro','Fevereiro','Março','Abril','Maio','Junho',
    'Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'
  ]
  const anos = Array.from({ length: 5 }, (_, i) => new Date().getFullYear() - i)

  return (
    <div className={styles.page}>
      {/* Resumo */}
      {resumo && (
        <div className={styles.kpiGrid}>
          <StatCard label="Total Geral"    value={resumo.total_geral}  color="var(--azul)"    icon={BarChart2} />
          <StatCard label="Respondidas"    value={resumo.respondidas}  color="var(--verde)"   icon={BarChart2} />
          <StatCard label="Pendentes"      value={resumo.pendentes}    color="var(--amarelo)" icon={BarChart2} />
          <StatCard label="Recebidas Hoje" value={resumo.total_hoje}   color="var(--azul-mid)"icon={BarChart2} />
        </div>
      )}

      <div className={styles.cardsRow}>
        {/* Relatório Diário */}
        <Card>
          <CardHeader title="Relatório Diário" icon={Calendar}
            subtitle="Exporta manifestações de uma data específica"
          />
          <div className={styles.cardBody}>
            <div className={styles.field}>
              <label className={styles.label}>Data</label>
              <input
                type="date"
                value={dataDiario}
                onChange={e => setDataDiario(e.target.value)}
                className={styles.input}
              />
            </div>
            <Btn variant="primary" onClick={baixarDiario} loading={loading}>
              <Download size={14} /> <FileSpreadsheet size={14} />
              Baixar Excel Diário
            </Btn>
          </div>
        </Card>

        {/* Relatório Mensal */}
        <Card>
          <CardHeader title="Relatório Mensal" icon={Calendar}
            subtitle="Exporta manifestações de um mês inteiro"
          />
          <div className={styles.cardBody}>
            <div className={styles.fieldRow}>
              <div className={styles.field}>
                <label className={styles.label}>Mês</label>
                <select value={mes} onChange={e => setMes(Number(e.target.value))} className={styles.input}>
                  {meses.map((m, i) => (
                    <option key={i + 1} value={i + 1}>{m}</option>
                  ))}
                </select>
              </div>
              <div className={styles.field}>
                <label className={styles.label}>Ano</label>
                <select value={ano} onChange={e => setAno(Number(e.target.value))} className={styles.input}>
                  {anos.map(a => <option key={a} value={a}>{a}</option>)}
                </select>
              </div>
            </div>
            <Btn variant="primary" onClick={baixarMensal} loading={loading}>
              <Download size={14} /> <FileSpreadsheet size={14} />
              Baixar Excel Mensal
            </Btn>
          </div>
        </Card>
      </div>

      <Card>
        <CardHeader title="Sobre os Relatórios" icon={FileSpreadsheet} />
        <div className={styles.info}>
          <p>Os relatórios são gerados em formato <strong>Excel (.xlsx)</strong> com formatação profissional no padrão ANTAQ.</p>
          <p>Colunas incluídas: Protocolo, Tipo, Órgão Origem, Datas (recebimento, prazo, resposta), Responsável, Situação, Unidade Atual, Nº SEI e Observações.</p>
          <p>Os dados são provenientes do registro interno de tramitações. Configure o <code>.env</code> com as credenciais da API fala.br para sincronizar automaticamente.</p>
        </div>
      </Card>
    </div>
  )
}

import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  ArrowLeft, Bot, Send, FileText, Clock,
  CheckCircle2, ExternalLink, Loader2
} from 'lucide-react'
import { api } from '../services/api.js'
import {
  Card, CardHeader, TipoBadge, PrioridadeBadge,
  StatusBadge, Btn, Spinner
} from '../components/ui/UI.jsx'
import styles from './Detalhe.module.css'

export default function Detalhe() {
  const { id } = useParams()
  const navigate = useNavigate()

  const [manifestacao, setManifestacao] = useState(null)
  const [tramitacoes,  setTramitacoes]  = useState(null)
  const [loading,      setLoading]      = useState(true)

  const [rascunho,     setRascunho]     = useState('')
  const [loadingIA,    setLoadingIA]    = useState(false)
  const [iaStatus,     setIaStatus]     = useState(null) // 'ok' | 'error'
  const [resumoIA,     setResumoIA]     = useState('')
  const [classificacao, setClassificacao] = useState(null)
  const [enviando,     setEnviando]     = useState(false)

  useEffect(() => {
    const load = async () => {
      try {
        if (!id) {
          console.error('ID não fornecido!')
          setLoading(false)
          return
        }
        const [m, t] = await Promise.all([
          api.manifestacoes.detalhar(id),
          api.manifestacoes.tramitacoes(id),
        ])
        setManifestacao(m)
        setTramitacoes(t)
      } catch (e) {
        console.error(e)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [id])

  async function gerarRascunho() {
    if (!manifestacao) return
    setLoadingIA(true)
    setIaStatus(null)
    try {
      const texto = manifestacao.descricao || manifestacao.textoManifestation || ''
      const tipo  = manifestacao.tipoProcedimento?.nome || manifestacao.tipo || ''

      const [r, cl] = await Promise.all([
        api.ia.rascunho({
          tipo_manifestacao:  tipo,
          texto_manifestacao: texto,
          protocolo:          manifestacao.numProtocolo || manifestacao.protocolo,
          orgao_origem:       manifestacao.ouvidoria?.nome || manifestacao.orgao_origem,
          data_cadastro:      (manifestacao.dataCadastro || '').slice(0, 10),
        }),
        api.ia.classificar({ texto, protocolo: String(id) }),
      ])

      setRascunho(r.rascunho)
      setClassificacao(cl)
      setIaStatus('ok')
    } catch (e) {
      setIaStatus('error')
      console.error(e)
    } finally {
      setLoadingIA(false)
    }
  }

  async function gerarResumo() {
    const texto = manifestacao?.descricao || manifestacao?.textoManifestation || ''
    if (!texto) return
    try {
      const r = await api.ia.resumir(texto)
      setResumoIA(r.resumo)
    } catch (e) {
      console.error(e)
    }
  }

  async function enviarResposta() {
    if (!rascunho.trim()) return
    setEnviando(true)
    try {
      await api.manifestacoes.responder(id, {
        texto: rascunho,
        protocolo: manifestacao?.numProtocolo || manifestacao?.protocolo,
        tipo_manifestacao: manifestacao?.tipoProcedimento?.nome || manifestacao?.tipo,
        orgao_origem: manifestacao?.ouvidoria?.nome || manifestacao?.orgao_origem,
        data_recebimento: (manifestacao?.dataCadastro || '').slice(0, 10),
        data_prazo: (manifestacao?.dataPrazoResposta || '').slice(0, 10),
        demanda_resolvida: true,
      })
      await api.kanban.mover({
        manifestacao_id: Number(id),
        novo_status: 'Respondida',
      })
      navigate('/manifestacoes')
    } catch (e) {
      alert('Erro ao enviar resposta: ' + e.message)
    } finally {
      setEnviando(false)
    }
  }

  if (loading) return <Spinner />
  if (!manifestacao) return <div className={styles.erro}>Manifestação não encontrada.</div>

    const protocolo = manifestacao.NumerosProtocolo?.[0] || `#${id}`
    const tipo      = manifestacao.TipoManifestacao?.DescTipoManifestacao || '—'
    const orgao     = manifestacao.OuvidoriaDestino?.NomOuvidoria || '—'
    const prazo     = (manifestacao.PrazoAtendimento || '—').slice(0, 10)
    const cadastro  = (manifestacao.DataCadastro || '—').slice(0, 10)
    const situacao  = manifestacao.status_kanban || manifestacao.Situacao?.DescSituacaoManifestacao || 'Recebida'
    const texto     = manifestacao.Teor?.DescricaoAtosOuFatos || manifestacao.ResumoSolicitacao || '(sem texto)'
  return (
    <div className={styles.page}>
      {/* Header */}
      <div className={styles.pageHeader}>
        <Btn variant="ghost" size="sm" onClick={() => navigate('/manifestacoes')}>
          <ArrowLeft size={14} /> Voltar
        </Btn>
        <h2 className={styles.pageTitle}>
          <span className={styles.pageTitleProto}>{protocolo}</span>
        </h2>
        <div className={styles.headerBadges}>
          <TipoBadge tipo={tipo} />
          <StatusBadge status={situacao} />
        </div>
      </div>

      <div className={styles.grid}>
        {/* Coluna esquerda */}
        <div className={styles.colLeft}>
          {/* Metadados */}
          <Card>
            <CardHeader title="Informações da Manifestação" icon={FileText} />
            <div className={styles.metaGrid}>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Protocolo</span>
                <span className={styles.metaValue} style={{ fontFamily: 'var(--font-mono)' }}>{protocolo}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Órgão de Origem</span>
                <span className={styles.metaValue}>{orgao}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Data de Cadastro</span>
                <span className={styles.metaValue}>{cadastro}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Prazo de Resposta</span>
                <span className={`${styles.metaValue} ${prazo < new Date().toISOString().slice(0,10) ? styles.vencido : ''}`}>{prazo}</span>
              </div>
              {manifestacao.municipio && (
                <div className={styles.metaItem}>
                  <span className={styles.metaLabel}>Município</span>
                  <span className={styles.metaValue}>{manifestacao.municipio} — {manifestacao.uf}</span>
                </div>
              )}
              {manifestacao.numero_sei && (
                <div className={styles.metaItem}>
                  <span className={styles.metaLabel}>Processo SEI</span>
                  <span className={styles.metaValue} style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
                    {manifestacao.numero_sei}
                    <ExternalLink size={11} />
                  </span>
                </div>
              )}
            </div>
          </Card>

          {/* Texto */}
          <Card>
            <CardHeader title="Texto da Manifestação" />
            <div className={styles.textoBox}>{texto}</div>
          </Card>

          {/* IA — Classificação */}
          {classificacao && (
            <Card>
              <CardHeader title="Classificação pela IA" icon={Bot}
                subtitle={`Confiança: ${Math.round(classificacao.confianca * 100)}%`}
              />
              <div className={styles.iaClassGrid}>
                <div className={styles.metaItem}>
                  <span className={styles.metaLabel}>Categoria</span>
                  <span className={styles.metaValue}>{classificacao.categoria}</span>
                </div>
                <div className={styles.metaItem}>
                  <span className={styles.metaLabel}>Prioridade sugerida</span>
                  <PrioridadeBadge prioridade={classificacao.prioridade} />
                </div>
                <div className={styles.metaItem} style={{ gridColumn: '1/-1' }}>
                  <span className={styles.metaLabel}>Resumo automático</span>
                  <span className={styles.metaValue}>{classificacao.resumo}</span>
                </div>
                {classificacao.palavras_chave?.length > 0 && (
                  <div className={styles.metaItem} style={{ gridColumn: '1/-1' }}>
                    <span className={styles.metaLabel}>Palavras-chave</span>
                    <div className={styles.tags}>
                      {classificacao.palavras_chave.map(p => (
                        <span key={p} className={styles.kwTag}>{p}</span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </Card>
          )}

          {/* Tramitações */}
          {tramitacoes?.encaminhamentos?.length > 0 && (
            <Card>
              <CardHeader title="Histórico de Tramitações" icon={Clock} />
              <div className={styles.timeline}>
                {tramitacoes.encaminhamentos.map((enc, i) => (
                  <div key={i} className={styles.timelineItem}>
                    <div className={styles.timelineDot} />
                    <div className={styles.timelineContent}>
                      <div className={styles.timelineOrg}>{enc.unidade?.descricao || enc.unidadeDestino?.nome || '—'}</div>
                      <div className={styles.timelineDate}>{(enc.dataHora || enc.data || '').slice(0, 10)}</div>
                      {enc.observacao && <div className={styles.timelineObs}>{enc.observacao}</div>}
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>

        {/* Coluna direita — Resposta IA */}
        <div className={styles.colRight}>
          <Card className={styles.respostaCard}>
            <CardHeader
              title="Resposta com IA"
              icon={Bot}
              subtitle="Gemini · OpenAI · Claude"
              action={
                <Btn variant="primary" size="sm" onClick={gerarRascunho} loading={loadingIA}>
                  <Bot size={13} /> Gerar rascunho
                </Btn>
              }
            />

            <div className={styles.respostaBody}>
              {iaStatus === 'error' && (
                <div className={styles.iaError}>
                  Erro ao gerar rascunho. Verifique se as chaves de IA estão configuradas no .env.
                </div>
              )}

              {loadingIA && (
                <div className={styles.iaLoading}>
                  <Loader2 size={20} className="animate-spin" style={{ color: 'var(--azul-mid)' }} />
                  <span>Gerando rascunho com IA...</span>
                </div>
              )}

              <textarea
                className={styles.respostaTextarea}
                value={rascunho}
                onChange={e => setRascunho(e.target.value)}
                placeholder="O rascunho de resposta gerado pela IA aparecerá aqui. Você pode editar antes de enviar."
                rows={18}
              />

              <div className={styles.respostaActions}>
                <Btn
                  variant="success"
                  size="md"
                  onClick={enviarResposta}
                  loading={enviando}
                  disabled={!rascunho.trim()}
                >
                  <Send size={14} /> Aprovar e Enviar
                </Btn>
                <Btn variant="outline" size="md" onClick={() => setRascunho('')}>
                  Limpar
                </Btn>
              </div>

              {iaStatus === 'ok' && (
                <div className={styles.iaOk}>
                  <CheckCircle2 size={13} /> Rascunho gerado pela IA. Revise antes de enviar.
                </div>
              )}
            </div>
          </Card>
        </div>
      </div>
    </div>
  )
}

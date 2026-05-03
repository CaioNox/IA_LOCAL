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

  const [manifestacao,  setManifestacao]  = useState(null)
  const [tramitacoes,   setTramitacoes]   = useState(null)
  const [loading,       setLoading]       = useState(true)
  const [erro,          setErro]          = useState(null)

  const [rascunho,      setRascunho]      = useState('')
  const [loadingIA,     setLoadingIA]     = useState(false)
  const [iaStatus,      setIaStatus]      = useState(null)
  const [classificacao, setClassificacao] = useState(null)
  const [enviando,      setEnviando]      = useState(false)

  useEffect(() => {
    if (!id || id === 'undefined') {
      setErro('ID inválido.')
      setLoading(false)
      return
    }

    const load = async () => {
      setLoading(true)
      setErro(null)
      try {
        // Busca detalhe e tramitações em paralelo
        const [m, t] = await Promise.all([
          api.manifestacoes.detalhar(id),
          api.manifestacoes.tramitacoes(id),
        ])
        setManifestacao(m)
        setTramitacoes(t)
      } catch (e) {
        console.error('Erro ao carregar manifestação:', e)
        setErro(e.message || 'Erro ao carregar manifestação.')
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
      const texto = manifestacao.Teor?.DescricaoAtosOuFatos || manifestacao.ResumoSolicitacao || ''
      const tipo  = manifestacao.TipoManifestacao?.DescTipoManifestacao || ''

      const [r, cl] = await Promise.all([
        api.ia.rascunho({
          tipo_manifestacao:  tipo,
          texto_manifestacao: texto,
          protocolo:          manifestacao.NumerosProtocolo?.[0] || String(id),
          orgao_origem:       manifestacao.OuvidoriaDestino?.NomOuvidoria || '',
          data_cadastro:      manifestacao.DataCadastro || '',
        }),
        api.ia.classificar({ texto, protocolo: String(id) }),
      ])

      setRascunho(r.rascunho)
      setClassificacao(cl)
      setIaStatus('ok')
    } catch (e) {
      setIaStatus('error')
      console.error('Erro IA:', e)
    } finally {
      setLoadingIA(false)
    }
  }

  async function enviarResposta() {
    if (!rascunho.trim()) return
    setEnviando(true)
    try {
      await api.manifestacoes.responder(id, {
        texto:             rascunho,
        protocolo:         manifestacao?.NumerosProtocolo?.[0] || String(id),
        tipo_manifestacao: manifestacao?.TipoManifestacao?.DescTipoManifestacao || '',
        orgao_origem:      manifestacao?.OuvidoriaDestino?.NomOuvidoria || '',
        data_recebimento:  manifestacao?.DataCadastro || '',
        data_prazo:        manifestacao?.PrazoAtendimento || '',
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
  if (erro)    return <div className={styles.erro}>{erro}</div>
  if (!manifestacao) return <div className={styles.erro}>Manifestação não encontrada.</div>

  const protocolo = manifestacao.NumerosProtocolo?.[0] || `#${id}`
  const tipo      = manifestacao.TipoManifestacao?.DescTipoManifestacao || '—'
  const orgao     = manifestacao.OuvidoriaDestino?.NomOuvidoria || '—'
  const prazo     = (manifestacao.PrazoAtendimento || '—').slice(0, 10)
  const cadastro  = (manifestacao.DataCadastro || '—').slice(0, 10)
  const situacao  = manifestacao.status_kanban || manifestacao.Situacao?.DescSituacaoManifestacao || 'Recebida'
  const texto     = manifestacao.Teor?.DescricaoAtosOuFatos || manifestacao.ResumoSolicitacao || '(sem texto)'
  const municipio = manifestacao.LocalFato?.Municipio?.DescMunicipio
  const uf        = manifestacao.LocalFato?.Municipio?.Uf?.SigUf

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
          <Card>
            <CardHeader title="Informações da Manifestação" icon={FileText} />
            <div className={styles.metaGrid}>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Protocolo</span>
                <span className={styles.metaValue} style={{ fontFamily: 'var(--font-mono)' }}>{protocolo}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Tipo</span>
                <span className={styles.metaValue}>{tipo}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Assunto</span>
                <span className={styles.metaValue}>{manifestacao.Assunto?.DescAssunto || '—'}</span>
              </div>
              {manifestacao.SubAssunto && (
                <div className={styles.metaItem}>
                  <span className={styles.metaLabel}>Subassunto</span>
                  <span className={styles.metaValue}>{manifestacao.SubAssunto.DescSubAssunto}</span>
                </div>
              )}
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Órgão Destinatário</span>
                <span className={styles.metaValue}>{orgao}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Data de Cadastro</span>
                <span className={styles.metaValue}>{cadastro}</span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Prazo de Atendimento</span>
                <span className={`${styles.metaValue} ${prazo < new Date().toISOString().slice(0,10) ? styles.vencido : ''}`}>
                  {prazo}
                </span>
              </div>
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Situação</span>
                <StatusBadge status={situacao} />
              </div>
              {municipio && (
                <div className={styles.metaItem}>
                  <span className={styles.metaLabel}>Local do Fato</span>
                  <span className={styles.metaValue}>{municipio} — {uf}</span>
                </div>
              )}
              {manifestacao.LocalFato?.DescricaoLocalFato && (
                <div className={styles.metaItem} style={{ gridColumn: '1/-1' }}>
                  <span className={styles.metaLabel}>Descrição do Local</span>
                  <span className={styles.metaValue}>{manifestacao.LocalFato.DescricaoLocalFato}</span>
                </div>
              )}
              {manifestacao.Tags?.length > 0 && (
                <div className={styles.metaItem} style={{ gridColumn: '1/-1' }}>
                  <span className={styles.metaLabel}>Tags</span>
                  <div className={styles.tags}>
                    {manifestacao.Tags.map(t => (
                      <span key={t.IdTag} className={styles.kwTag}>{t.DescTag}</span>
                    ))}
                  </div>
                </div>
              )}
              <div className={styles.metaItem}>
                <span className={styles.metaLabel}>Link externo</span>
                <a href={manifestacao.LinkManifestacao} target="_blank" rel="noreferrer"
                   style={{ display: 'flex', alignItems: 'center', gap: 4, fontSize: 12 }}>
                  Ver no fala.br <ExternalLink size={11} />
                </a>
              </div>
            </div>
          </Card>

          {/* Texto */}
          <Card>
            <CardHeader title="Texto da Manifestação" />
            <div className={styles.textoBox}>{texto}</div>
          </Card>

          {/* Classificação IA */}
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

          {/* Tramitações / Histórico */}
          {tramitacoes?.encaminhamentos?.length > 0 && (
            <Card>
              <CardHeader title="Histórico de Tramitações" icon={Clock} />
              <div className={styles.timeline}>
                {tramitacoes.encaminhamentos.map((enc, i) => (
                  <div key={i} className={styles.timelineItem}>
                    <div className={styles.timelineDot} />
                    <div className={styles.timelineContent}>
                      <div className={styles.timelineOrg}>
                        {enc.unidadeDestino?.nome || enc.acao || '—'}
                      </div>
                      <div className={styles.timelineDate}>
                        {(enc.dataHora || '').slice(0, 10)}
                      </div>
                      {enc.responsavel && (
                        <div className={styles.timelineObs}>Responsável: {enc.responsavel}</div>
                      )}
                      {enc.observacao && (
                        <div className={styles.timelineObs}>{enc.observacao}</div>
                      )}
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
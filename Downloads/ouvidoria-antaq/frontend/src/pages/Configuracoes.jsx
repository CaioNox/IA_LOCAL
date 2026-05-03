import { useState, useEffect } from 'react'
import { Settings, Bot, Database, Key, CheckCircle2, XCircle } from 'lucide-react'
import { api } from '../services/api.js'
import { Card, CardHeader, Btn } from '../components/ui/UI.jsx'
import styles from './Configuracoes.module.css'

export default function Configuracoes() {
  const [provider, setProvider] = useState(null)
  const [health,   setHealth]   = useState(null)

  useEffect(() => {
    api.ia.provider().then(setProvider).catch(console.error)
    fetch('/api/health').then(r => r.json()).then(setHealth).catch(console.error)
  }, [])

  function StatusIcon({ ok }) {
    return ok
      ? <CheckCircle2 size={15} style={{ color: 'var(--verde)' }} />
      : <XCircle size={15} style={{ color: 'var(--vermelho)' }} />
  }

  return (
    <div className={styles.page}>
      {/* Status do sistema */}
      <Card>
        <CardHeader title="Status do Sistema" icon={Database} />
        <div className={styles.statusList}>
          <div className={styles.statusItem}>
            <span className={styles.statusLabel}>Backend (FastAPI)</span>
            <div className={styles.statusVal}>
              <StatusIcon ok={!!health} />
              <span>{health ? `${health.sistema} — online` : 'Offline / não conectado'}</span>
            </div>
          </div>
          <div className={styles.statusItem}>
            <span className={styles.statusLabel}>IA Provider ativo</span>
            <div className={styles.statusVal}>
              <StatusIcon ok={!!provider} />
              <span>{provider?.provider || '—'}</span>
            </div>
          </div>
        </div>
      </Card>

      {/* Providers de IA */}
      {provider && (
        <Card>
          <CardHeader title="Provedores de IA" icon={Bot}
            subtitle="Configure as chaves no arquivo .env do backend"
          />
          <div className={styles.statusList}>
            <div className={styles.statusItem}>
              <span className={styles.statusLabel}>Gemini (principal)</span>
              <div className={styles.statusVal}>
                <StatusIcon ok={provider.gemini_configurado} />
                <span>{provider.gemini_configurado ? 'Configurado' : 'Sem chave'}</span>
              </div>
            </div>
            <div className={styles.statusItem}>
              <span className={styles.statusLabel}>OpenAI (backup)</span>
              <div className={styles.statusVal}>
                <StatusIcon ok={provider.openai_configurado} />
                <span>{provider.openai_configurado ? 'Configurado' : 'Sem chave'}</span>
              </div>
            </div>
            <div className={styles.statusItem}>
              <span className={styles.statusLabel}>Claude / Anthropic (legado)</span>
              <div className={styles.statusVal}>
                <StatusIcon ok={provider.claude_configurado} />
                <span>{provider.claude_configurado ? 'Configurado' : 'Sem chave'}</span>
              </div>
            </div>
          </div>
        </Card>
      )}

      {/* Variáveis de ambiente */}
      <Card>
        <CardHeader title="Variáveis de Ambiente" icon={Key}
          subtitle="Crie o arquivo .env na pasta backend/ com estas variáveis"
        />
        <div className={styles.envBox}>
          <pre className={styles.envPre}>{`# fala.br
FALABR_TOKEN=seu_token_aqui

# SEI
SEI_WSDL=http://sei.antaq.gov.br/sei/controlador_ws.php?servico=sei
SEI_SIGLA_SISTEMA=OUVIDORIA
SEI_IDENTIFICACAO=sua_chave_aqui
SEI_ID_UNIDADE=id_da_unidade

# IA — configure ao menos um
IA_PROVIDER=gemini          # gemini | openai | claude
GEMINI_API_KEY=sua_chave_gemini
OPENAI_API_KEY=sua_chave_openai
ANTHROPIC_API_KEY=sua_chave_anthropic

# Dados
DADOS_DIR=./dados`}</pre>
        </div>
      </Card>

      {/* Sobre */}
      <Card>
        <CardHeader title="Sobre o Sistema" icon={Settings} />
        <div className={styles.about}>
          <p><strong>Ouvidoria ANTAQ v2.0</strong> — Sistema unificado de gestão de manifestações</p>
          <p>Backend: FastAPI (Python) · Frontend: React + Vite · IA: Gemini / OpenAI / Claude</p>
          <p>Integrações: fala.br (API REST) · SEI (Web Services SOAP v4.0)</p>
          <p style={{ marginTop: 8, color: 'var(--text-muted)', fontSize: 12 }}>
            ANTAQ — Agência Nacional de Transportes Aquaviários · 2026
          </p>
        </div>
      </Card>
    </div>
  )
}

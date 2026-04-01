import { useState, useRef } from 'react'
import styles from './Demo.module.css'
import { runPipeline, getPipelineStatus, getPipelineResult, checkHealth } from '../api'

// Must match STEP_KEYS in backend/main.py exactly
const STEPS = [
  { key: 'ingestion',     label: 'Ingestion Agent',       icon: '⬆' },
  { key: 'clustering',    label: 'Clustering Agent',       icon: '⬡' },
  { key: 'persona',       label: 'Persona Agent',          icon: '◎' },
  { key: 'channel',       label: 'Research Agent (RAG)',   icon: '◉' },
  { key: 'strategy',      label: 'Strategy Agent',         icon: '◆' },
  { key: 'campaign',      label: 'Planning Agent',         icon: '▣' },
  { key: 'analytics',     label: 'Analytics Agent',        icon: '◑' },
  { key: 'visualization', label: 'Visualization Agent',    icon: '◐' },
]

export default function Demo() {
  const [file, setFile]               = useState(null)
  const [jobId, setJobId]             = useState(null)
  const [status, setStatus]           = useState('idle')
  const [currentStepIdx, setCurrentStepIdx] = useState(-1)
  const [stepMessages, setStepMessages]     = useState({})
  const [result, setResult]           = useState(null)
  const [error, setError]             = useState(null)
  const [backendStatus, setBackendStatus] = useState(null) // null | 'ok' | 'fail'
  const [weeks, setWeeks]             = useState(8)
  const pollRef                       = useRef(null)
  const fileInputRef                  = useRef(null)

  const pingBackend = async () => {
    try { await checkHealth(); setBackendStatus('ok') }
    catch { setBackendStatus('fail') }
  }

  const handleFile = (f) => {
    if (!f) return
    setFile(f); setStatus('idle'); setResult(null); setError(null)
    setCurrentStepIdx(-1); setStepMessages({})
  }

  const handleDrop = (e) => {
    e.preventDefault()
    const f = e.dataTransfer.files[0]
    if (f) handleFile(f)
  }

  const startPolling = (id) => {
    pollRef.current = setInterval(async () => {
      try {
        const data = await getPipelineStatus(id)
        setCurrentStepIdx(data.current_step ?? -1)

        if (data.step_key && data.step_message) {
          setStepMessages(prev => ({ ...prev, [data.step_key]: data.step_message }))
        }

        if (data.status === 'completed') {
          clearInterval(pollRef.current)
          const res = await getPipelineResult(id)
          setResult(res)
          setStatus('done')
          setCurrentStepIdx(STEPS.length - 1)
        } else if (data.status === 'failed') {
          clearInterval(pollRef.current)
          setError(data.message || 'Pipeline failed — check backend logs.')
          setStatus('error')
        }
      } catch (err) {
        clearInterval(pollRef.current)
        setError(err.message)
        setStatus('error')
      }
    }, 2000)
  }

  const handleRun = async () => {
    if (!file) return
    setStatus('uploading'); setError(null); setResult(null)
    setCurrentStepIdx(-1); setStepMessages({})
    try {
      const { job_id } = await runPipeline(file, weeks)
      setJobId(job_id)
      setStatus('running')
      startPolling(job_id)
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  const handleReset = () => {
    clearInterval(pollRef.current)
    setFile(null); setJobId(null); setStatus('idle')
    setCurrentStepIdx(-1); setStepMessages({}); setResult(null); setError(null)
    if (fileInputRef.current) fileInputRef.current.value = ''
  }

  const isRunning = status === 'uploading' || status === 'running'
  const isDone    = status === 'done'

  return (
    <div className={styles.wrapper}>
      <div className={styles.section}>
        <div className={styles.tag}>Live Pipeline</div>
        <h2 className={styles.title}>RUN THE <span className={styles.accent}>PIPELINE</span></h2>
        <p className={styles.subtitle}>
          Upload your real estate CSV and watch all 8 agents process it —
          from raw data to campaign plan, personas, and analytics.
        </p>

        {/* Health check */}
        <div className={styles.healthRow}>
          <button className={styles.healthBtn} onClick={pingBackend}>Check Backend</button>
          {backendStatus === 'ok'   && <span className={styles.healthOk}>● Backend connected</span>}
          {backendStatus === 'fail' && (
            <span className={styles.healthFail}>
              ● Backend offline — run <code>uvicorn main:app --reload</code> in <code>backend/</code>
            </span>
          )}
        </div>

        <div className={styles.twoCol}>
          {/* Left */}
          <div>
            {/* Drop zone */}
            <div
              className={`${styles.dropZone} ${file ? styles.dropZoneHasFile : ''}`}
              onDrop={handleDrop}
              onDragOver={e => e.preventDefault()}
              onClick={() => fileInputRef.current?.click()}
            >
              <input ref={fileInputRef} type="file" accept=".csv,.xlsx"
                onChange={e => handleFile(e.target.files[0])} style={{ display: 'none' }} />
              {file ? (
                <>
                  <div className={styles.fileIcon}>📄</div>
                  <div className={styles.fileName}>{file.name}</div>
                  <div className={styles.fileSize}>{(file.size / 1024).toFixed(1)} KB — click to change</div>
                </>
              ) : (
                <>
                  <div className={styles.dropIcon}>⬆</div>
                  <div className={styles.dropText}>Drop your CSV here</div>
                  <div className={styles.dropSub}>or click to browse · .csv or .xlsx</div>
                </>
              )}
            </div>

            {/* Weeks selector */}
            <div className={styles.weeksRow}>
              <span className={styles.weeksLabel}>Campaign duration:</span>
              {[4, 8, 12].map(w => (
                <button
                  key={w}
                  className={`${styles.weekBtn} ${weeks === w ? styles.weekBtnActive : ''}`}
                  onClick={() => setWeeks(w)}
                >
                  {w} weeks
                </button>
              ))}
            </div>

            <div className={styles.controls}>
              <button className={styles.btnPrimary}
                onClick={isDone ? handleReset : handleRun}
                disabled={!file || isRunning}>
                {status === 'uploading' ? 'Uploading...'
                  : status === 'running' ? 'Processing...'
                  : isDone ? 'Run Again' : 'Run Pipeline →'}
              </button>
              {(file || isDone || status === 'error') && !isRunning && (
                <button className={styles.btnSecondary} onClick={handleReset}>Reset</button>
              )}
            </div>

            {jobId && <div className={styles.jobId}>Job: <code>{jobId}</code></div>}
            {error && <div className={styles.errorBox}><strong>Error:</strong> {error}</div>}

            {isRunning && (
              <div className={styles.progressWrap}>
                <div className={styles.progressBar}>
                  <div className={styles.progressFill} style={{
                    width: currentStepIdx >= 0
                      ? `${((currentStepIdx + 1) / STEPS.length) * 100}%` : '3%'
                  }} />
                </div>
                <span className={styles.progressText}>
                  {currentStepIdx >= 0
                    ? `${currentStepIdx + 1} / ${STEPS.length} agents`
                    : 'Starting...'}
                </span>
              </div>
            )}
          </div>

          {/* Right: agent steps */}
          <div className={styles.steps}>
            {STEPS.map((step, i) => {
              const isActive   = currentStepIdx === i
              const isDoneStep = currentStepIdx > i || isDone
              return (
                <div key={i} className={`${styles.stepRow}
                  ${isActive ? styles.active : ''}
                  ${isDoneStep ? styles.done : ''}`}>
                  <div className={styles.stepIconWrap}>
                    {isDoneStep ? '✓' : isActive ? <span className={styles.spinner}>◌</span> : step.icon}
                  </div>
                  <div>
                    <div className={styles.stepLabel}>{step.label}</div>
                    <div className={styles.stepDetail}>
                      {stepMessages[step.key] || (isActive ? 'Working...' : 'Waiting')}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </div>

        {/* Results */}
        {isDone && result && <Results result={result} />}
      </div>
    </div>
  )
}

function Results({ result }) {
  const analytics = result.analytics || {}
  const opt       = analytics.optimised || {}
  const clusters  = result.clusters || []
  const personas  = result.personas || []

  return (
    <div className={styles.results}>
      <div className={styles.resultsHeader}>
        <div className={styles.resultsDot} />
        <span className={styles.resultsTitle}>Pipeline Complete — Campaign Ready</span>
      </div>

      {/* KPI grid */}
      <div className={styles.resultsGrid}>
        {[
          { label: 'Clusters Found',      val: clusters.length,                         color: '#7B1535' },
          { label: 'Personas Generated',  val: personas.length,                         color: '#8B6914' },
          { label: 'Units Analyzed',      val: analytics.units_analyzed ?? '—',         color: '#1A3A5C' },
          { label: 'Campaign Weeks',      val: result.campaign_plan?.total_weeks ?? '—',color: '#2B4A3A' },
          { label: 'Est. Conversion',     val: analytics.conversion_rate ?? '—',        color: '#4A1A5C' },
          { label: 'Projected ROI',       val: analytics.roi ?? '—',                    color: '#1A4A4A' },
        ].map(({ label, val, color }) => (
          <div key={label} className={styles.resultCard} style={{ borderLeftColor: color }}>
            <div className={styles.resultVal}>{String(val)}</div>
            <div className={styles.resultLabel}>{label}</div>
          </div>
        ))}
      </div>

      {/* Lift badges */}
      {analytics.lift_summary && (
        <div className={styles.liftRow}>
          {Object.entries(analytics.lift_summary).map(([k, v]) => (
            <div key={k} className={styles.liftBadge}>
              <span className={styles.liftVal}>{v}</span>
              <span className={styles.liftKey}>{k.replace(/_/g, ' ')}</span>
            </div>
          ))}
        </div>
      )}

      {/* Persona cards */}
      {personas.length > 0 && (
        <div className={styles.personaSection}>
          <div className={styles.personaLabel}>Generated Personas</div>
          <div className={styles.personaGrid}>
            {personas.map((p, i) => (
              <div key={i} className={styles.personaCard}>
                <div className={styles.personaName}>{p.name}</div>
                <div className={styles.personaAge}>{p.age_range} · {p.income_level}</div>
                <div className={styles.personaDesc}>{p.description}</div>
                {p.preferred_channels && (
                  <div className={styles.personaChannels}>
                    {p.preferred_channels.slice(0, 3).map(c => (
                      <span key={c} className={styles.channelTag}>{c}</span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Scenario comparison */}
      {analytics.baseline && analytics.optimised && (
        <div className={styles.scenarioSection}>
          <div className={styles.personaLabel}>Scenario Comparison</div>
          <div className={styles.scenarioGrid}>
            {[analytics.baseline, analytics.optimised].map((s, i) => (
              <div key={i} className={`${styles.scenarioCard} ${i === 1 ? styles.scenarioOptimised : ''}`}>
                <div className={styles.scenarioLabel}>{s.label}</div>
                <div className={styles.scenarioStats}>
                  <span>Units sold: <strong>{s.units_sold}</strong></span>
                  <span>Revenue: <strong>{(s.revenue / 1_000_000).toFixed(1)}M EGP</strong></span>
                  <span>ROI: <strong>{(s.roi * 100).toFixed(0)}%</strong></span>
                  <span>CPA: <strong>{(s.cpa / 1000).toFixed(0)}K EGP</strong></span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

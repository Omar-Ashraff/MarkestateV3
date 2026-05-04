import { useState, useRef } from 'react'
import styles from './Demo.module.css'
import { runPipeline, getPipelineStatus, getPipelineResult, checkHealth } from '../api'
import ContentKitsTab from './ContentKitsTab'

const STEPS = [
  { key: 'ingestion',     label: 'Ingestion Agent',      desc: 'Cleans, validates & normalizes your dataset',       num: '01', icon: '⬆' },
  { key: 'clustering',    label: 'Clustering Agent',      desc: 'K-Means segmentation into buyer groups',           num: '02', icon: '⬡' },
  { key: 'persona',       label: 'Persona Agent',         desc: 'LLM-powered buyer persona generation',             num: '03', icon: '◎' },
  { key: 'channel',       label: 'Research Agent (RAG)',   desc: 'TF-IDF market intelligence & benchmarking',        num: '04', icon: '◉' },
  { key: 'strategy',      label: 'Strategy Agent',        desc: 'Ad copy, messaging angles & channel mix',          num: '05', icon: '◆' },
  { key: 'campaign',      label: 'Planning Agent',        desc: 'Weekly schedule & unit priority ranking',           num: '06', icon: '▣' },
  { key: 'analytics',     label: 'Analytics Agent',       desc: 'ROI, revenue & conversion projections',            num: '07', icon: '◑' },
  { key: 'visualization', label: 'Visualization Agent',   desc: 'Chart-ready dashboard data & reports',             num: '08', icon: '◐' },
]

const HOW_STEPS = [
  { num: '01', icon: '📂', title: 'Upload Data', desc: 'Drop your CSV or Excel file with real estate unit listings' },
  { num: '02', icon: '⚡', title: 'AI Processing', desc: '8 specialized agents analyze, cluster, and strategize' },
  { num: '03', icon: '🎯', title: 'Get Insights', desc: 'Personas, campaigns, ad copies & analytics — all generated' },
  { num: '04', icon: '🚀', title: 'Launch Ready', desc: 'Export your campaign plan with ROI projections & budgets' },
]

const HERO_CARDS = [
  { icon: '🧠', label: 'AI Clustering', desc: 'K-Means + Silhouette scoring' },
  { icon: '👤', label: 'Buyer Personas', desc: 'LLM-generated profiles' },
  { icon: '📊', label: 'ROI Analytics', desc: 'Revenue & conversion forecast' },
  { icon: '📱', label: 'Ad Creative', desc: 'Ready-to-publish content' },
]

export default function Demo() {
  const [file, setFile]                     = useState(null)
  const [jobId, setJobId]                   = useState(null)
  const [status, setStatus]                 = useState('idle')
  const [currentStepIdx, setCurrentStepIdx] = useState(-1)
  const [stepMessages, setStepMessages]     = useState({})
  const [result, setResult]                 = useState(null)
  const [error, setError]                   = useState(null)
  const [backendStatus, setBackendStatus]   = useState(null)
  const [weeks, setWeeks]                   = useState(8)
  const pollRef      = useRef(null)
  const fileInputRef = useRef(null)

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
  const progress  = currentStepIdx >= 0 ? ((currentStepIdx + 1) / STEPS.length) * 100 : 3

  return (
    <div className={styles.wrapper}>

      {/* ── Hero ───────────────────────────────────────────────── */}
      <div className={styles.hero}>
        <div className={styles.heroInner}>
          <div className={styles.heroText}>
            <div className={styles.tag}>
              <span className={styles.tagDot} />
              Live Pipeline Demo
            </div>
            <h2 className={styles.title}>RUN THE <span className={styles.accent}>PIPELINE</span></h2>
            <p className={styles.subtitle}>
              Upload your real estate CSV and watch all 8 AI agents process it in real-time —
              from raw data to campaign plan, buyer personas, and full analytics dashboard.
            </p>
            <div className={styles.healthRow}>
              <button className={styles.healthBtn} onClick={pingBackend}>Check Backend</button>
              {backendStatus === 'ok'   && <span className={styles.healthOk}>● Backend connected</span>}
              {backendStatus === 'fail' && (
                <span className={styles.healthFail}>
                  ● Backend offline — run <code>uvicorn main:app --reload</code>
                </span>
              )}
            </div>
          </div>

          {/* Floating capability cards */}
          <div className={styles.heroVisual}>
            <div className={styles.floatingGrid}>
              {HERO_CARDS.map((card, i) => (
                <div key={i} className={styles.floatCard}>
                  <span className={styles.floatCardIcon}>{card.icon}</span>
                  <div className={styles.floatCardLabel}>{card.label}</div>
                  <div className={styles.floatCardDesc}>{card.desc}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* ── How it works ───────────────────────────────────────── */}
      <div className={styles.howItWorks}>
        <div className={styles.howTitle}>How It Works</div>
        <div className={styles.stepsRow}>
          {HOW_STEPS.map((step, i) => (
            <div key={i} className={styles.stepCard}>
              <div className={styles.stepCardNum}>{step.num}</div>
              <span className={styles.stepCardIcon}>{step.icon}</span>
              <div className={styles.stepCardTitle}>{step.title}</div>
              <div className={styles.stepCardDesc}>{step.desc}</div>
              {i < HOW_STEPS.length - 1 && (
                <span className={styles.stepCardArrow}>→</span>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* ── Pipeline layout ─────────────────────────────────────── */}
      <div className={styles.pipelineLayout}>

        {/* Left: controls */}
        <div className={styles.controlPanel}>
          <div className={styles.panelTitle}>Input Configuration</div>

          <div
            className={`${styles.dropZone} ${file ? styles.dropZoneHasFile : ''}`}
            onDrop={handleDrop}
            onDragOver={e => e.preventDefault()}
            onClick={() => fileInputRef.current?.click()}
          >
            <input ref={fileInputRef} type="file" accept=".csv,.xlsx"
              onChange={e => handleFile(e.target.files[0])} style={{ display: 'none' }} />
            {file ? (
              <div className={styles.fileLoaded}>
                <div className={styles.fileIconLg}>📊</div>
                <div className={styles.fileName}>{file.name}</div>
                <div className={styles.fileSize}>{(file.size / 1024).toFixed(1)} KB · click to change</div>
              </div>
            ) : (
              <div className={styles.dropContent}>
                <div className={styles.dropArrow}>↑</div>
                <div className={styles.dropText}>Drop your CSV here</div>
                <div className={styles.dropSub}>.csv or .xlsx · real estate units</div>
              </div>
            )}
          </div>

          <div className={styles.settingsGroup}>
            <div className={styles.settingsLabel}>Campaign Duration</div>
            <div className={styles.weekBtns}>
              {[4, 8, 12].map(w => (
                <button key={w}
                  className={`${styles.weekBtn} ${weeks === w ? styles.weekBtnActive : ''}`}
                  onClick={() => setWeeks(w)}>
                  {w} weeks
                </button>
              ))}
            </div>
          </div>

          {isRunning && (
            <div className={styles.progressSection}>
              <div className={styles.progressHeader}>
                <span>Processing</span>
                <span>{Math.round(progress)}%</span>
              </div>
              <div className={styles.progressBar}>
                <div className={styles.progressFill} style={{ width: `${progress}%` }} />
              </div>
              <div className={styles.progressSub}>
                {currentStepIdx >= 0
                  ? `Agent ${currentStepIdx + 1} of ${STEPS.length} — ${STEPS[currentStepIdx]?.label}`
                  : 'Starting pipeline...'}
              </div>
            </div>
          )}

          <div className={styles.btnGroup}>
            <button
              className={styles.btnRun}
              onClick={isDone ? handleReset : handleRun}
              disabled={!file || isRunning}
            >
              {status === 'uploading' ? 'Uploading...'
                : status === 'running'
                  ? `Running Agent ${currentStepIdx + 1}...`
                  : isDone ? '↺  Run Again'
                  : 'Run Pipeline →'}
            </button>
            {(file || isDone || status === 'error') && !isRunning && (
              <button className={styles.btnReset} onClick={handleReset}>Reset</button>
            )}
          </div>

          {error && <div className={styles.errorBox}><strong>Error:</strong> {error}</div>}
        </div>

        {/* Right: agent timeline */}
        <div className={styles.pipelinePanel}>
          <div className={styles.panelTitle}>Agent Pipeline</div>
          <div className={styles.agentTimeline}>
            {STEPS.map((step, i) => {
              const isActive   = currentStepIdx === i
              const isDoneStep = (currentStepIdx > i) || isDone
              const isWaiting  = !isActive && !isDoneStep
              return (
                <div key={i} className={[
                  styles.agentStep,
                  isActive   ? styles.agentActive  : '',
                  isDoneStep ? styles.agentDone    : '',
                  isWaiting  ? styles.agentWaiting : '',
                ].join(' ')}>
                  {i < STEPS.length - 1 && (
                    <div className={`${styles.connector} ${isDoneStep ? styles.connectorDone : ''}`} />
                  )}
                  <div className={styles.stepCircle}>
                    {isDoneStep
                      ? <span className={styles.checkMark}>✓</span>
                      : isActive
                        ? <span className={styles.pulse} />
                        : <span className={styles.stepNum}>{step.num}</span>}
                  </div>
                  <div className={styles.stepContent}>
                    <div className={styles.stepName}>{step.label}</div>
                    <div className={styles.stepDesc}>
                      {stepMessages[step.key] || (isActive ? 'Working...' : step.desc)}
                    </div>
                  </div>
                  {isDoneStep && <div className={styles.stepBadgeDone}>Done</div>}
                  {isActive   && <div className={styles.stepBadgeActive}>Active</div>}
                </div>
              )
            })}
          </div>
        </div>
      </div>

      {/* ── Results ─────────────────────────────────────────────── */}
      {isDone && result && <Results result={result} />}
    </div>
  )
}

/* ═══════════════════════════════════════════════════════════════ */
/*  Results                                                        */
/* ═══════════════════════════════════════════════════════════════ */
function Results({ result }) {
  const [activeTab, setActiveTab] = useState('overview')

  const analytics     = result.analytics     || {}
  const clusters      = result.clusters      || []
  const personas      = result.personas      || []
  const strategies    = result.strategies    || []
  const campaign      = result.campaign_plan || {}
  const market        = result.market_report || {}
  const visualizations = result.visualizations || {}
  const units         = clusters.flatMap(c => c.units || [])
  const schedule      = campaign.weekly_schedule || []
  const priority      = campaign.priority_units  || []
  const base          = analytics.baseline  || {}
  const opt           = analytics.optimised || {}
  const lift          = analytics.lift_summary || {}

  const contentKits = result.content_kits || []
  const TABS = [
    { id: 'overview',   label: 'Overview' },
    { id: 'personas',   label: `Personas (${personas.length})` },
    { id: 'market',     label: 'Market Intel' },
    { id: 'strategies', label: 'Strategies' },
    { id: 'content',    label: `Content Kits (${contentKits.length})` },
    { id: 'campaign',   label: 'Campaign' },
  ]

  return (
    <div className={styles.results}>
      <div className={styles.resultsTopBar}>
        <div className={styles.successDot} />
        <span className={styles.successLabel}>Pipeline Complete — Campaign Ready</span>
        <div className={styles.tabBar}>
          {TABS.map(t => (
            <button key={t.id}
              className={`${styles.tab} ${activeTab === t.id ? styles.tabActive : ''}`}
              onClick={() => setActiveTab(t.id)}>
              {t.label}
            </button>
          ))}
        </div>
        <button className={styles.downloadReportBtn} onClick={() => downloadReport(result)}>
          ⬇ Export Report
        </button>
      </div>

{activeTab === 'overview'   && <OverviewTab   analytics={analytics} clusters={clusters} personas={personas} campaign={campaign} lift={lift} base={base} opt={opt} visualizations={visualizations} />}
      {activeTab === 'personas'   && <PersonasTab   personas={personas} />}
      {activeTab === 'market'     && <MarketTab     market={market} personas={personas} />}
      {activeTab === 'campaign'   && <CampaignTab   schedule={schedule} priority={priority} campaign={campaign} units={units} />}
      {activeTab === 'strategies' && <StrategiesTab strategies={strategies} personas={personas} />}
      {activeTab === 'content'    && <ContentKitsTab kits={contentKits} />}
    </div>
  )
}

function downloadReport(result) {
  const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `markestate_report_${new Date().toISOString().slice(0,10)}.json`
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

/* ── Overview ─────────────────────────────────────────────────── */
function OverviewTab({ analytics, clusters, personas, campaign, lift, base, opt, visualizations }) {
  const kpis = [
    { label: 'Segments',         val: clusters.length,                   note: 'buyer personas identified', icon: '👥', color: '#7B1535' },
    { label: 'Units Analyzed',   val: analytics.units_analyzed ?? '—',   note: 'properties ingested',       icon: '🏠', color: '#8B6914' },
    { label: 'Projected ROI',    val: analytics.roi ?? '—',              note: 'AI-optimised scenario',     icon: '📈', color: '#1A3A5C' },
    { label: 'Conversion Rate',  val: analytics.conversion_rate ?? '—',  note: 'vs 4% baseline',            icon: '🎯', color: '#2B4A3A' },
    { label: 'Revenue Forecast', val: analytics.revenue_forecast ?? '—', note: `${campaign.total_weeks ?? 8}-week campaign`, icon: '💰', color: '#4A1A5C' },
    { label: 'Cost Per Acq.',    val: analytics.cpa ?? '—',              note: 'targeted ad spend',         icon: '⚡', color: '#1A4A4A' },
  ]

  const maxUnits = Math.max(base.units_sold || 1, opt.units_sold || 1)
  const maxLeads = Math.max(base.leads      || 1, opt.leads      || 1)
  const maxRev   = Math.max(base.revenue    || 1, opt.revenue    || 1)
  const maxRoi   = Math.max(base.roi        || 1, opt.roi        || 1)

  const metrics = [
    { label: 'Units Sold', base: base.units_sold, opt: opt.units_sold, max: maxUnits, fmt: v => v,                                          icon: '🏢' },
    { label: 'Leads',      base: base.leads,      opt: opt.leads,      max: maxLeads, fmt: v => `${(v / 1000).toFixed(1)}K`,               icon: '👤' },
    { label: 'Revenue',    base: base.revenue,    opt: opt.revenue,    max: maxRev,   fmt: v => `${(v / 1_000_000).toFixed(1)}M EGP`,      icon: '💵' },
    { label: 'ROI',        base: base.roi,        opt: opt.roi,        max: maxRoi,   fmt: v => `${(v * 100).toFixed(0)}%`,                 icon: '📊' },
  ]

  // Conversion funnel
  const funnel = visualizations.funnel_chart || {}
  const funnelStages = funnel.stages || []
  const funnelValues = funnel.values || []
  const funnelMax    = funnelValues[0] || 1
  const funnelColors = ['#7B1535', '#943358', '#A84D70', '#BC6888', '#D08EA5']

  // Channel allocation
  const channelChart = visualizations.channel_chart || {}
  const chanLabels   = channelChart.labels || []
  const chanData     = channelChart.data   || []
  const chanTotal    = chanData.reduce((a, b) => a + b, 0) || 1
  const chanColors   = ['#7B1535', '#C4A35A', '#2B5797', '#2B7A3A', '#8B6914', '#4A1A5C', '#1A4A4A', '#943358']

  // Cluster / segment data
  const clusterChart  = visualizations.cluster_chart || {}
  const clsData       = clusterChart.data   || clusters.map(c => c.size || 0)
  const clsColors     = clusterChart.colors || ['#7B1535', '#C4A35A', '#2B5797', '#2B7A3A', '#8B6914']
  const clsSil        = clusterChart.silhouette_score ?? (clusters[0]?.silhouette_score)
  const totalUnits    = clsData.reduce((a, b) => a + b, 0) || 1

  // Revenue forecast
  const forecast    = analytics.weekly_revenue_forecast || {}
  const optVals     = forecast.optimised || []
  const baseVals    = forecast.baseline  || []
  const maxForecast = Math.max(...optVals, 1)
  const W = 500; const H = 120
  const PAD = 10
  const toX = i => optVals.length > 1 ? PAD + (i / (optVals.length - 1)) * (W - PAD * 2) : PAD
  const toY = v => H - PAD - (v / maxForecast) * (H - PAD * 2 - 4)
  const optPath  = optVals.length  > 1 ? optVals.map( (v, i) => `${i === 0 ? 'M' : 'L'} ${toX(i).toFixed(1)} ${toY(v).toFixed(1)}`).join(' ') : ''
  const basePath = baseVals.length > 1 ? baseVals.map((v, i) => `${i === 0 ? 'M' : 'L'} ${toX(i).toFixed(1)} ${toY(v).toFixed(1)}`).join(' ') : ''
  const optArea  = optPath ? `${optPath} L ${toX(optVals.length - 1).toFixed(1)} ${H - PAD} L ${PAD} ${H - PAD} Z` : ''

  // Donut chart SVG helper
  const DonutChart = ({ data, colors, size = 140, thickness = 22 }) => {
    const total = data.reduce((a, b) => a + b, 0) || 1
    const r = (size - thickness) / 2
    const c = size / 2
    const circumference = 2 * Math.PI * r
    let offset = 0
    return (
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        {data.map((val, i) => {
          const pct = val / total
          const dash = circumference * pct
          const gap = circumference - dash
          const seg = (
            <circle
              key={i}
              cx={c} cy={c} r={r}
              fill="none"
              stroke={colors[i % colors.length]}
              strokeWidth={thickness}
              strokeDasharray={`${dash} ${gap}`}
              strokeDashoffset={-offset}
              strokeLinecap="round"
              style={{ transition: 'stroke-dasharray 0.8s ease, stroke-dashoffset 0.8s ease' }}
            />
          )
          offset += dash
          return seg
        })}
        <text x={c} y={c - 6} textAnchor="middle" fill="#FAFAF8" fontSize="22" fontFamily="'Bebas Neue', sans-serif">
          {total}
        </text>
        <text x={c} y={c + 12} textAnchor="middle" fill="rgba(196,180,154,0.5)" fontSize="10" fontWeight="600" letterSpacing="0.08em">
          UNITS
        </text>
      </svg>
    )
  }

  return (
    <div className={styles.overviewTab}>

      {/* KPI strip */}
      <div className={styles.kpiGrid}>
        {kpis.map(({ label, val, note, icon, color }) => (
          <div key={label} className={styles.kpiCard} style={{ '--kpi-accent': color }}>
            <div className={styles.kpiIcon}>{icon}</div>
            <div className={styles.kpiVal}>{String(val)}</div>
            <div className={styles.kpiLabel}>{label}</div>
            <div className={styles.kpiNote}>{note}</div>
          </div>
        ))}
      </div>

      {/* AI Narrative */}
      {analytics.narrative && (
        <div className={styles.narrativeBox}>
          <span className={styles.narrativeIcon}>💡</span>
          <p className={styles.narrativeText}>{analytics.narrative}</p>
        </div>
      )}

      {/* Lift badges */}
      {Object.keys(lift).length > 0 && (
        <div className={styles.liftStrip}>
          {Object.entries(lift).map(([k, v]) => (
            <div key={k} className={styles.liftChip}>
              <span className={styles.liftNum}>{v}</span>
              <span className={styles.liftLabel}>{k.replace(/_/g, ' ')}</span>
            </div>
          ))}
        </div>
      )}

      <div className={styles.overviewTwoCol}>

        {/* Scenario comparison */}
        <div className={styles.scenarioSection}>
          <div className={styles.sectionTitle}>Baseline vs AI-Optimised</div>
          <div className={styles.scenarioChart}>
            {metrics.map(({ label, base: bv, opt: ov, max, fmt, icon }) => (
              <div key={label} className={styles.metricRow}>
                <div className={styles.metricLabel}><span className={styles.metricIcon}>{icon}</span> {label}</div>
                <div className={styles.barGroup}>
                  <div className={styles.barRow}>
                    <span className={styles.barTag}>Manual</span>
                    <div className={styles.barTrack}>
                      <div className={styles.barBase} style={{ width: `${((bv || 0) / max) * 100}%` }} />
                    </div>
                    <span className={styles.barVal}>{fmt(bv || 0)}</span>
                  </div>
                  <div className={styles.barRow}>
                    <span className={styles.barTag}>AI</span>
                    <div className={styles.barTrack}>
                      <div className={styles.barOpt} style={{ width: `${((ov || 0) / max) * 100}%` }} />
                    </div>
                    <span className={`${styles.barVal} ${styles.barValOpt}`}>{fmt(ov || 0)}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Conversion funnel — visual trapezoid */}
        {funnelStages.length > 0 && (
          <div className={styles.funnelSection}>
            <div className={styles.sectionTitle}>Conversion Funnel</div>
            <div className={styles.funnelChart}>
              {funnelStages.map((stage, i) => {
                const val = funnelValues[i] || 0
                const pct = Math.round((val / funnelMax) * 100)
                const nextVal = funnelValues[i + 1]
                const dropPct = nextVal != null ? `-${Math.round((1 - nextVal / val) * 100)}%` : null
                return (
                  <div key={stage} className={styles.funnelRow}>
                    <div className={styles.funnelBar} style={{ width: `${Math.max(pct, 12)}%`, background: funnelColors[i] || funnelColors[0] }}>
                      <span className={styles.funnelStage}>{stage}</span>
                    </div>
                    <span className={styles.funnelVal}>{val.toLocaleString()}</span>
                    {dropPct && <span className={styles.funnelDrop}>{dropPct}</span>}
                  </div>
                )
              })}
            </div>
          </div>
        )}
      </div>

      {/* ── Buyer Segments — visual cards with donut ── */}
      {clsData.length > 0 && (
        <div className={styles.segmentSection}>
          <div className={styles.sectionTitle}>
            Buyer Segments
            {clsSil != null && (
              <span className={styles.sectionBadge}>
                Quality Score {clsSil} — {clsSil >= 0.5 ? 'Strong' : clsSil >= 0.3 ? 'Good' : 'Fair'} segmentation
              </span>
            )}
          </div>
          <div className={styles.segmentLayout}>
            {/* Donut chart */}
            <div className={styles.segmentDonut}>
              <DonutChart data={clsData} colors={clsColors} size={160} thickness={24} />
            </div>
            {/* Segment detail cards */}
            <div className={styles.segmentCards}>
              {clusters.map((cls, i) => {
                const persona = personas[i] || {}
                const count = clsData[i] || cls.size || 0
                const pctOfTotal = Math.round((count / totalUnits) * 100)
                return (
                  <div key={i} className={styles.segmentCard}>
                    <div className={styles.segmentColorDot} style={{ background: clsColors[i % clsColors.length] }} />
                    <div className={styles.segmentInfo}>
                      <div className={styles.segmentName}>{persona.name || `Segment ${i + 1}`}</div>
                      <div className={styles.segmentMeta}>
                        {cls.dominant_location && <span>{cls.dominant_location}</span>}
                        {cls.dominant_quality && <span>· {cls.dominant_quality}</span>}
                        {cls.avg_price > 0 && <span>· EGP {(cls.avg_price / 1_000_000).toFixed(1)}M avg</span>}
                      </div>
                    </div>
                    <div className={styles.segmentStats}>
                      <span className={styles.segmentCount}>{count}</span>
                      <span className={styles.segmentPct}>{pctOfTotal}%</span>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}

      {/* ── Channel Budget — donut + legend ── */}
      {chanLabels.length > 0 && (
        <div className={styles.channelAllocSection}>
          <div className={styles.sectionTitle}>Budget Allocation by Channel</div>
          <div className={styles.channelLayout}>
            <div className={styles.channelDonut}>
              <DonutChart data={chanData} colors={chanColors} size={130} thickness={20} />
            </div>
            <div className={styles.channelLegend}>
              {chanLabels.map((label, i) => {
                const pct = chanData[i] || 0
                const iconMap = { instagram: '📸', facebook: '📘', google: '🔍', linkedin: '💼', whatsapp: '💬', youtube: '🎥', tiktok: '🎵', email: '📧' }
                const ll = label.toLowerCase()
                const icon = Object.entries(iconMap).find(([k]) => ll.includes(k))?.[1] || '📢'
                return (
                  <div key={label} className={styles.channelLegendRow}>
                    <div className={styles.channelLegDot} style={{ background: chanColors[i % chanColors.length] }} />
                    <span className={styles.channelLegIcon}>{icon}</span>
                    <span className={styles.channelLegName}>{label}</span>
                    <div className={styles.channelLegBar}>
                      <div className={styles.channelLegFill} style={{ width: `${pct}%`, background: chanColors[i % chanColors.length] }} />
                    </div>
                    <span className={styles.channelLegPct}>{pct}%</span>
                  </div>
                )
              })}
            </div>
          </div>
        </div>
      )}

      {/* ── Revenue Forecast — enhanced chart ── */}
      {optVals.length > 1 && (
        <div className={styles.revenueSection}>
          <div className={styles.sectionTitle}>Weekly Cumulative Revenue Forecast</div>
          <div className={styles.revenueChartWrap}>
            <svg className={styles.revenueSvg} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none">
              <defs>
                <linearGradient id="optGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#7B1535" stopOpacity="0.35" />
                  <stop offset="100%" stopColor="#7B1535" stopOpacity="0.02" />
                </linearGradient>
              </defs>
              {/* Grid lines */}
              {[0.25, 0.5, 0.75].map(f => (
                <line key={f} x1={PAD} x2={W - PAD} y1={toY(maxForecast * f)} y2={toY(maxForecast * f)}
                  stroke="rgba(196,180,154,0.07)" strokeWidth="1" />
              ))}
              {/* Area fill */}
              {optArea && <path d={optArea} fill="url(#optGrad)" />}
              {/* Lines */}
              {basePath && <path d={basePath} fill="none" stroke="rgba(196,180,154,0.2)" strokeWidth="2" strokeDasharray="6 4" />}
              {optPath  && <path d={optPath}  fill="none" stroke="#7B1535" strokeWidth="2.5" />}
              {/* Data points */}
              {optVals.map((v, i) => (
                <circle key={i} cx={toX(i)} cy={toY(v)} r="3" fill="#7B1535" stroke="#1A1410" strokeWidth="1.5" />
              ))}
              {/* End labels */}
              {optVals.length > 0 && (
                <text x={W - PAD + 4} y={toY(optVals[optVals.length - 1]) + 4} fill="#E8A0B0" fontSize="9" fontWeight="600">
                  {`EGP ${(optVals[optVals.length - 1] / 1_000_000).toFixed(0)}M`}
                </text>
              )}
              {baseVals.length > 0 && (
                <text x={W - PAD + 4} y={toY(baseVals[baseVals.length - 1]) + 4} fill="rgba(196,180,154,0.4)" fontSize="9">
                  {`EGP ${(baseVals[baseVals.length - 1] / 1_000_000).toFixed(0)}M`}
                </text>
              )}
            </svg>
            {/* Week labels */}
            <div className={styles.revenueWeeks}>
              {optVals.map((_, i) => (
                <span key={i} className={styles.revenueWeekLabel}>W{i + 1}</span>
              ))}
            </div>
          </div>
          <div className={styles.sparklineLegend}>
            <span className={styles.legendOpt}><span className={styles.legendDotOpt} /> AI Optimised</span>
            <span className={styles.legendBase}><span className={styles.legendDotBase} /> Baseline (Manual)</span>
          </div>
        </div>
      )}
    </div>
  )
}

/* ── Personas ─────────────────────────────────────────────────── */
function PersonasTab({ personas }) {
  const PALETTE = [
    { grad: 'linear-gradient(135deg,#7B1535 0%,#4A0D20 100%)', accent: '#E8A0B0' },
    { grad: 'linear-gradient(135deg,#8B6914 0%,#5A4510 100%)', accent: '#F0CC80' },
    { grad: 'linear-gradient(135deg,#1A3A5C 0%,#0D2040 100%)', accent: '#80B0E0' },
    { grad: 'linear-gradient(135deg,#2B4A3A 0%,#1A3028 100%)', accent: '#80C0A0' },
  ]
  return (
    <div className={styles.personasTab}>
      {personas.map((p, i) => {
        const col    = PALETTE[i % PALETTE.length]
        const motivs = p.motivations
          ? (Array.isArray(p.motivations) ? p.motivations : String(p.motivations).split(/[;,]+/))
          : []
        return (
          <div key={i} className={styles.personaCard}>
            <div className={styles.personaHeader} style={{ background: col.grad }}>
              <div className={styles.personaIdx}>0{i + 1}</div>
              <div className={styles.personaHeaderMain}>
                <div className={styles.personaName}>{p.name}</div>
                {p.budget_range && <div className={styles.personaBudget}>{p.budget_range}</div>}
              </div>
              {p.unit_count != null && (
                <div className={styles.personaUnitCount}>{p.unit_count}<br /><span>units</span></div>
              )}
            </div>
            <div className={styles.personaBody}>
              <div className={styles.personaMeta}>
                {p.age_range    && <span className={styles.metaChip}>{p.age_range}</span>}
                {p.income_level && <span className={styles.metaChip}>{p.income_level}</span>}
              </div>
              {p.description && <p className={styles.personaDesc}>{p.description}</p>}
              {motivs.length > 0 && (
                <div className={styles.motivationList}>
                  {motivs.slice(0, 3).map((m, j) => (
                    <div key={j} className={styles.motivationItem}>
                      <span style={{ color: col.accent }}>▸</span>
                      <span>{m.trim()}</span>
                    </div>
                  ))}
                </div>
              )}
              {p.key_message && (
                <div className={styles.keyMessage}>"{p.key_message}"</div>
              )}
              {p.preferred_channels && p.preferred_channels.length > 0 && (
                <div className={styles.channelRow}>
                  {p.preferred_channels.slice(0, 4).map(c => (
                    <span key={c} className={styles.channelPill}
                      style={{ borderColor: col.accent, color: col.accent }}>{c}</span>
                  ))}
                </div>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}

/* ── Market Intel ──────────────────────────────────────────────── */
function MarketTab({ market }) {
  const chRecs       = market.channel_recommendations || {}
  const opportunity  = market.market_opportunity      || ''
  const seasonal     = market.seasonal_insights       || ''
  const competitors  = market.competitor_insights     || []
  const pricingPos   = market.pricing_position        || ''
  const riskFlags    = market.risk_flags              || []

  // demand_trends comes as {Cairo, "North Coast", overall} object or plain string
  const demandRaw     = market.demand_trends || {}
  const demandIsObj   = typeof demandRaw === 'object' && !Array.isArray(demandRaw)
  const demandEntries = demandIsObj ? Object.entries(demandRaw) : []
  const demandStr     = typeof demandRaw === 'string' ? demandRaw : ''
  const ICON_MAP      = { cairo: '🏙', 'north coast': '🏖', overall: '📊' }

  return (
    <div className={styles.marketTab}>

      {/* Summary cards */}
      <div className={styles.marketSummaryGrid}>
        {/* Demand trends — each sub-market gets its own card */}
        {demandEntries.length > 0
          ? demandEntries.map(([key, text]) => (
              <div key={key} className={styles.marketCard}>
                <div className={styles.marketCardIcon}>{ICON_MAP[key.toLowerCase()] || '📈'}</div>
                <div className={styles.marketCardTitle}>
                  {key === 'overall' ? 'Overall Market Direction' : `${key} — Demand`}
                </div>
                <div className={styles.marketCardBody}>{text}</div>
              </div>
            ))
          : demandStr && (
              <div className={styles.marketCard}>
                <div className={styles.marketCardIcon}>📈</div>
                <div className={styles.marketCardTitle}>Demand Trends</div>
                <div className={styles.marketCardBody}>{demandStr}</div>
              </div>
            )
        }
        {opportunity && (
          <div className={styles.marketCard}>
            <div className={styles.marketCardIcon}>🎯</div>
            <div className={styles.marketCardTitle}>Market Opportunity</div>
            <div className={styles.marketCardBody}>{opportunity}</div>
          </div>
        )}
        {seasonal && (
          <div className={styles.marketCard}>
            <div className={styles.marketCardIcon}>📅</div>
            <div className={styles.marketCardTitle}>Seasonal Timing</div>
            <div className={styles.marketCardBody}>{seasonal}</div>
          </div>
        )}
        {/* Competitor insights — array of insight strings */}
        {Array.isArray(competitors) && competitors.length > 0 && (
          <div className={styles.marketCard}>
            <div className={styles.marketCardIcon}>🔍</div>
            <div className={styles.marketCardTitle}>Competitor Landscape</div>
            <ul className={styles.competitorList}>
              {competitors.map((item, i) => (
                <li key={i} className={styles.competitorItem}>{item}</li>
              ))}
            </ul>
          </div>
        )}
       {!Array.isArray(competitors) && competitors && (
          <div className={styles.marketCard}>
            <div className={styles.marketCardIcon}>🔍</div>
            <div className={styles.marketCardTitle}>Competitor Landscape</div>
            <div className={styles.marketCardBody}>{String(competitors)}</div>
          </div>
        )}
        {pricingPos && (
          <div className={styles.marketCard}>
            <div className={styles.marketCardIcon}>💎</div>
            <div className={styles.marketCardTitle}>Pricing Position</div>
            <div className={styles.marketCardBody}>{pricingPos}</div>
          </div>
        )}
        {Array.isArray(riskFlags) && riskFlags.length > 0 && (
          <div className={styles.marketCard}>
            <div className={styles.marketCardIcon}>⚠️</div>
            <div className={styles.marketCardTitle}>Risk Flags</div>
            <ul className={styles.competitorList}>
              {riskFlags.map((r, i) => (
                <li key={i} className={styles.competitorItem}>{r}</li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* Channel recommendations per persona */}
      {Object.keys(chRecs).length > 0 && (
        <div className={styles.chRecSection}>
          <div className={styles.sectionTitle}>Channel Strategy by Persona</div>
          <div className={styles.chRecGrid}>
            {Object.entries(chRecs).map(([personaName, rec]) => (
              <div key={personaName} className={styles.chRecCard}>
                <div className={styles.chRecPersona}>{personaName}</div>
                <div className={styles.chRecRows}>
                  {[
                    { rank: 'Primary',   key: 'primary',   color: '#E8A0B0' },
                    { rank: 'Secondary', key: 'secondary', color: '#F0CC80' },
                    { rank: 'Tertiary',  key: 'tertiary',  color: '#80B0E0' },
                  ].map(({ rank, key, color }) => rec[key] ? (
                    <div key={key} className={styles.chRecRow}>
                      <span className={styles.chRecRank} style={{ color }}>{rank}</span>
                      <span className={styles.chRecName}>{rec[key]}</span>
                      {(rec.estimated_cpl || rec.cpl) && key === 'primary' && (
                        <span className={styles.chRecCpl}>Est. CPL: {rec.estimated_cpl || rec.cpl}</span>
                      )}
                    </div>
                  ) : null)}
                </div>
                {rec.rationale && (
                  <div className={styles.chRecRationale}>{rec.rationale}</div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* RAG context — show as expandable snippets keyed by persona name */}
      {market.rag_context && typeof market.rag_context === 'object' &&
       Object.keys(market.rag_context).length > 0 && (
        <details className={styles.ragDetails}>
          <summary className={styles.ragSummary}>
            Market Intelligence Sources (RAG)
          </summary>
          <div className={styles.ragSnippets}>
            {Object.entries(market.rag_context).map(([personaName, snippet]) => (
              <div key={personaName} className={styles.ragSnippet}>
                <div className={styles.ragIdx}>{personaName}</div>
                <div className={styles.ragText}>{snippet}</div>
              </div>
            ))}
          </div>
        </details>
      )}
    </div>
  )
}

/* ── Campaign ─────────────────────────────────────────────────── */
function CampaignTab({ schedule, priority, campaign, units }) {
  const phases  = campaign.phase_structure || {}
  const budget  = campaign.budget_breakdown || {}
  const budgetMax = Math.max(...Object.values(budget), 1)

  // Build a lookup map from unit_id to full unit data
  const unitMap = {}
  if (units) {
    units.forEach(u => { if (u.unit_id) unitMap[u.unit_id] = u })
  }

  return (
    <div className={styles.campaignTab}>

      {/* Phase structure — connected flow */}
      {Object.keys(phases).length > 0 && (
        <div className={styles.phaseSection}>
          <div className={styles.sectionTitle}>Campaign Phases</div>
          <div className={styles.phaseFlow}>
            {Object.entries(phases).map(([key, desc], i) => {
              const colors = ['#7B1535', '#8B6914', '#1A3A5C']
              const icons  = ['🚀', '📈', '🎯']
              return (
                <div key={key} className={styles.phaseFlowItem}>
                  <div className={styles.phaseCard} style={{ borderTopColor: colors[i] || '#7B1535' }}>
                    <div className={styles.phaseIcon}>{icons[i] || '📋'}</div>
                    <div className={styles.phaseLabel} style={{ color: colors[i] || '#E8A0B0' }}>
                      Phase {i + 1}
                    </div>
                    <div className={styles.phaseDesc}>{desc}</div>
                  </div>
                  {i < Object.keys(phases).length - 1 && (
                    <div className={styles.phaseArrow}>→</div>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Budget breakdown */}
      {Object.keys(budget).length > 0 && (
        <div className={styles.budgetSection}>
          <div className={styles.sectionTitle}>Aggregated Budget Breakdown</div>
          <div className={styles.budgetBars}>
            {Object.entries(budget).map(([ch, pct]) => (
              <div key={ch} className={styles.budgetRow}>
                <span className={styles.budgetCh}>{ch}</span>
                <div className={styles.budgetTrack}>
                  <div className={styles.budgetFill} style={{ width: `${(pct / budgetMax) * 100}%` }} />
                </div>
                <span className={styles.budgetPct}>{pct}%</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Priority Properties — richer cards */}
      {priority.length > 0 && (
        <div className={styles.prioritySection}>
          <div className={styles.sectionTitle}>Top Priority Properties for Marketing</div>
          <div className={styles.priorityGrid}>
            {priority.slice(0, 6).map((u, i) => {
              const score   = Math.round((u.priority_score || 0) * 100)
              const full    = unitMap[u.unit_id] || {}
              const project = u.project || full.project_name || '—'
              const loc     = full.location    || '—'
              const price   = full.price       || 0
              const area    = full.area        || 0
              const quality = full.quality      || '—'
              const view    = full.view         || '—'
              const medals  = ['🥇', '🥈', '🥉']
              const medal   = i < 3 ? medals[i] : `#${i + 1}`

              return (
                <div key={i} className={styles.priorityCard}>
                  <div className={styles.priorityHeader}>
                    <span className={styles.priorityMedal}>{medal}</span>
                    <div className={styles.priorityTitle}>{project}</div>
                  </div>
                  <div className={styles.priorityDetails}>
                    <div className={styles.priorityDetail}>
                      <span className={styles.detailIcon}>📍</span>
                      <span>{loc}</span>
                    </div>
                    {price > 0 && (
                      <div className={styles.priorityDetail}>
                        <span className={styles.detailIcon}>💰</span>
                        <span>EGP {(price / 1_000_000).toFixed(2)}M</span>
                      </div>
                    )}
                    {area > 0 && (
                      <div className={styles.priorityDetail}>
                        <span className={styles.detailIcon}>📐</span>
                        <span>{area} sqm</span>
                      </div>
                    )}
                    <div className={styles.priorityDetail}>
                      <span className={styles.detailIcon}>✨</span>
                      <span>{quality} · {view} view</span>
                    </div>
                  </div>
                  {/* Score gauge */}
                  <div className={styles.scoreGauge}>
                    <div className={styles.scoreGaugeLabel}>Marketing Score</div>
                    <div className={styles.scoreGaugeTrack}>
                      <div className={styles.scoreGaugeBar} style={{ width: `${score}%` }} />
                    </div>
                    <div className={styles.scoreGaugeVal}>{score}<span>/100</span></div>
                  </div>
                  {u.reason && <div className={styles.priorityReason}>{u.reason}</div>}
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* Weekly schedule */}
      {schedule.length > 0 && (
        <div className={styles.scheduleSection}>
          <div className={styles.sectionTitle}>Weekly Campaign Schedule</div>
          <div className={styles.scheduleScroll}>
            {schedule.map((wk, i) => (
              <div key={i} className={styles.weekCard}>
                <div className={styles.weekNum}>Week {wk.week || i + 1}</div>
                <div className={styles.weekTheme}>{wk.theme || '—'}</div>
                <div className={styles.weekMetaRow}>
                  {wk.persona_focus && (
                    <span className={styles.weekPersona}>{wk.persona_focus}</span>
                  )}
                  {wk.budget_percentage != null && (
                    <span className={styles.weekBudget}>{wk.budget_percentage}% budget</span>
                  )}
                  {wk.content_type && (
                    <span className={styles.weekContentType}>{wk.content_type}</span>
                  )}
                </div>
                {wk.action && <div className={styles.weekAction}>{wk.action}</div>}
                {wk.channels && (
                  <div className={styles.weekChannels}>
                    {(Array.isArray(wk.channels) ? wk.channels : [wk.channels])
                      .slice(0, 3).map(c => (
                        <span key={c} className={styles.weekChannel}>{c}</span>
                      ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

/* ── Strategies ───────────────────────────────────────────────── */
function StrategiesTab({ strategies, personas }) {
  const [openScripts, setOpenScripts] = useState({})
  const ACCENTS = ['#E8A0B0', '#F0CC80', '#80B0E0', '#80C0A0']

  const toggleScript = (i) => setOpenScripts(prev => ({ ...prev, [i]: !prev[i] }))

  return (
    <div className={styles.strategiesTab}>
      {strategies.map((s, i) => {
        const persona = personas[i] || {}
        const accent  = ACCENTS[i % ACCENTS.length]
        const angles  = s.messaging_angles    || {}
        const pillars = s.content_pillars     || []
        const channels = s.channels           || []
        const budget   = s.budget_allocation  || {}

        return (
          <div key={i} className={styles.strategyCard}>

            {/* Header */}
            <div className={styles.strategyHeader}>
              <div className={styles.strategyBadge} style={{ background: accent }}>P{i + 1}</div>
              <div className={styles.strategyMeta}>
                <div className={styles.strategyPersona}>{persona.name || `Persona ${i + 1}`}</div>
                {s.cta && <div className={styles.strategyCta}>CTA: "{s.cta}"</div>}
              </div>
              {channels.length > 0 && (
                <div className={styles.strategyChannels}>
                  {channels.map(c => (
                    <span key={c} className={styles.strategyChannel}>{c}</span>
                  ))}
                </div>
              )}
            </div>

            {/* Messaging angles */}
            {(angles.emotional || angles.rational || angles.lifestyle) && (
              <div className={styles.anglesGrid}>
                {[
                  { key: 'emotional', icon: '❤' },
                  { key: 'rational',  icon: '📊' },
                  { key: 'lifestyle', icon: '✨' },
                ].map(({ key, icon }) => angles[key] ? (
                  <div key={key} className={styles.angleBox}>
                    <div className={styles.angleKey}>{icon} {key}</div>
                    <div className={styles.angleVal}>{angles[key]}</div>
                  </div>
                ) : null)}
              </div>
            )}

            {/* Ad copy — dynamic per channel */}
            <div className={styles.adGrid}>
              {s.channel_creatives && typeof s.channel_creatives === 'object'
                ? Object.entries(s.channel_creatives).map(([ch, copy]) => {
                    const iconMap = {
                      instagram: '📸', facebook: '📘', google: '🔍', linkedin: '💼',
                      whatsapp: '💬', youtube: '🎥', tiktok: '🎵', email: '📧',
                    }
                    const chLower = ch.toLowerCase()
                    const icon = Object.entries(iconMap).find(([k]) => chLower.includes(k))?.[1] || '📢'
                    return (
                      <div key={ch} className={styles.adBox}>
                        <div className={styles.adPlatform}>{icon} {ch}</div>
                        <div className={styles.adCopy}>{copy}</div>
                      </div>
                    )
                  })
                : <>
                    {s.facebook_ad && (
                      <div className={styles.adBox}>
                        <div className={styles.adPlatform}>📘 Facebook Ad</div>
                        <div className={styles.adCopy}>{s.facebook_ad}</div>
                      </div>
                    )}
                    {s.instagram_caption && (
                      <div className={styles.adBox}>
                        <div className={styles.adPlatform}>📸 Instagram Caption</div>
                        <div className={styles.adCopy}>{s.instagram_caption}</div>
                      </div>
                    )}
                  </>
              }
            </div>

            {/* Video script — collapsible */}
            {s.video_script && (
              <div className={styles.videoScriptSection}>
                <button
                  className={styles.scriptToggle}
                  onClick={() => toggleScript(i)}
                >
                  🎬 30-Second Video Script
                  <span className={styles.scriptToggleArrow}>{openScripts[i] ? '▲' : '▼'}</span>
                </button>
                {openScripts[i] && (
                  <div className={styles.scriptBox}>
                    {s.video_script.split(/\[|\]/).filter(Boolean).map((seg, j) => {
                      const isTimecode = /^\d/.test(seg.trim())
                      return isTimecode
                        ? <span key={j} className={styles.scriptTimecode}>[{seg.trim()}] </span>
                        : <span key={j} className={styles.scriptText}>{seg}</span>
                    })}
                  </div>
                )}
              </div>
            )}

            {/* Content pillars + budget */}
            <div className={styles.strategyFooter}>
              {pillars.length > 0 && (
                <div className={styles.pillarsSection}>
                  <div className={styles.pillarsLabel}>Content Pillars</div>
                  <div className={styles.pillarsRow}>
                    {pillars.map((p, j) => (
                      <span key={j} className={styles.pillarChip}>{p}</span>
                    ))}
                  </div>
                </div>
              )}
              {Object.keys(budget).length > 0 && (
                <div className={styles.budgetMiniSection}>
                  <div className={styles.pillarsLabel}>Budget Split</div>
                  <div className={styles.budgetMiniRow}>
                    {Object.entries(budget).map(([ch, pct]) => (
                      <div key={ch} className={styles.budgetMiniItem}>
                        <div className={styles.budgetMiniBar} style={{ height: `${pct}%`, maxHeight: '48px', minHeight: '6px' }} />
                        <div className={styles.budgetMiniPct}>{pct}%</div>
                        <div className={styles.budgetMiniCh}>{ch.replace('/Email', '').split(' ')[0]}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}

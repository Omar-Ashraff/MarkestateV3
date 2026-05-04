import { useState } from 'react'
import styles from './ContentKitsTab.module.css'

/* ════════════════════════════════════════════════════════════════════
   Helpers
   ════════════════════════════════════════════════════════════════════ */

const channelIcon = (name = '') => {
  const n = name.toLowerCase()
  if (n.includes('instagram')) return '📸'
  if (n.includes('facebook'))  return '📘'
  if (n.includes('google'))    return '🔍'
  if (n.includes('linkedin'))  return '💼'
  if (n.includes('whatsapp'))  return '💬'
  if (n.includes('youtube'))   return '🎥'
  if (n.includes('tiktok'))    return '🎵'
  if (n.includes('email'))     return '📧'
  return '📢'
}

function CopyBtn({ text, small = false }) {
  const [copied, setCopied] = useState(false)
  const handle = async (e) => {
    e.stopPropagation()
    try {
      await navigator.clipboard.writeText(typeof text === 'string' ? text : JSON.stringify(text, null, 2))
      setCopied(true)
      setTimeout(() => setCopied(false), 1400)
    } catch {/* ignore */}
  }
  return (
    <button
      className={`${styles.copyBtn} ${small ? styles.copyBtnSmall : ''} ${copied ? styles.copyBtnDone : ''}`}
      onClick={handle}
      title="Copy to clipboard"
    >
      {copied ? '✓ Copied' : '⧉ Copy'}
    </button>
  )
}

const formatKitAsText = (kit) => {
  const lines = []
  const sep = '─'.repeat(64)
  lines.push('MARKESTATE — CONTENT KIT')
  lines.push(sep)
  lines.push(`Persona     : ${kit.persona_name || '—'}`)
  lines.push(`Primary CTA : ${kit.primary_cta || '—'}`)
  lines.push(`Primary KPI : ${kit.primary_kpi || '—'}`)
  lines.push(`Channels    : ${(kit.channels || []).join(', ')}`)
  lines.push(`Calendar    : ${kit.publishing_calendar_hint || '—'}`)
  lines.push('')

  // Ad variations
  lines.push('AD VARIATIONS')
  lines.push(sep)
  Object.entries(kit.ad_variations || {}).forEach(([ch, block]) => {
    lines.push(`▸ ${ch}`)
    ;(block.headlines || []).forEach((h, i) => lines.push(`  Headline ${i + 1}: ${h}`))
    ;(block.bodies || []).forEach((b, i) => lines.push(`  Body ${i + 1}: ${b}`))
    if (block.cta_button) lines.push(`  CTA Button : ${block.cta_button}`)
    lines.push('')
  })

  // Video scripts
  lines.push('VIDEO SCRIPTS')
  lines.push(sep)
  const hero = kit.video_scripts?.hero_30s
  if (hero) {
    lines.push('▸ Hero 30s')
    lines.push(`  Hook  : ${hero.hook  || ''}`)
    lines.push(`  Value : ${hero.value || ''}`)
    lines.push(`  CTA   : ${hero.cta   || ''}`)
    ;(hero.shot_list || []).forEach((s, i) => {
      lines.push(`  Shot ${i + 1} [${s.time}]`)
      lines.push(`    Visual    : ${s.visual    || ''}`)
      lines.push(`    Voiceover : ${s.voiceover || ''}`)
      lines.push(`    On-Screen : ${s.on_screen || ''}`)
    })
    lines.push('')
  }
  const short = kit.video_scripts?.short_15s
  if (short) {
    lines.push('▸ Short 15s')
    lines.push(`  Hook      : ${short.hook      || ''}`)
    lines.push(`  Punchline : ${short.punchline || ''}`)
    lines.push(`  CTA       : ${short.cta       || ''}`)
    if (short.trending_audio_suggestion)
      lines.push(`  Audio     : ${short.trending_audio_suggestion}`)
    lines.push('')
  }

  // Targeting
  lines.push('TARGETING')
  lines.push(sep)
  const meta = kit.targeting?.meta_ads
  if (meta) {
    lines.push('▸ Meta Ads')
    lines.push(`  Age range  : ${meta.age_min}-${meta.age_max}`)
    lines.push(`  Locations  : ${(meta.locations  || []).join(', ')}`)
    lines.push(`  Interests  : ${(meta.interests  || []).join(', ')}`)
    lines.push(`  Behaviours : ${(meta.behaviours || []).join(', ')}`)
    lines.push(`  Lookalikes : ${(meta.lookalike_seeds || []).join(', ')}`)
    lines.push('')
  }
  const goog = kit.targeting?.google_ads
  if (goog) {
    lines.push('▸ Google Ads')
    lines.push(`  Keywords  : ${(goog.search_keywords   || []).join(', ')}`)
    lines.push(`  Negatives : ${(goog.negative_keywords || []).join(', ')}`)
    lines.push(`  Audiences : ${(goog.audience_signals  || []).join(', ')}`)
    lines.push('')
  }
  const li = kit.targeting?.linkedin_ads_optional
  if (li && (li.job_titles?.length || li.industries?.length || li.seniorities?.length)) {
    lines.push('▸ LinkedIn Ads')
    lines.push(`  Job titles  : ${(li.job_titles  || []).join(', ')}`)
    lines.push(`  Industries  : ${(li.industries  || []).join(', ')}`)
    lines.push(`  Seniorities : ${(li.seniorities || []).join(', ')}`)
    lines.push('')
  }

  // Hashtags
  lines.push('HASHTAGS')
  lines.push(sep)
  const tags = kit.hashtags || {}
  if (tags.broad?.length)   lines.push(`Broad   : ${tags.broad.join(' ')}`)
  if (tags.niche?.length)   lines.push(`Niche   : ${tags.niche.join(' ')}`)
  if (tags.branded?.length) lines.push(`Branded : ${tags.branded.join(' ')}`)
  if (tags.local?.length)   lines.push(`Local   : ${tags.local.join(' ')}`)
  lines.push('')

  // Email drip
  lines.push('EMAIL DRIP')
  lines.push(sep)
  ;(kit.email_drip || []).forEach((e) => {
    lines.push(`▸ Step ${e.step} (send after ${e.send_after_days} day${e.send_after_days === 1 ? '' : 's'})`)
    lines.push(`  Subject   : ${e.subject   || ''}`)
    lines.push(`  Preheader : ${e.preheader || ''}`)
    lines.push(`  Body      : ${e.body      || ''}`)
    lines.push('')
  })

  // WhatsApp
  lines.push('WHATSAPP TEMPLATES')
  lines.push(sep)
  ;(kit.whatsapp_templates || []).forEach((w) => {
    lines.push(`▸ ${w.label}`)
    lines.push(`  ${w.message || ''}`)
    lines.push('')
  })

  // Compliance
  if (kit.compliance_flags?.length) {
    lines.push('COMPLIANCE FLAGS — REVIEW BEFORE PUBLISHING')
    lines.push(sep)
    kit.compliance_flags.forEach((f) => lines.push(`⚠ ${f}`))
    lines.push('')
  }

  return lines.join('\n')
}

const downloadText = (text, filename) => {
  const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}

/* ════════════════════════════════════════════════════════════════════
   Main component
   ════════════════════════════════════════════════════════════════════ */

export default function ContentKitsTab({ kits = [] }) {
  const [active, setActive] = useState(0)

  if (!kits.length) {
    return (
      <div className={styles.empty}>
        <div className={styles.emptyIcon}>📭</div>
        <h3>No content kits in this run</h3>
        <p>The Content Agent did not return any kits. Re-run the pipeline with a richer dataset to generate them.</p>
      </div>
    )
  }

  const kit = kits[active] || {}
  const channels = Object.keys(kit.ad_variations || {})

  const handleDownload = () => {
    const safeName = (kit.persona_name || 'persona').replace(/[^a-z0-9]+/gi, '_').toLowerCase()
    downloadText(formatKitAsText(kit), `markestate_content_kit_${safeName}.txt`)
  }

  return (
    <div className={styles.tab}>

      {/* ── Persona switcher ──────────────────────────────────────── */}
      <div className={styles.pillRow}>
        {kits.map((k, i) => (
          <button
            key={i}
            onClick={() => setActive(i)}
            className={`${styles.pill} ${active === i ? styles.pillActive : ''}`}
          >
            <span className={styles.pillNum}>P{i + 1}</span>
            <span className={styles.pillName}>{k.persona_name || `Persona ${i + 1}`}</span>
          </button>
        ))}
      </div>

      {/* ── Kit header ────────────────────────────────────────────── */}
      <div className={styles.header}>
        <div className={styles.headerMain}>
          <div className={styles.headerLabel}>Content Kit</div>
          <h2 className={styles.headerTitle}>{kit.persona_name || '—'}</h2>
          <div className={styles.headerMeta}>
            {kit.primary_kpi && (
              <span className={styles.metaChip}>
                <span className={styles.metaChipKey}>KPI</span> {kit.primary_kpi}
              </span>
            )}
            {kit.publishing_calendar_hint && (
              <span className={styles.metaChip}>
                <span className={styles.metaChipKey}>Calendar</span> {kit.publishing_calendar_hint}
              </span>
            )}
            {kit.primary_cta && (
              <span className={styles.metaChip}>
                <span className={styles.metaChipKey}>CTA</span> {kit.primary_cta}
              </span>
            )}
          </div>
        </div>
        <button className={styles.downloadBtn} onClick={handleDownload}>
          ⬇ Download Kit
        </button>
      </div>

      {/* ── Compliance flags (early — flagged at top so marketers see) ── */}
      {kit.compliance_flags?.length > 0 && (
        <div className={styles.complianceBox}>
          <div className={styles.complianceHeader}>
            <span className={styles.complianceIcon}>⚠</span>
            Legal & Compliance — Review before publishing
          </div>
          <ul className={styles.complianceList}>
            {kit.compliance_flags.map((f, i) => (
              <li key={i} className={styles.complianceItem}>{f}</li>
            ))}
          </ul>
        </div>
      )}

      {/* ── Ad Variations ─────────────────────────────────────────── */}
      {channels.length > 0 && (
        <Section title="Ad Variations" subtitle="3 headlines × 3 bodies per channel — ready for A/B testing">
          <AdVariations channels={channels} ads={kit.ad_variations} />
        </Section>
      )}

      {/* ── Video Scripts ─────────────────────────────────────────── */}
      {(kit.video_scripts?.hero_30s || kit.video_scripts?.short_15s) && (
        <Section title="Video Scripts" subtitle="Hero 30s with shot list + 15s short-form for Reels/TikTok">
          <div className={styles.videoGrid}>
            {kit.video_scripts?.hero_30s && <VideoHero hero={kit.video_scripts.hero_30s} />}
            {kit.video_scripts?.short_15s && <VideoShort short={kit.video_scripts.short_15s} />}
          </div>
        </Section>
      )}

      {/* ── Targeting ─────────────────────────────────────────────── */}
      {kit.targeting && (
        <Section title="Audience Targeting" subtitle="Drop these parameters into Meta Business Suite & Google Ads">
          <Targeting targeting={kit.targeting} />
        </Section>
      )}

      {/* ── Hashtags ──────────────────────────────────────────────── */}
      {kit.hashtags && Object.keys(kit.hashtags).length > 0 && (
        <Section title="Hashtag Library" subtitle="4 tiers — broad, niche, branded, local">
          <Hashtags hashtags={kit.hashtags} />
        </Section>
      )}

      {/* ── Email drip ────────────────────────────────────────────── */}
      {kit.email_drip?.length > 0 && (
        <Section title="Email Nurture Sequence" subtitle={`${kit.email_drip.length}-step automated drip`}>
          <EmailDrip emails={kit.email_drip} />
        </Section>
      )}

      {/* ── WhatsApp templates ────────────────────────────────────── */}
      {kit.whatsapp_templates?.length > 0 && (
        <Section title="WhatsApp Templates" subtitle="Egyptian-Arabic / English mix — ready for broadcast">
          <WhatsAppTemplates templates={kit.whatsapp_templates} />
        </Section>
      )}
    </div>
  )
}

/* ════════════════════════════════════════════════════════════════════
   Sub-components
   ════════════════════════════════════════════════════════════════════ */

function Section({ title, subtitle, children }) {
  return (
    <div className={styles.section}>
      <div className={styles.sectionHead}>
        <h3 className={styles.sectionTitle}>{title}</h3>
        {subtitle && <p className={styles.sectionSub}>{subtitle}</p>}
      </div>
      {children}
    </div>
  )
}

function AdVariations({ channels, ads }) {
  const [active, setActive] = useState(channels[0])
  const block = ads[active] || {}

  return (
    <>
      <div className={styles.channelTabs}>
        {channels.map((c) => (
          <button
            key={c}
            onClick={() => setActive(c)}
            className={`${styles.channelTab} ${active === c ? styles.channelTabActive : ''}`}
          >
            <span>{channelIcon(c)}</span> {c}
          </button>
        ))}
      </div>

      <div className={styles.adGrid}>
        <div className={styles.adColumn}>
          <div className={styles.adColumnLabel}>Headlines</div>
          {(block.headlines || []).map((h, i) => (
            <div key={i} className={styles.adCard}>
              <span className={styles.adCardNum}>H{i + 1}</span>
              <p className={styles.adCardText}>{h}</p>
              <CopyBtn text={h} small />
            </div>
          ))}
        </div>

        <div className={styles.adColumn}>
          <div className={styles.adColumnLabel}>Bodies</div>
          {(block.bodies || []).map((b, i) => (
            <div key={i} className={styles.adCard}>
              <span className={styles.adCardNum}>B{i + 1}</span>
              <p className={styles.adCardText}>{b}</p>
              <CopyBtn text={b} small />
            </div>
          ))}
        </div>

        <div className={styles.adColumn}>
          <div className={styles.adColumnLabel}>CTA Button</div>
          {block.cta_button && (
            <div className={`${styles.adCard} ${styles.ctaCard}`}>
              <p className={styles.ctaText}>{block.cta_button}</p>
              <CopyBtn text={block.cta_button} small />
            </div>
          )}
        </div>
      </div>
    </>
  )
}

function VideoHero({ hero }) {
  return (
    <div className={styles.videoCard}>
      <div className={styles.videoLabel}>🎬 Hero · 30 seconds</div>

      <div className={styles.videoBeats}>
        <Beat label="0–5s · Hook"  text={hero.hook}  />
        <Beat label="5–20s · Value" text={hero.value} />
        <Beat label="20–30s · CTA"  text={hero.cta}   />
      </div>

      {hero.shot_list?.length > 0 && (
        <>
          <div className={styles.shotListLabel}>Shot List</div>
          <div className={styles.shotList}>
            {hero.shot_list.map((s, i) => (
              <div key={i} className={styles.shotRow}>
                <div className={styles.shotTime}>{s.time}</div>
                <div className={styles.shotCells}>
                  <div><span className={styles.shotKey}>Visual</span>{s.visual}</div>
                  <div><span className={styles.shotKey}>VO</span>{s.voiceover}</div>
                  <div><span className={styles.shotKey}>Text</span>{s.on_screen}</div>
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

function VideoShort({ short }) {
  return (
    <div className={styles.videoCard}>
      <div className={styles.videoLabel}>📱 Short-form · 15 seconds</div>
      <div className={styles.videoBeats}>
        <Beat label="0–3s · Hook"      text={short.hook}      />
        <Beat label="3–12s · Punchline" text={short.punchline} />
        <Beat label="12–15s · CTA"      text={short.cta}       />
      </div>
      {short.trending_audio_suggestion && (
        <div className={styles.audioHint}>
          <span className={styles.audioIcon}>🎵</span>
          <span className={styles.audioLabel}>Audio Direction</span>
          <span className={styles.audioText}>{short.trending_audio_suggestion}</span>
        </div>
      )}
    </div>
  )
}

function Beat({ label, text }) {
  return (
    <div className={styles.beat}>
      <div className={styles.beatLabel}>{label}</div>
      <div className={styles.beatText}>{text || '—'}</div>
      {text && <CopyBtn text={text} small />}
    </div>
  )
}

function Targeting({ targeting }) {
  const meta = targeting.meta_ads || {}
  const goog = targeting.google_ads || {}
  const li   = targeting.linkedin_ads_optional || {}
  const hasLinkedIn = (li.job_titles?.length || li.industries?.length || li.seniorities?.length)

  return (
    <div className={styles.targetingGrid}>
      {/* Meta */}
      <div className={styles.targetingCard}>
        <div className={styles.targetingHeader}>📘 Meta Ads</div>
        {(meta.age_min != null && meta.age_max != null) && (
          <Field label="Age range" value={`${meta.age_min} – ${meta.age_max}`} copy />
        )}
        <ChipField label="Locations"   items={meta.locations}        color="#7B1535" />
        <ChipField label="Interests"   items={meta.interests}        color="#8B6914" />
        <ChipField label="Behaviours"  items={meta.behaviours}       color="#1A3A5C" />
        <ChipField label="Lookalikes"  items={meta.lookalike_seeds}  color="#2B4A3A" />
      </div>

      {/* Google */}
      <div className={styles.targetingCard}>
        <div className={styles.targetingHeader}>🔍 Google Ads</div>
        <ChipField label="Search keywords"   items={goog.search_keywords}   color="#7B1535" copyAll />
        <ChipField label="Negative keywords" items={goog.negative_keywords} color="#5C1A1A" copyAll />
        <ChipField label="Audience signals"  items={goog.audience_signals}  color="#8B6914" />
      </div>

      {/* LinkedIn */}
      {hasLinkedIn ? (
        <div className={styles.targetingCard}>
          <div className={styles.targetingHeader}>💼 LinkedIn Ads</div>
          <ChipField label="Job titles"  items={li.job_titles}  color="#1A3A5C" />
          <ChipField label="Industries"  items={li.industries}  color="#2B4A3A" />
          <ChipField label="Seniorities" items={li.seniorities} color="#4A1A5C" />
        </div>
      ) : (
        <div className={`${styles.targetingCard} ${styles.targetingMuted}`}>
          <div className={styles.targetingHeader}>💼 LinkedIn Ads</div>
          <p className={styles.targetingMutedText}>
            Not recommended for this persona — Meta + Google deliver better ROI here.
          </p>
        </div>
      )}
    </div>
  )
}

function Field({ label, value, copy }) {
  return (
    <div className={styles.field}>
      <span className={styles.fieldLabel}>{label}</span>
      <span className={styles.fieldValue}>{value}</span>
      {copy && <CopyBtn text={String(value)} small />}
    </div>
  )
}

function ChipField({ label, items, color, copyAll }) {
  if (!items?.length) return null
  return (
    <div className={styles.chipField}>
      <div className={styles.chipFieldHead}>
        <span className={styles.fieldLabel}>{label}</span>
        {copyAll && <CopyBtn text={items.join(', ')} small />}
      </div>
      <div className={styles.chipRow}>
        {items.map((it, i) => (
          <span key={i} className={styles.chip} style={{ borderColor: `${color}55`, color: '#FAFAF8' }}>
            {it}
          </span>
        ))}
      </div>
    </div>
  )
}

function Hashtags({ hashtags }) {
  const tiers = [
    { key: 'broad',   label: 'Broad Reach',   icon: '🌐', color: '#7B1535' },
    { key: 'niche',   label: 'Niche',         icon: '🎯', color: '#8B6914' },
    { key: 'branded', label: 'Branded',       icon: '🏷',  color: '#1A3A5C' },
    { key: 'local',   label: 'Local · Egypt', icon: '📍', color: '#2B4A3A' },
  ]
  return (
    <div className={styles.hashGrid}>
      {tiers.map(({ key, label, icon, color }) => {
        const items = hashtags[key] || []
        if (!items.length) return null
        return (
          <div key={key} className={styles.hashCol} style={{ '--hashAccent': color }}>
            <div className={styles.hashHead}>
              <span>{icon} {label}</span>
              <CopyBtn text={items.join(' ')} small />
            </div>
            <div className={styles.hashChips}>
              {items.map((tag, i) => (
                <span key={i} className={styles.hashChip}>
                  {tag.startsWith('#') ? tag : `#${tag}`}
                </span>
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}

function EmailDrip({ emails }) {
  return (
    <div className={styles.emailTimeline}>
      {emails.map((e, i) => (
        <div key={i} className={styles.emailRow}>
          <div className={styles.emailLeft}>
            <div className={styles.emailDot}>{e.step}</div>
            {i < emails.length - 1 && <div className={styles.emailLine} />}
          </div>
          <div className={styles.emailCard}>
            <div className={styles.emailMeta}>
              <span className={styles.emailDay}>
                Day {e.send_after_days ?? 0}
              </span>
              <span className={styles.emailStep}>Email {e.step}</span>
            </div>
            <div className={styles.emailField}>
              <span className={styles.emailFieldKey}>SUBJECT</span>
              <span className={styles.emailFieldVal}>{e.subject || '—'}</span>
              {e.subject && <CopyBtn text={e.subject} small />}
            </div>
            {e.preheader && (
              <div className={styles.emailField}>
                <span className={styles.emailFieldKey}>PREHEADER</span>
                <span className={`${styles.emailFieldVal} ${styles.emailPreheader}`}>{e.preheader}</span>
                <CopyBtn text={e.preheader} small />
              </div>
            )}
            <div className={styles.emailBody}>
              <span className={styles.emailFieldKey}>BODY</span>
              <p>{e.body || '—'}</p>
              {e.body && <CopyBtn text={e.body} small />}
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}

function WhatsAppTemplates({ templates }) {
  return (
    <div className={styles.waGrid}>
      {templates.map((t, i) => (
        <div key={i} className={styles.waCard}>
          <div className={styles.waLabel}>
            <span className={styles.waIcon}>💬</span>
            {t.label}
          </div>
          <p className={styles.waMessage}>{t.message || '—'}</p>
          {t.message && <CopyBtn text={t.message} small />}
        </div>
      ))}
    </div>
  )
}

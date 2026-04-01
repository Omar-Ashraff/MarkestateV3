import { useState, useEffect } from 'react'
import styles from './Agents.module.css'
import { agents } from '../data'

export default function Agents() {
  const [activeAgent, setActiveAgent] = useState(null)
  const [visible, setVisible] = useState([])

  useEffect(() => {
    const timer = setTimeout(() => {
      agents.forEach((_, i) => {
        setTimeout(() => {
          setVisible(prev => [...prev, i])
        }, i * 80)
      })
    }, 100)
    return () => clearTimeout(timer)
  }, [])

  return (
    <div className={styles.wrapper}>
      <div className={styles.section}>
        <div className={styles.tag}>System Architecture</div>
        <h2 className={styles.title}>
          8 <span className={styles.accent}>AI AGENTS</span>
        </h2>
        <p className={styles.subtitle}>
          Each agent is a specialized intelligence unit. Together, coordinated by
          the Orchestrator, they replace an entire marketing department.
        </p>

        <div className={styles.grid}>
          {agents.map((agent, i) => (
            <div
              key={agent.id}
              className={`${styles.card} ${activeAgent === i ? styles.selected : ''}`}
              style={{
                '--accent': agent.color,
                opacity: visible.includes(i) ? 1 : 0,
                transform: visible.includes(i) ? 'translateY(0)' : 'translateY(20px)',
                transition: `opacity 0.4s ease ${i * 0.06}s, transform 0.4s ease ${i * 0.06}s, border-color 0.25s, box-shadow 0.25s, background 0.25s`,
              }}
              onClick={() => setActiveAgent(activeAgent === i ? null : i)}
            >
              <div className={styles.cardIcon} style={{ color: agent.color }}>
                {agent.icon}
              </div>
              <div className={styles.cardRole}>{agent.role}</div>
              <div className={styles.cardName}>{agent.name}</div>
              <div className={styles.cardPreview}>
                {agent.desc.slice(0, 85)}...
              </div>
            </div>
          ))}
        </div>

        {activeAgent !== null ? (
          <div className={styles.detail}>
            <div className={styles.detailLeft}>
              <div className={styles.detailMeta}>
                Agent {agents[activeAgent].id} · {agents[activeAgent].role}
              </div>
              <h3 className={styles.detailName}>{agents[activeAgent].name}</h3>
              <p className={styles.detailDesc}>{agents[activeAgent].desc}</p>
            </div>
            <div className={styles.detailRight}>
              <div className={styles.outputsLabel}>Key Outputs</div>
              {agents[activeAgent].outputs.map((o, i) => (
                <div key={i} className={styles.outputItem}>
                  <span className={styles.arrow}>→</span>
                  <span>{o}</span>
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p className={styles.hint}>Click any agent card to see details</p>
        )}
      </div>
    </div>
  )
}

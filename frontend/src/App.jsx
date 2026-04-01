import { useState } from 'react'
import Navbar from './components/Navbar'
import Overview from './components/Overview'
import Pipeline from './components/Pipeline'
import Agents from './components/Agents'
import Demo from './components/Demo'
import Metrics from './components/Metrics'

export default function App() {
  const [activeNav, setActiveNav] = useState('Overview')

  const renderPage = () => {
    switch (activeNav) {
      case 'Overview': return <Overview setActiveNav={setActiveNav} />
      case 'Pipeline': return <Pipeline />
      case 'Agents':   return <Agents />
      case 'Demo':     return <Demo />
      case 'Metrics':  return <Metrics />
      default:         return <Overview setActiveNav={setActiveNav} />
    }
  }

  return (
    <>
      <Navbar activeNav={activeNav} setActiveNav={setActiveNav} />
      <main>{renderPage()}</main>
      <footer style={{
        borderTop: '1px solid rgba(196,180,154,0.1)',
        padding: '28px 60px',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        background: '#231C16',
        marginTop: 80,
        flexWrap: 'wrap',
        gap: 16,
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{
            width: 20, height: 20,
            background: '#7B1535',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: 10, fontWeight: 700, color: '#FAFAF8',
          }}>M</div>
          <span style={{ fontFamily: "'Bebas Neue', sans-serif", fontSize: 16, letterSpacing: '0.12em' }}>
            MARKESTATE
          </span>
        </div>
        <span style={{ fontSize: 12, color: '#C4B49A' }}>
          Multi-Agent Marketing Framework · NGU 2025
        </span>
        <span style={{ fontSize: 12, color: 'rgba(196,180,154,0.4)' }}>
          LLMs + RAG + Unsupervised ML
        </span>
      </footer>
    </>
  )
}

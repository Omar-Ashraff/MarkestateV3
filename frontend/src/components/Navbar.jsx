import styles from './Navbar.module.css'
import { navItems } from '../data'

export default function Navbar({ activeNav, setActiveNav }) {
  return (
    <nav className={styles.nav}>
      <div className={styles.brand}>
        <div className={styles.logo}>M</div>
        <span className={styles.brandName}>MARKESTATE</span>
        <span className={styles.brandSub}>Multi-Agent AI</span>
      </div>

      <div className={styles.links}>
        {navItems.map(item => (
          <button
            key={item}
            className={`${styles.navItem} ${activeNav === item ? styles.active : ''}`}
            onClick={() => setActiveNav(item)}
          >
            {item}
          </button>
        ))}
      </div>

      <div className={styles.status}>
        <div className={styles.statusDot} />
        <span className={styles.statusText}>System Active</span>
      </div>
    </nav>
  )
}

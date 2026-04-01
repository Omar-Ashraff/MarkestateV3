# MARKESTATE
## Multi-Agent Marketing Framework for Real Estate Business

A production-grade React frontend for the MARKESTATE graduation project — NGU 2025.

### Team
- Salma Tawfik
- Mohamed Elsayed
- Youssef Aboelzz
- Omar Ashraf

---

### Getting Started

**Requirements:** Node.js 18+

```bash
# 1. Install dependencies
npm install

# 2. Start development server
npm run dev

# 3. Open in browser
# http://localhost:5173
```

### Build for Production

```bash
npm run build
npm run preview
```

---

### Project Structure

```
markestate/
├── index.html              # HTML entry point (Google Fonts loaded here)
├── vite.config.js          # Vite config
├── package.json
└── src/
    ├── main.jsx            # React DOM entry
    ├── App.jsx             # Root component, page routing
    ├── index.css           # Global styles + CSS variables
    ├── data.js             # All static content (agents, pipeline, etc.)
    └── components/
        ├── Navbar.jsx/.module.css
        ├── Overview.jsx/.module.css   # Hero + stats + problem/solution
        ├── Pipeline.jsx/.module.css   # 4-layer architecture flow
        ├── Agents.jsx/.module.css     # 8 AI agents grid + detail panel
        ├── Demo.jsx/.module.css       # Animated pipeline simulation
        └── Metrics.jsx/.module.css    # Eval metrics + risk table
```

### Tech Stack

- **React 18** with Vite
- **CSS Modules** for scoped component styling
- **Google Fonts:** Bebas Neue · DM Serif Display · DM Sans

---

### Pages

| Page | Description |
|------|-------------|
| Overview | Hero, team, stats bar, problem vs. solution |
| Pipeline | 4-layer workflow architecture |
| Agents | 8 AI agents with interactive detail panel |
| Demo | Animated pipeline simulation with results |
| Metrics | Evaluation framework + risk mitigation table |

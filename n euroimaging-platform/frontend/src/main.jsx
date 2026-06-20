import { StrictMode } from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.jsx'

// Importar estilos con Tailwind CSS + Custom properties para NeuroImaging platform
const styles = document.createElement('style')
styles.textContent = `
  /* Variables CSS del tema médico */
  :root {
    --primary: #3b82f6;
    --primary-dark: #1d4ed8;
    --teal: #0d9488;
    --slate-50: #f8fafc;
    --slate-950: #020617;
  }

  body {
    background-color: var(--slate-50);
    min-height: 100vh;
  }
`
document.head.appendChild(styles)

ReactDOM.createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)

import { BrowserRouter } from 'react-router-dom'
import Navbar from './components/Navbar'
import DashboardLayout from './layouts/DashboardLayout'

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gradient-to-b from-gray-50 to-slate-100">
        <Navbar />

        {/* Contenido principal con rutas */}
        <main>
          <DashboardLayout>
            {/* Las páginas se renderizan aquí según la ruta actual */}
          </DashboardLayout>
        </main>
      </div>
    </BrowserRouter>
  )
}

export default App

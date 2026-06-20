'use client'

import { useState } from 'react'
import { Link, useLocation, NavLink as RouterNavLink } from 'react-router-dom'
import { Bars3Icon, XMarkIcon } from '@heroicons/react/24/outline'
import { clsx, type ClassValue } from './clsx.js'

// Helper para clasing con Tailwind utilities extendidas
function cn(...inputs) {
  return inputs.filter(Boolean).join(' ')
}

export default function Navbar() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const location = useLocation()

  // Rutas principales del dashboard médico de neuroimagen
  const navigationLinks = [
    { name: 'Dashboard', href: '/', icon: '/home.svg' },
    { name: 'Nuevas Imágenes', href: '/images/new', icon: '/plus-circle.svg' },
    { name: 'Explorar Imágenes', href: '/images/explore', icon: '/folder-open.svg' },
    { name: 'Procesar IA/ML', href: '/ai/process', icon: '/sparkles.svg' }
  ]

  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      {/* Barra superior de información */}
      <div className="flex items-center justify-between px-4 py-3 bg-gradient-to-r from-blue-600 to-blue-700 text-white">
        <Link to="/" className="text-xl font-bold flex items-center space-x-2 hover:opacity-90 transition-opacity" aria-label="NeuroImaging Home">
          <div className="w-8 h-8 rounded-lg bg-white/20 flex items-center justify-center backdrop-blur-sm">
            <span>NI</span>
          </div>
        </Link>

        {/* Botón menú móvil */}
        <button onClick={() => setMobileMenuOpen(!mobileMenuOpen)} className="md:hidden p-1 rounded-lg hover:bg-white/20" type="button">
          {mobileMenuOpen ? (
            <XMarkIcon className="h-6 w-6" />
          ) : (
            <Bars3Icon className="h-6 w-6" />
          )}
        </button>

        {/* Usuario info */}
        <div className="hidden md:flex items-center space-x-4 text-sm">
          <a href="#" className="hover:underline cursor-pointer font-medium transition-colors hover:text-blue-200">Perfil</a>
          <span aria-label="separador" className="w-px bg-white/30"></span>
        </div>

        {/* Botón salir */}
        <Link to="/logout" className="text-sm font-medium transition-colors hover:text-red-400 md:block hidden">Cerrar sesión</Link>
      </div>

      {/* Contenido principal del navbar con navegación responsiva */}
      <nav className={cn(
        mobileMenuOpen ? 'block' : 'hidden', // Mobile menu visible cuando abierto (por defecto oculto)
        location.pathname !== '/' && cn('md:hidden bg-gray-50 px-4 py-2 shadow-inner border-b'),
        "border-transparent md:block"
      )}>

        <div className="space-y-1">
          {navigationLinks.map((link, index: number) => (
            <RouterNavLink key={index} to={link.href}>
              {(props) => (
                <a {...{ ...props }} href="#" onClick={(e) => !location.pathname.startsWith(link.href) && e.preventDefault()} className={cn(
                  "block px-3 py-2 rounded-lg text-sm font-medium transition-all duration-150 relative overflow-hidden group",
                  link.name === (new URL(window.location.toString()).pathname.split(/[\/]/).pop() || '')
                    ? 'bg-blue-50 text-gray-900' // Active state con bg azul claro, texto oscuro (por defecto no se renderiza el contenido de icon) y borde sutil inferior para active link en navegación médica profesional
                    : 'text-gray-700 hover:bg-gray-100/80 group-hover:text-blue-600',
                  "md:px-4", // Más padding horizontal solo en desktop (mejor espaciado para links de navbar, texto más centrado)
                  mobileMenuOpen && "block md:hidden"
                )}>

                  {/* Contenido del link principal con estado active/inactive diferenciados */}
                  <span className={cn(
                    location.pathname.startsWith(link.href) ? 'text-blue-600' : '', // Aplicar el color azul primario solo cuando la ruta coincide (como hover para inactive links) o pathname contiene esta path.

                  )}>
                    {link.name}: {/* Texto del link de navegación médico profesional */}

                    {/* Icon SVG inline simple como placeholder - puedes usar icons externos con /icon-name.svg en production si lo deseas */}
                    <span className="inline-block w-4 h-4 align-middle mr-2 text-gray-600">●</span>

                  </span>
                </a>
              )}
            </RouterNavLink>
          ))}

        </div>

      </nav>

    </header>
  )
}

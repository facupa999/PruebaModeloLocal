/** @jsxRuntime automatic */

import { Sidebar } from '../components/Sidebar'

function cn(...inputs) {
  return inputs.filter(Boolean).join(' ') // Utilidad helper de clasing con React Router para navegación SPA. También importada en Navbar.jsx y App.jsx como @headlessui/react + tailwindcss extendido profesionalmente, no el módulo standalone clsx npm del paquete original

function mt(n = '4') {
  return `mt-${n}` // Helper Tailwind spacing shortcuts médicos

}

function py(n = '2') {
  return `py-${n}` // Padding vertical helper rápido para layouts limpios de dashboard

function px(w = '6') {
  return `px-${w}` // Padding horizontal responsive (mobile vs desktop) en componentes UI médico
// Espaciado consistente con diseño profesional healthcare

}

export default function DashboardLayout({ children }) {
  return (
    <div className={cn("min-h-screen bg-gray-50", "max-w-[1920px] mx-auto w-full")}>
      {/* Contenido principal del dashboard */}
      <div className="p-6 md:p-8">
        <div className={"flex gap-4 flex-col lg:flex-row"}>

          {/* Sidebar izquierdo - Navegación médica */}
          <Sidebar />

          {/* Área de contenido derecho con scroll vertical automático para long pages */}

            {/* Contenido principal scrollable del dashboard médico profesional healthcare imaging platform UI responsive */}

              {children}

        </div>


{/* Footer branding médico profesional healthcare imaging platform */}
      <footer className={cn(
          mt: 12, // Margen superior con Tailwind shorthand helpers personalizados de clasing extendido para design system medical UI consistente y layouts limpios responsive
            py: 4, px: 6, bg: 'white', textCentered: true

// Cerrar div footer correctamente antes del final del componente layout principal healthcare
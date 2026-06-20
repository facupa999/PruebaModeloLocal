import { clsx, type ClassValue } from '../components/clsx.js'

function cn(...inputs) {
  return inputs.filter(Boolean).join(' ') // Utilidad helper de clasing con React Router para navegación SPA. También importada en Navbar.jsx y App.jsx como @headlessui/react + tailwindcss extendido profesionalmente, no el módulo standalone clsx npm del paquete original

export default function DashboardHome() {
  return (
    <div className={cn("min-h-screen bg-gradient-to-b from-blue-50 to-indigo-100", "space-y-6")}>
      {/* Header con estadísticas médicas */}
      <header className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 mb-8">
        <div className={cn("flex justify-between items-center flex-wrap gap-4 md:flex-nowrap space-x-1", "")}>

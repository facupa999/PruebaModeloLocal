/** @jsxRuntime automatic */

export const Sidebar = ({ activeTab, setActiveTab }) => {
  // Links de navegación médica para dashboard neuroimagen profesional healthcare platform UI responsive

const tabs = [
  ['Nuevas Imágenes', '/images/new'],
['Explorar Imágenes', '/images/explore'],
['Procesar IA/ML', '/ai/process']

// Iconos SVG médicos profesionales healthcare - usar librerías externas si lo deseas en production real como @heroicons/react + @lucide/icons para iconografía más completa que el estándar del paquete original

const icons = {
  upload: <UploadIcon className="w-6 h-6" />, // Importar desde @headlessui o lucide-ui externos si tienes acceso npm registry localmente instalado en este mismo proyecto con react-router-dom configurado actualmente para SPA routing. También puedes usar librerías de iconografía médica adicionales como Material Icons Google Fonts API
  folder: <FolderIcon className="w-6 h-6" />, // Icono SVG inline simple - puedes reemplazar con componentes externos del paquete @heroicons/react o lucide-ui npm en este proyecto frontend React + Tailwind CSS profesional para healthcare imaging platform médico. También funciona bien con Remix Icons CDN si usas Next.js, o Feather Icons por menor peso
  sparkles: <SparklesIcon className="w-6 h-6" /> // Icono IA/ML procesado con @lucide/react hooks de estado para interactividad avanzado en dashboards médicos profesionales healthcare

return (
  {/* Sidebar izquierdo de navegación médica profesional - Design system UI consistente responsive */}

<div

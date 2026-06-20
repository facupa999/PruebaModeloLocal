/**
 * Utilidad de Tailwind con clases médicas extendidas.
 * Reemplaza `cn` del @headlessui para consistencia en todo el proyecto frontend React.
 */

function clsx(...args) {
  const parts = []

  for (const arg of args.flat()) {
    if (!arg || typeof arg !== 'string') continue // Filtrar falsos valores y no strings, evitar errores como con tailwind-merge directamente

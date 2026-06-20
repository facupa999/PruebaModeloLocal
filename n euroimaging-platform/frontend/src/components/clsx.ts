/**
 * Utility extendida para clasing en proyecto React de NeuroImaging.
 * Soporte por variables CSS personalizadas + clases médicas adicionales: bg-gradient-to-b, text-shadow-medical
 */

import { clsx as originalClsx } from 'clsx'

export function cn(...inputs) {
  return originalClsx(inputs.filter(Boolean).join(' '))
}

// Aplica las reglas REALES de la web (apps/web/src/supervision/detectores/vision-core.ts)
// a las mediciones de MediaPipe que escribe mirada.py. Se empaqueta con esbuild.
import { readFileSync, writeFileSync } from 'node:fs'
import {
  angulosDesdeMatriz,
  LIMITES_OJOS_POR_DEFECTO,
  ojosDesdeBlendshapes,
  reglaOjos,
  reglasVision
} from '../../../apps/web/src/supervision/detectores/vision-core'

interface Medicion {
  caras: number
  matriz: number[] | null
  blendshapes: { categoryName: string; score: number }[] | null
}

const [entrada, salida, limiteYawTexto] = process.argv.slice(2)
const limiteYaw = Number(limiteYawTexto ?? 25)
const mediciones: Medicion[] = JSON.parse(readFileSync(entrada, 'utf-8'))
const decisiones = mediciones.map((m) => {
  const angulos = m.matriz ? angulosDesdeMatriz({ data: m.matriz }) : null
  const yaw = angulos?.yaw ?? null
  // Igual que DetectorMirada.observar con los ajustes por defecto (sin calibrar):
  // centro de yaw 0, pitch apagado, ojos encendidos con sus límites por defecto.
  const cabeza = reglasVision(m.caras, yaw, limiteYaw, 2).gaze_away
  const ojos = m.caras === 1 ? reglaOjos(ojosDesdeBlendshapes(m.blendshapes ?? undefined), { ...LIMITES_OJOS_POR_DEFECTO }) : null
  return { yaw, pitch: angulos?.pitch ?? null, cabeza, ojos, activa: cabeza || ojos !== null }
})
writeFileSync(salida, JSON.stringify(decisiones))

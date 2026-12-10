/**
 * Respuesta numérica tal como la escribe una persona en Perú: «3,14» o «3.14».
 *
 * Con `<input type="number">` el navegador decidía qué hacer con la coma según
 * su idioma, y en algunos casos «3,14» llegaba como 314 (hallazgo AD-03). Ahora
 * el campo es de texto y la conversión es nuestra: una sola coma o punto
 * decimal, signo opcional, sin separador de miles.
 *
 * @returns el número con punto decimal, listo para la API, o `null` si no es un número.
 */
export function normalizarNumero(texto: string): string | null {
  const limpio = texto.trim().replace(/\s/g, '')
  if (!/^[-+]?(\d+([.,]\d+)?|[.,]\d+)$/.test(limpio)) return null
  const conPunto = limpio.replace(',', '.').replace(/^\+/, '')
  return conPunto.startsWith('.') || conPunto.startsWith('-.')
    ? conPunto.replace('.', '0.')
    : conPunto
}

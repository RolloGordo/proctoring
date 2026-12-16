/*
 * Arnés de eficacia de la app de escritorio.
 *
 * Electron arranca con este archivo, que carga el proceso principal REAL de la app
 * (apps/desktop/out/main/index.js, el mismo que va en el instalador) y, desde dentro
 * de ese mismo proceso, provoca situaciones controladas:
 *
 *  - Foco: otra ventana toma el foco durante un tiempo conocido (positivos), o se
 *    trabaja dentro de la ventana del examen sin salir de ella (negativos).
 *  - Procesos: se lanzan ejecutables inofensivos (una copia de PING.EXE) con el
 *    nombre real de Zoom, AnyDesk, OBS… (positivos) o con nombres parecidos que no
 *    son esos programas (negativos).
 *
 * Lo que la app detecta se lee de su propio registro (`[event] <tipo> …`, la línea
 * que escribe `recordEvent` antes de enviar cada evento). No se toca su código.
 *
 * Salida: $EFICACIA_SALIDA/ensayos.json
 */
const path = require('path')
const fs = require('fs')
const os = require('os')
const { spawn, execFileSync } = require('child_process')
const electron = require('electron')
const { app, BrowserWindow } = electron

const SALIDA = process.env.EFICACIA_SALIDA
const MAIN = path.resolve(__dirname, '../../../apps/desktop/out/main/index.js')

// No registrar proctoring:// en el sistema del equipo que corre la prueba.
app.setAsDefaultProtocolClient = () => true

const detectados = []
const logOriginal = console.log
console.log = (...args) => {
  if (args[0] === '[event]') detectados.push({ t: Date.now(), tipo: args[1], duracion_ms: args[2], detalle: args[3] })
  logOriginal(...args)
}

require(MAIN)

const espera = (ms) => new Promise((r) => setTimeout(r, ms))

async function ventanaPrincipal() {
  for (let i = 0; i < 100; i++) {
    const w = BrowserWindow.getAllWindows().find((x) => x.isVisible())
    if (w) return w
    await espera(200)
  }
  throw new Error('la ventana de la app no apareció')
}

function eventosEntre(tipo, desde, hasta) {
  return detectados.filter((e) => e.tipo === tipo && e.t >= desde && e.t <= hasta)
}

// Windows no siempre deja que una ventana recupere el foco (bloqueo de primer plano).
// Sin el foco de partida no hay nada que perder: ese ensayo no se puede evaluar.
async function asegurarFoco(win) {
  for (let intento = 0; intento < 4; intento++) {
    if (win.isFocused()) return true
    win.setAlwaysOnTop(true)
    if (intento >= 1) { win.minimize(); await espera(150); win.restore() }
    win.show()
    win.focus()
    win.webContents.focus()
    await espera(400)
    win.setAlwaysOnTop(false)
  }
  return win.isFocused()
}

async function ensayosFoco(win) {
  const ensayos = []
  const duraciones = [300, 1000, 3000, 8000]
  // 32 positivos: 8 por duración. 32 negativos: el mismo tiempo trabajando dentro.
  const plan = []
  for (let i = 0; i < 8; i++) for (const d of duraciones) plan.push({ positivo: true, d }, { positivo: false, d })
  for (const p of plan) {
    const listo = await asegurarFoco(win)
    await espera(700)
    // Que la recuperación del foco no se cuente como un evento del ensayo.
    if (!listo || !win.isFocused()) {
      ensayos.push({ modulo: 'foco', caso: p.positivo ? `otra ventana toma el foco ${p.d} ms` : `trabajo dentro de la ventana ${p.d} ms`,
        positivo: p.positivo, duracion_real_ms: p.positivo ? p.d : 0, evaluable: false,
        motivo: 'Windows no devolvió el foco a la ventana del examen antes del ensayo' })
      continue
    }
    const inicio = Date.now()
    if (p.positivo) {
      const otra = new BrowserWindow({ width: 400, height: 300, show: true, title: 'otra aplicación' })
      otra.focus()
      await espera(p.d)
      otra.destroy()
      win.focus()
    } else {
      // Trabajar dentro del examen: clics y teclas en la propia ventana (sin salir de ella).
      const pasos = Math.max(1, Math.round(p.d / 250))
      for (let k = 0; k < pasos; k++) {
        win.webContents.sendInputEvent({ type: 'mouseDown', x: 100 + k, y: 120, button: 'left', clickCount: 1 })
        win.webContents.sendInputEvent({ type: 'mouseUp', x: 100 + k, y: 120, button: 'left', clickCount: 1 })
        win.webContents.sendInputEvent({ type: 'keyDown', keyCode: 'A' })
        win.webContents.sendInputEvent({ type: 'keyUp', keyCode: 'A' })
        await espera(250)
      }
    }
    await espera(600)
    const fin = Date.now()
    const ev = eventosEntre('focus_lost', inicio, fin)
    ensayos.push({
      modulo: 'foco',
      caso: p.positivo ? `otra ventana toma el foco ${p.d} ms` : `trabajo dentro de la ventana ${p.d} ms`,
      positivo: p.positivo,
      evaluable: true,
      duracion_real_ms: p.positivo ? p.d : 0,
      detectado: ev.length > 0,
      eventos: ev.length,
      duracion_medida_ms: ev.map((e) => e.duracion_ms)
    })
  }
  return ensayos
}

// Nombres con los que corren de verdad estos programas en Windows.
const POSITIVOS = [
  'Zoom.exe', 'AnyDesk.exe', 'TeamViewer.exe', 'obs64.exe', 'obs32.exe', 'Discord.exe', 'Teams.exe',
  'ms-teams.exe', 'Skype.exe', 'WhatsApp.exe', 'vmware.exe', 'vmware-vmx.exe', 'VirtualBoxVM.exe',
  'VBoxService.exe', 'CptHost.exe',
  // También son esos programas, con el nombre que usan sus versiones actuales:
  'CiscoCollabHost.exe', // Webex
  'TeamViewer_Service.exe', // TeamViewer como servicio
  'VBoxSVC.exe', // VirtualBox
  'WhatsApp.Root.exe', // WhatsApp de la Microsoft Store
  'RustDesk.exe' // escritorio remoto que no está en la lista
]
// Programas que no son de esa lista aunque se parezcan.
const NEGATIVOS = [
  'notepad.exe', 'Code.exe', 'vlc.exe', 'calc.exe', 'zoomit.exe', 'Obsidian.exe', 'teamsbackup.exe',
  'meeting-notes.exe', 'discordbot.exe', 'skypehost2.exe', 'virtualbox-docs.exe', 'obsmerge.exe',
  'anydeskinstaller.exe', 'Explorer2.exe', 'python3.exe'
]

async function ensayosProcesos() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'eficacia-procesos-'))
  const ping = path.join(process.env.SystemRoot || 'C:\\Windows', 'System32', 'PING.EXE')
  const ensayos = []
  for (const [nombre, positivo] of [...POSITIVOS.map((n) => [n, true]), ...NEGATIVOS.map((n) => [n, false])]) {
    const exe = path.join(dir, nombre)
    fs.copyFileSync(ping, exe)
    const inicio = Date.now()
    const hijo = spawn(exe, ['-n', '7', '127.0.0.1'], { stdio: 'ignore', windowsHide: true })
    await espera(6500) // tres revisiones del monitor (cada 2 s)
    const ev = eventosEntre('suspicious_process', inicio, Date.now())
    try { hijo.kill() } catch {}
    await espera(2500) // que el monitor lo vea cerrarse antes del siguiente
    ensayos.push({ modulo: 'procesos', caso: nombre, positivo, detectado: ev.length > 0, eventos: ev.length, detalle: ev.map((e) => e.detalle) })
  }
  try { fs.rmSync(dir, { recursive: true, force: true }) } catch {}
  return ensayos
}

app.whenReady().then(async () => {
  try {
    const win = await ventanaPrincipal()
    await espera(3000) // primera revisión de procesos y monitores
    const base = detectados.length
    const foco = await ensayosFoco(win)
    const procesos = await ensayosProcesos()
    fs.mkdirSync(SALIDA, { recursive: true })
    fs.writeFileSync(path.join(SALIDA, 'ensayos.json'), JSON.stringify({
      electron: process.versions.electron, plataforma: `${process.platform} ${os.release()}`,
      eventos_antes_de_empezar: detectados.slice(0, base), ensayos: [...foco, ...procesos]
    }, null, 2))
    app.exit(0)
  } catch (e) {
    logOriginal('[arnes] error', e)
    app.exit(1)
  }
})

import { app, shell, dialog, BrowserWindow, ipcMain, screen, session } from 'electron'
import { join, resolve } from 'path'
import { electronApp, optimizer, is } from '@electron-toolkit/utils'
import icon from '../../resources/icon.png?asset'
import { examContext, liveExamSessionId, setExamSession, setStudentFromToken } from './context'
import { captureEvidenceForEvent } from './capturas'
import { hayActualizacion, PAGINA_DESCARGAS } from './actualizaciones'
import { buildCopyAttemptEvent, buildExtraDisplayEvent, buildFocusLostEvent } from './events'
import { applyPermissionPolicy } from './permisos'
import { applyWindowProtection } from './protection'
import { startProcessMonitor, type ProcessMonitor } from './processes'
import { examSessionFromArguments } from './protocol'
import {
  apiEventsUrl,
  currentAccessToken,
  renewAccessToken,
  sendEvent,
  setAuthSession
} from './sender'
import { empezarLatido } from './latido'
import { examUrl, loadExam, recoverFromLoadFailure, restrictNavigation, webBaseUrl } from './web'

// Se conservan para mostrarlos en el panel local.
const events: ProctoringEvent[] = []
const NIL_UUID = '00000000-0000-0000-0000-000000000000'
let mainWindow: BrowserWindow | null = null
let blurStartedAt: number | null = null
let processMonitor: ProcessMonitor | null = null
let supervisionSessionStarted: string | null = null
let appIsReady = false
let pendingProtocolSessionId: string | undefined

function recordEvent(event: ProctoringEvent): void {
  events.push(event)
  const detail =
    event.event_type === 'suspicious_process'
      ? String(event.metadata.process_name ?? 'proceso desconocido')
      : event.event_type === 'extra_display'
        ? `${String(event.metadata.display_count ?? '?')} monitores`
        : undefined
  console.log('[event]', event.event_type, event.duration_ms, detail ?? '')
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('events:new', event)
  }
  void deliverEvent(event)
}

async function deliverEvent(event: ProctoringEvent): Promise<void> {
  let jpeg: Buffer | undefined
  try {
    jpeg = (await captureEvidenceForEvent(event)) ?? undefined
  } catch (error) {
    console.error('[event] no se pudo capturar evidencia; se envia el evento sin captura', error)
  } finally {
    sendEvent(event, jpeg)
  }
}

function notifyDisplayCount(): void {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('displays:changed', screen.getAllDisplays().length)
  }
}

// Evento extra_display solo cuando hay mas de un monitor
function checkDisplays(detectedOn: string): void {
  const displays = screen.getAllDisplays()
  notifyDisplayCount()
  if (displays.length > 1) {
    recordEvent(buildExtraDisplayEvent(examContext, displays, detectedOn, Date.now()))
  }
}

function closeFocusLost(returned: boolean): void {
  if (blurStartedAt === null) return
  const startedAt = blurStartedAt
  blurStartedAt = null
  recordEvent(buildFocusLostEvent(examContext, startedAt, Date.now(), returned))
}

/**
 * Empieza la supervision cuando el estudiante llega al examen en curso.
 *
 * Los avisos de "AnyDesk esta abierto" y "hay un segundo monitor" se emiten al
 * verlos aparecer, y antes de este momento no habia examen al que atribuirlos:
 * se habrian descartado y no volverian a emitirse. Por eso se vuelve a mirar
 * todo aqui, como si fuera el inicio.
 */
function startSupervision(): void {
  if (supervisionSessionStarted === examContext.session_id) return
  supervisionSessionStarted = examContext.session_id
  console.log('[examen] supervision iniciada para la sesion', examContext.session_id)
  checkDisplays('exam_start')
  processMonitor?.rescan()
}

/** Sigue a la ventana por la web: el examen en curso sale de la URL. */
function trackNavigation(url: string): void {
  const sessionId = liveExamSessionId(url, new URL(webBaseUrl()).origin)
  // undefined: no es la web del examen (el panel local); no se toca nada.
  if (sessionId === undefined) return
  setExamSession(sessionId)
  if (sessionId === null) supervisionSessionStarted = null
  else startSupervision()
}

function isAuthSession(value: unknown): value is AuthSession {
  return (
    typeof value === 'object' &&
    value !== null &&
    'accessToken' in value &&
    typeof value.accessToken === 'string' &&
    'refreshToken' in value &&
    typeof value.refreshToken === 'string'
  )
}

function createWindow(protocolSessionId?: string): BrowserWindow {
  const win = new BrowserWindow({
    width: 900,
    height: 670,
    show: false,
    // El negro de la web: sin esto, cada recarga pinta un destello blanco
    // antes de que la página oscura del examen termine de cargar.
    backgroundColor: '#0a0a0a',
    autoHideMenuBar: true,
    // Modo kiosco solo fuera de desarrollo; para probarlo: PROCTORING_KIOSK=1
    kiosk: !is.dev || process.env['PROCTORING_KIOSK'] === '1',
    ...(process.platform === 'linux' ? { icon } : {}),
    webPreferences: {
      preload: join(__dirname, '../preload/index.js'),
      contextIsolation: true,
      sandbox: true,
      nodeIntegration: false
    }
  })

  applyWindowProtection(win, (shortcut) => {
    if (examContext.session_id === NIL_UUID || examContext.student_id === NIL_UUID) return
    recordEvent(buildCopyAttemptEvent(examContext, shortcut, Date.now()))
  })
  restrictNavigation(win)
  recoverFromLoadFailure(win)

  // La web es una SPA: ir de /sala a /rendir cambia la URL sin recargar, y eso
  // llega como `did-navigate-in-page`, no como `did-navigate`.
  win.webContents.on('did-navigate', (_event, url) => trackNavigation(url))
  win.webContents.on('did-navigate-in-page', (_event, url) => trackNavigation(url))

  win.on('ready-to-show', () => {
    win.show()
    // En el panel local no hay navegacion de examen: se revisa al abrir. En el
    // examen real se revisa al llegar a /rendir (ver startSupervision).
    if (process.env['PROCTORING_PANEL'] === '1') checkDisplays('exam_start')
  })

  // blur solo marca el inicio; el evento se emite al volver (un solo evento con duracion)
  win.on('blur', () => {
    if (blurStartedAt !== null) return
    blurStartedAt = Date.now()
  })
  win.on('focus', () => closeFocusLost(true))
  // Si cierra la app estando fuera de la ventana, no se pierde el evento
  win.on('close', () => closeFocusLost(false))

  win.webContents.setWindowOpenHandler((details) => {
    if (details.url.startsWith('https://')) shell.openExternal(details.url)
    return { action: 'deny' }
  })

  // La ventana carga la MISMA web del examen, no una copia en Electron. Sin
  // sesion configurada carga el panel local de eventos, que es la herramienta
  // de diagnostico del proceso principal.
  const cargado = loadExam(win, protocolSessionId)
  if (cargado === 'panel') {
    console.log(
      '[ventana] sin PROCTORING_SESSION_ID se abre el panel local de eventos, no el examen'
    )
  }

  win.on('closed', () => {
    if (mainWindow === win) mainWindow = null
  })

  return win
}

function openProtocolExam(sessionId: string): void {
  if (!appIsReady) {
    pendingProtocolSessionId = sessionId
    return
  }

  if (!mainWindow || mainWindow.isDestroyed()) {
    mainWindow = createWindow(sessionId)
    return
  }

  if (mainWindow.isMinimized()) mainWindow.restore()
  mainWindow.show()
  mainWindow.focus()
  void mainWindow.loadURL(examUrl(sessionId))
}

function registerProtocolClient(): void {
  const registered = is.dev
    ? process.argv[1]
      ? app.setAsDefaultProtocolClient('proctoring', process.execPath, [resolve(process.argv[1])])
      : false
    : app.setAsDefaultProtocolClient('proctoring')

  if (!registered) {
    console.warn('[protocolo] no se pudo registrar proctoring:// como protocolo predeterminado')
  }
}

const hasSingleInstanceLock = app.requestSingleInstanceLock()

if (!hasSingleInstanceLock) {
  app.quit()
} else {
  app.on('second-instance', (_event, commandLine) => {
    const sessionId = examSessionFromArguments(commandLine)
    if (sessionId) {
      openProtocolExam(sessionId)
    } else if (commandLine.some((argument) => argument.startsWith('proctoring:'))) {
      console.warn('[protocolo] enlace proctoring:// invalido; se ignora')
    }
  })

  app.whenReady().then(() => {
    appIsReady = true
    electronApp.setAppUserModelId('com.proctoring.desktop')
    registerProtocolClient()

    // Camara y microfono solo para el examen, y solo desde su propio origen: la
    // deteccion de mirada y de habla corre en la web que carga esta ventana.
    applyPermissionPolicy(session.defaultSession, webBaseUrl())

    app.on('browser-window-created', (_, window) => {
      optimizer.watchWindowShortcuts(window)
    })

    ipcMain.handle('events:list', () => events)
    ipcMain.handle('displays:count', () => screen.getAllDisplays().length)
    // El panel avisa en pantalla si no hay contexto: sin el, los eventos no
    // salen de la app y conviene que se vea sin abrir la consola.
    ipcMain.handle('context:get', () => examContext)
    ipcMain.handle('auth:set-session', (_event, session: unknown) => {
      if (session !== null && !isAuthSession(session)) {
        throw new TypeError('La sesion de autenticacion de Supabase no es valida')
      }
      setAuthSession(session)
      // Quien rinde es quien dice el token. Con null (cerro sesion) vuelve al
      // respaldo del entorno.
      setStudentFromToken(session?.accessToken ?? null)
    })

    // Latido de supervisión (AT-19/AT-20): solo sale cuando hay examen y sesión.
    empezarLatido({
      apiEventsUrl: apiEventsUrl(),
      clave: typeof __PROCTORING_DESKTOP_KEY__ === 'undefined' ? '' : __PROCTORING_DESKTOP_KEY__,
      contexto: () => examContext,
      token: currentAccessToken,
      renovar: renewAccessToken
    })

    screen.on('display-added', () => checkDisplays('display_added'))
    // El contrato no tiene evento para "monitor retirado": solo se actualiza el contador
    screen.on('display-removed', () => notifyDisplayCount())

    const protocolSessionId = pendingProtocolSessionId ?? examSessionFromArguments(process.argv)
    pendingProtocolSessionId = undefined
    if (!protocolSessionId && process.argv.some((argument) => argument.startsWith('proctoring:'))) {
      console.warn('[protocolo] enlace proctoring:// invalido; se ignora')
    }

    mainWindow = createWindow(protocolSessionId ?? undefined)
    processMonitor = startProcessMonitor(recordEvent)

    void avisarSiHayVersionNueva()

    app.on('activate', () => {
      if (BrowserWindow.getAllWindows().length === 0) mainWindow = createWindow()
    })
  })

  app.on('before-quit', () => processMonitor?.stop())

  app.on('window-all-closed', () => {
    if (process.platform !== 'darwin') app.quit()
  })
}

/**
 * Avisa una sola vez, al abrir, de que hay una version mas nueva publicada.
 *
 * Solo en la aplicacion empaquetada: en desarrollo la version del `package.json`
 * no dice nada util y el aviso seria ruido en cada arranque.
 *
 * No instala nada. Ofrece abrir la pagina de descargas y seguir, porque un
 * instalador sin firmar no se puede reemplazar solo de forma fiable, y porque
 * en una aplicacion de supervision conviene que el estudiante vea lo que
 * instala. Y nunca interrumpe un examen: esto corre al arrancar y nada mas.
 */
async function avisarSiHayVersionNueva(): Promise<void> {
  if (!app.isPackaged) return

  const nueva = await hayActualizacion(app.getVersion())
  if (!nueva) return

  const { response } = await dialog.showMessageBox({
    type: 'info',
    title: 'Hay una version nueva',
    message: `Proctoring ${nueva.version} ya esta disponible.`,
    detail:
      `Tienes la ${app.getVersion()}. Puedes seguir usando esta, pero conviene ` +
      'actualizar antes de rendir un examen.',
    buttons: ['Ver la descarga', 'Mas tarde'],
    defaultId: 0,
    cancelId: 1
  })

  if (response === 0) void shell.openExternal(nueva.url || PAGINA_DESCARGAS)
}

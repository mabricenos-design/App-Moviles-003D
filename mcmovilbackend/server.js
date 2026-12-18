const express = require('express');
const cors = require('cors');
const crypto = require('crypto');
const { DatabaseSync } = require('node:sqlite');

const app = express();
app.use(cors());
app.use(express.json());

const db = new DatabaseSync('./mcmovil_backend.db');

db.exec(`
  CREATE TABLE IF NOT EXISTS ordenes (
    id TEXT PRIMARY KEY,
    equipoId TEXT,
    clienteId TEXT,
    fechaIngreso TEXT,
    estado TEXT,
    diagnostico TEXT,
    montoTotal REAL DEFAULT 0,
    detalleServicios TEXT DEFAULT ''
  );

  CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    correo TEXT UNIQUE NOT NULL,
    rol TEXT NOT NULL,
    telefono TEXT DEFAULT '',
    empresa TEXT DEFAULT '',
    salt TEXT NOT NULL,
    claveHash TEXT NOT NULL
  );
`);

const JWT_SECRET = process.env.JWT_SECRET || 'mcmovil-care-dev-secret-2026';
const GOOGLE_WEB_CLIENT_ID = '702868580244-ijh411p7krlgd36m3q61tue1hdhifdb1.apps.googleusercontent.com';

const ROLES_VALIDOS = new Set(['CLIENTE', 'RECEPCIONISTA', 'TECNICO', 'ADMINISTRADOR']);
const ESTADOS_VALIDOS = new Set([
  'INGRESADO',
  'EN_DIAGNOSTICO',
  'COTIZADO_PENDIENTE',
  'APROBADO',
  'RECHAZADO',
  'EN_REPARACION',
  'LISTO_PARA_ENTREGA',
  'ENTREGADO'
]);
const codigosRecuperacion = new Map();

function crearHash(clave, salt) {
  return crypto.scryptSync(clave, salt, 32).toString('hex');
}

function verificarClave(clave, salt, hashGuardado) {
  if (!salt || !hashGuardado || hashGuardado === 'GOOGLE_SSO') return false;
  const hashIngresado = Buffer.from(crearHash(clave, salt), 'hex');
  const hashAlmacenado = Buffer.from(hashGuardado, 'hex');
  return hashIngresado.length === hashAlmacenado.length &&
    crypto.timingSafeEqual(hashIngresado, hashAlmacenado);
}

function firmarJwt(payload, expSegundos = 60 * 60 * 24) {
  const ahora = Math.floor(Date.now() / 1000);
  const header = Buffer.from(JSON.stringify({ alg: 'HS256', typ: 'JWT' })).toString('base64url');
  const body = Buffer.from(
    JSON.stringify({ ...payload, iat: ahora, exp: ahora + expSegundos })
  ).toString('base64url');
  const firma = crypto.createHmac('sha256', JWT_SECRET).update(`${header}.${body}`).digest('base64url');
  return `${header}.${body}.${firma}`;
}

function requerirAuth(req, res, next) {
  const auth = String(req.headers.authorization || '');
  if (!auth.startsWith('Bearer ')) {
    return res.status(401).json({ detail: 'Token de autorización faltante' });
  }

  const partes = auth.slice(7).trim().split('.');
  if (partes.length !== 3) {
    return res.status(401).json({ detail: 'Token malformado' });
  }

  const [header, body, firma] = partes;
  const firmaEsperada = crypto.createHmac('sha256', JWT_SECRET).update(`${header}.${body}`).digest();
  const firmaRecibida = Buffer.from(firma, 'base64url');

  if (firmaEsperada.length !== firmaRecibida.length || !crypto.timingSafeEqual(firmaEsperada, firmaRecibida)) {
    return res.status(401).json({ detail: 'Firma de token inválida' });
  }

  try {
    const payload = JSON.parse(Buffer.from(body, 'base64url').toString('utf8'));
    if (!payload || typeof payload !== 'object' || !payload.sub || !payload.exp) {
      return res.status(401).json({ detail: 'Payload de token inválido' });
    }
    if (payload.exp <= Math.floor(Date.now() / 1000)) {
      return res.status(401).json({ detail: 'Token expirado, inicia sesión nuevamente' });
    }
    req.usuario = payload;
    next();
  } catch {
    return res.status(401).json({ detail: 'Payload de token ilegible' });
  }
}

function usuarioPublico(row) {
  return {
    id: row.id,
    nombre: row.nombre,
    correo: row.correo,
    rol: row.rol,
    telefono: row.telefono || null,
    empresa: row.empresa || null
  };
}

function fechaHoy() {
  const d = new Date();
  const dia = String(d.getDate()).padStart(2, '0');
  const mes = String(d.getMonth() + 1).padStart(2, '0');
  return `${dia}-${mes}-${d.getFullYear()}`;
}

// Semilla de órdenes
const count = db.prepare('SELECT COUNT(*) AS total FROM ordenes').get().total;
if (count === 0) {
  const insert = db.prepare('INSERT INTO ordenes VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
  insert.run('101', 'EQ-550', 'CLI-01', '10-10-2026', 'COTIZADO_PENDIENTE', 'Falla en tarjeta de video', 45000.0, 'Limpieza profunda');
  insert.run('102', 'EQ-720', 'CLI-01', '14-10-2026', 'INGRESADO', 'Revisión general de batería', 0.0, '');
}

// Semilla de 4 usuarios (solo hashea si el correo aún no existe)
const buscarUsuarioCorreo = db.prepare('SELECT * FROM usuarios WHERE correo = ?');
const seedUsuario = db.prepare(
  'INSERT INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
);
[
  ['USR-CLI-01', 'Cliente Demo', 'cliente@cliente.com', 'CLIENTE', 'cliente123'],
  ['USR-REC-01', 'Recepcionista Demo', 'recepcion@recepcion.com', 'RECEPCIONISTA', 'recepcion123'],
  ['USR-TEC-01', 'Técnico Demo', 'tecnico@tecnico.com', 'TECNICO', 'tecnico123'],
  ['USR-ADM-01', 'Admin Demo', 'admin@admin.com', 'ADMINISTRADOR', 'admin123']
].forEach(([id, nombre, correo, rol, clave]) => {
  if (!buscarUsuarioCorreo.get(correo)) {
    const salt = crypto.randomBytes(16).toString('hex');
    seedUsuario.run(id, nombre, correo, rol, '', 'MCmovil Care', salt, crearHash(clave, salt));
  }
});

// --- AUTENTICACIÓN PÚBLICA ---

app.post('/api/auth/login', (req, res) => {
  const { correo = '', clave = '' } = req.body || {};
  const correoLimpio = String(correo).trim().toLowerCase();
  const row = buscarUsuarioCorreo.get(correoLimpio);

  if (row && row.claveHash === 'GOOGLE_SSO') {
    return res.status(401).json({
      detail: 'Esta cuenta está vinculada a Google. Usa "Continuar con Google".'
    });
  }

  if (!row || !verificarClave(String(clave), row.salt, row.claveHash)) {
    return res.status(401).json({ detail: 'Correo o contraseña inválidos' });
  }

  res.json({
    token: firmarJwt({ sub: row.id, rol: row.rol, correo: row.correo }),
    usuario: usuarioPublico(row)
  });
});

app.post('/api/auth/registro', (req, res) => {
  const { nombre = '', correo = '', clave = '', rol = 'CLIENTE', telefono = '', empresa = '' } = req.body || {};
  const nombreLimpio = String(nombre).trim();
  const correoLimpio = String(correo).trim().toLowerCase();
  // Nota: en producción real se forzaría 'CLIENTE' en registro público
  const rolFinal = ROLES_VALIDOS.has(String(rol).toUpperCase()) ? String(rol).toUpperCase() : 'CLIENTE';

  if (nombreLimpio.length < 3 || !correoLimpio.includes('@') || String(clave).length < 6) {
    return res.status(400).json({ detail: 'Datos de registro inválidos (clave mín. 6 caracteres)' });
  }

  if (buscarUsuarioCorreo.get(correoLimpio)) {
    return res.status(409).json({ detail: 'El correo ya está registrado' });
  }

  const id = 'USR-' + crypto.randomUUID().slice(0, 8).toUpperCase();
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crearHash(String(clave), salt);

  db.prepare(
    'INSERT INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
  ).run(id, nombreLimpio, correoLimpio, rolFinal, String(telefono || ''), String(empresa || ''), salt, hash);

  const creado = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  res.status(201).json({
    token: firmarJwt({ sub: creado.id, rol: creado.rol, correo: creado.correo }),
    usuario: usuarioPublico(creado)
  });
});

app.post('/api/auth/google', async (req, res, next) => {
  try {
    const idToken = String((req.body || {}).idToken || '').trim();
    if (!idToken) {
      return res.status(400).json({ detail: 'idToken requerido' });
    }

    let googleResp;
    try {
      googleResp = await fetch(
        `https://oauth2.googleapis.com/tokeninfo?id_token=${encodeURIComponent(idToken)}`
      );
    } catch {
      return res.status(502).json({ detail: 'No se pudo validar el token con Google' });
    }

    if (!googleResp.ok) {
      return res.status(401).json({ detail: 'Token de Google inválido o expirado' });
    }

    const info = await googleResp.json();
    const emailVerificado = info.email_verified === true || info.email_verified === 'true';
    if (info.aud !== GOOGLE_WEB_CLIENT_ID || !info.email || !emailVerificado) {
      return res.status(401).json({ detail: 'Token de Google no autorizado para esta aplicación' });
    }

    const correo = String(info.email).trim().toLowerCase();
    let row = buscarUsuarioCorreo.get(correo);
    if (!row) {
      const id = 'GOOGLE-' + crypto.createHash('sha256').update(correo).digest('hex').slice(0, 8).toUpperCase();
      const nombre = String(info.name || correo.split('@')[0]).trim();
      db.prepare(
        'INSERT INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
      ).run(id, nombre, correo, 'CLIENTE', '', '', '', 'GOOGLE_SSO');
      row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
    }

    res.json({
      token: firmarJwt({ sub: row.id, rol: row.rol, correo: row.correo }),
      usuario: usuarioPublico(row)
    });
  } catch (err) {
    next(err);
  }
});

app.post('/api/auth/recuperar-clave/codigo', (req, res) => {
  const correoLimpio = String((req.body || {}).correo || '').trim().toLowerCase();
  const row = buscarUsuarioCorreo.get(correoLimpio);
  if (!row) {
    return res.status(404).json({ detail: 'No existe cuenta para ese correo' });
  }
  if (row.claveHash === 'GOOGLE_SSO') {
    return res.status(400).json({ detail: 'Esta cuenta usa Google Sign-In; gestiona tu clave en Google' });
  }

  const codigo = String(crypto.randomInt(100000, 1000000));
  codigosRecuperacion.set(correoLimpio, {
    codigo,
    expira: Date.now() + 10 * 60 * 1000
  });

  res.json({
    mensaje: 'Código temporal generado (simulación académica)',
    codigoSimulado: codigo
  });
});

app.post('/api/auth/recuperar-clave', (req, res) => {
  const body = req.body || {};
  const correoLimpio = String(body.correo || '').trim().toLowerCase();
  const codigo = String(body.codigo || '').trim();
  const nuevaClave = String(body.nuevaClave || '');

  const row = buscarUsuarioCorreo.get(correoLimpio);
  if (!row || row.claveHash === 'GOOGLE_SSO') {
    return res.status(400).json({ detail: 'No es posible cambiar la contraseña de esta cuenta' });
  }

  const registro = codigosRecuperacion.get(correoLimpio);
  if (!registro || registro.expira < Date.now() || registro.codigo !== codigo) {
    return res.status(400).json({ detail: 'Código inválido o expirado' });
  }
  if (nuevaClave.length < 6) {
    return res.status(400).json({ detail: 'La nueva contraseña debe tener al menos 6 caracteres' });
  }

  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crearHash(nuevaClave, salt);
  db.prepare('UPDATE usuarios SET salt = ?, claveHash = ? WHERE correo = ?').run(salt, hash, correoLimpio);
  codigosRecuperacion.delete(correoLimpio);

  res.json({ mensaje: 'Contraseña actualizada correctamente' });
});

// --- PERFIL DE USUARIO (PROTEGIDO CON JWT) ---

app.get('/api/usuarios/:id', requerirAuth, (req, res) => {
  const { id } = req.params;
  if (req.usuario.sub !== id && req.usuario.rol !== 'ADMINISTRADOR') {
    return res.status(403).json({ detail: 'No autorizado para ver este perfil' });
  }

  const row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  if (!row) return res.status(404).json({ detail: 'Usuario no encontrado' });
  res.json(usuarioPublico(row));
});

app.put('/api/usuarios/:id', requerirAuth, (req, res) => {
  const { id } = req.params;
  if (req.usuario.sub !== id && req.usuario.rol !== 'ADMINISTRADOR') {
    return res.status(403).json({ detail: 'No autorizado para modificar este perfil' });
  }

  const row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  if (!row) return res.status(404).json({ detail: 'Usuario no encontrado' });

  const body = req.body || {};
  const nombre = String(body.nombre ?? row.nombre).trim();
  const correo = String(body.correo ?? row.correo).trim().toLowerCase();
  const telefono = String(body.telefono ?? row.telefono ?? '').trim();
  const empresa = String(body.empresa ?? row.empresa ?? '').trim();

  if (nombre.length < 3 || !correo.includes('@')) {
    return res.status(400).json({ detail: 'Nombre o correo inválido' });
  }

  let salt = row.salt;
  let claveHash = row.claveHash;
  const nuevaClave = typeof body.nuevaClave === 'string' ? body.nuevaClave.trim() : '';

  if (nuevaClave.length > 0) {
    if (row.claveHash === 'GOOGLE_SSO') {
      return res.status(400).json({ detail: 'Las cuentas de Google gestionan su contraseña en Google' });
    }
    if (!verificarClave(String(body.claveActual || '').trim(), row.salt, row.claveHash)) {
      return res.status(401).json({ detail: 'La contraseña actual no es correcta' });
    }
    if (nuevaClave.length < 6) {
      return res.status(400).json({ detail: 'La nueva contraseña debe tener al menos 6 caracteres' });
    }
    salt = crypto.randomBytes(16).toString('hex');
    claveHash = crearHash(nuevaClave, salt);
  }

  try {
    db.prepare(
      'UPDATE usuarios SET nombre = ?, correo = ?, telefono = ?, empresa = ?, salt = ?, claveHash = ? WHERE id = ?'
    ).run(nombre, correo, telefono, empresa, salt, claveHash, id);
  } catch (err) {
    if (err.errcode === 2067 || String(err.message).includes('UNIQUE')) {
      return res.status(409).json({ detail: 'Otro usuario ya utiliza este correo' });
    }
    throw err;
  }

  const actualizado = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  res.json(usuarioPublico(actualizado));
});

// --- ENDPOINTS CRUD ÓRDENES ---

app.get('/api/ordenes', (req, res) => {
  const rows = db.prepare('SELECT * FROM ordenes').all();
  res.json(rows);
});

app.post('/api/ordenes', requerirAuth, (req, res) => {
  const body = req.body || {};
  const equipoId = String(body.equipoId || '').trim();
  const clienteId = String(body.clienteId || req.usuario.sub || 'CLI-01').trim() || 'CLI-01';
  const fechaIngreso = String(body.fechaIngreso || '').trim() || fechaHoy();
  const estado = String(body.estado || 'INGRESADO').trim().toUpperCase();
  const diagnostico = String(body.diagnostico || '').trim();

  if (!equipoId || !diagnostico) {
    return res.status(400).json({ detail: 'equipoId y diagnostico son obligatorios' });
  }
  if (!ESTADOS_VALIDOS.has(estado)) {
    return res.status(400).json({ detail: 'Estado de orden inválido' });
  }

  const nuevoId = crypto.randomUUID().slice(0, 6).toUpperCase();
  db.prepare(
    'INSERT INTO ordenes (id, equipoId, clienteId, fechaIngreso, estado, diagnostico) VALUES (?, ?, ?, ?, ?, ?)'
  ).run(nuevoId, equipoId, clienteId, fechaIngreso, estado, diagnostico);

  const creada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(nuevoId);
  res.status(201).json(creada);
});

app.post('/api/ordenes/:id/cotizacion', requerirAuth, (req, res) => {
  const { id } = req.params;
  const body = req.body || {};
  const diagnostico = String(body.diagnostico || '').trim();
  const montoTotal = Number(body.montoTotal);
  const detalleServicios = String(body.detallesServicios ?? body.detalleServicios ?? '').trim();

  if (!diagnostico || !Number.isFinite(montoTotal) || montoTotal <= 0) {
    return res.status(400).json({ detail: 'diagnostico obligatorio y montoTotal debe ser mayor a 0' });
  }

  const resultado = db.prepare(
    "UPDATE ordenes SET diagnostico = ?, montoTotal = ?, detalleServicios = ?, estado = 'COTIZADO_PENDIENTE' WHERE id = ?"
  ).run(diagnostico, montoTotal, detalleServicios, id);

  if (resultado.changes === 0) {
    return res.status(404).json({ detail: 'Orden no encontrada' });
  }

  const actualizada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(id);
  res.json(actualizada);
});

app.put('/api/ordenes/:id/estado', requerirAuth, (req, res) => {
  const { id } = req.params;
  const nuevoEstado = String((req.body || {}).nuevoEstado || '').trim().toUpperCase();

  if (!ESTADOS_VALIDOS.has(nuevoEstado)) {
    return res.status(400).json({ detail: 'Estado de orden inválido' });
  }

  const estadoFinal = nuevoEstado === 'APROBADO' ? 'EN_REPARACION' : nuevoEstado;
  const resultado = db.prepare('UPDATE ordenes SET estado = ? WHERE id = ?').run(estadoFinal, id);

  if (resultado.changes === 0) {
    return res.status(404).json({ detail: 'Orden no encontrada' });
  }

  const actualizada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(id);
  res.json(actualizada);
});

app.delete('/api/ordenes/:id', requerirAuth, (req, res) => {
  const { id } = req.params;
  const resultado = db.prepare('DELETE FROM ordenes WHERE id = ?').run(id);

  if (resultado.changes === 0) {
    return res.status(404).json({ detail: 'Orden no encontrada' });
  }

  res.status(204).end();
});

app.use((req, res) => {
  res.status(404).json({ detail: 'Ruta no encontrada' });
});

app.use((err, req, res, next) => {
  if (err.type === 'entity.parse.failed' || err.status === 400) {
    return res.status(400).json({ detail: 'JSON inválido en la solicitud' });
  }
  console.error(err);
  res.status(500).json({ detail: 'Error interno del servidor' });
});

const PORT = Number(process.env.PORT) || 8080;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`MCmovil backend escuchando en http://0.0.0.0:${PORT}`);
});
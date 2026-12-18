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

const ROLES_VALIDOS = new Set(['CLIENTE', 'RECEPCIONISTA', 'TECNICO', 'ADMINISTRADOR']);
const codigosRecuperacion = new Map();

function crearHash(clave, salt) {
  return crypto.scryptSync(clave, salt, 32).toString('hex');
}

function verificarClave(clave, salt, hashGuardado) {
  const hashIngresado = Buffer.from(crearHash(clave, salt), 'hex');
  const hashAlmacenado = Buffer.from(hashGuardado, 'hex');
  return hashIngresado.length === hashAlmacenado.length &&
    crypto.timingSafeEqual(hashIngresado, hashAlmacenado);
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

// Semilla de órdenes
const count = db.prepare('SELECT COUNT(*) AS total FROM ordenes').get().total;
if (count === 0) {
  const insert = db.prepare('INSERT INTO ordenes VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
  insert.run('101', 'EQ-550', 'CLI-01', '10-10-2026', 'COTIZADO_PENDIENTE', 'Falla en tarjeta de video', 45000.0, 'Limpieza profunda');
  insert.run('102', 'EQ-720', 'CLI-01', '14-10-2026', 'INGRESADO', 'Revisión general de batería', 0.0, '');
}

// Semilla de 4 usuarios (uno por rol)
const seedUsuario = db.prepare(
  'INSERT OR IGNORE INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
);
[
  ['USR-CLI-01', 'Cliente Demo', 'cliente@cliente.com', 'CLIENTE', 'cliente123'],
  ['USR-REC-01', 'Recepcionista Demo', 'recepcion@recepcion.com', 'RECEPCIONISTA', 'recepcion123'],
  ['USR-TEC-01', 'Técnico Demo', 'tecnico@tecnico.com', 'TECNICO', 'tecnico123'],
  ['USR-ADM-01', 'Admin Demo', 'admin@admin.com', 'ADMINISTRADOR', 'admin123']
].forEach(([id, nombre, correo, rol, clave]) => {
  const salt = crypto.randomBytes(16).toString('hex');
  seedUsuario.run(id, nombre, correo, rol, '', 'MCmovil Care', salt, crearHash(clave, salt));
});

// --- AUTENTICACIÓN Y PERFIL ---

app.post('/api/auth/login', (req, res) => {
  const { correo = '', clave = '' } = req.body;
  const correoLimpio = String(correo).trim().toLowerCase();
  const row = db.prepare('SELECT * FROM usuarios WHERE correo = ?').get(correoLimpio);

  if (!row || !verificarClave(String(clave), row.salt, row.claveHash)) {
    return res.status(401).json({ detail: 'Correo o contraseña inválidos' });
  }

  res.json({
    token: 'jwt-token-mcmovil-2026',
    usuario: usuarioPublico(row)
  });
});

app.post('/api/auth/registro', (req, res) => {
  const { nombre = '', correo = '', clave = '', rol = 'CLIENTE', telefono = '', empresa = '' } = req.body;
  const nombreLimpio = String(nombre).trim();
  const correoLimpio = String(correo).trim().toLowerCase();
  const rolFinal = ROLES_VALIDOS.has(String(rol).toUpperCase()) ? String(rol).toUpperCase() : 'CLIENTE';

  if (nombreLimpio.length < 3 || !correoLimpio.includes('@') || String(clave).length < 6) {
    return res.status(400).json({ detail: 'Datos de registro inválidos (clave mín. 6 caracteres)' });
  }

  const existe = db.prepare('SELECT id FROM usuarios WHERE correo = ?').get(correoLimpio);
  if (existe) return res.status(409).json({ detail: 'El correo ya está registrado' });

  const id = 'USR-' + crypto.randomUUID().slice(0, 8).toUpperCase();
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crearHash(String(clave), salt);

  db.prepare(
    'INSERT INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
  ).run(id, nombreLimpio, correoLimpio, rolFinal, String(telefono || ''), String(empresa || ''), salt, hash);

  const creado = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  res.status(201).json({
    token: 'jwt-token-mcmovil-2026',
    usuario: usuarioPublico(creado)
  });
});

app.post('/api/auth/recuperar-clave/codigo', (req, res) => {
  const correoLimpio = String(req.body.correo || '').trim().toLowerCase();
  const row = db.prepare('SELECT id FROM usuarios WHERE correo = ?').get(correoLimpio);
  if (!row) return res.status(404).json({ detail: 'No existe cuenta para ese correo' });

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
  const correoLimpio = String(req.body.correo || '').trim().toLowerCase();
  const codigo = String(req.body.codigo || '').trim();
  const nuevaClave = String(req.body.nuevaClave || '');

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

app.get('/api/usuarios/:id', (req, res) => {
  const row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(req.params.id);
  if (!row) return res.status(404).json({ detail: 'Usuario no encontrado' });
  res.json(usuarioPublico(row));
});

app.put('/api/usuarios/:id', (req, res) => {
  const { id } = req.params;
  const row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  if (!row) return res.status(404).json({ detail: 'Usuario no encontrado' });

  const nombre = String(req.body.nombre ?? row.nombre).trim();
  const correo = String(req.body.correo ?? row.correo).trim().toLowerCase();
  const telefono = String(req.body.telefono ?? row.telefono ?? '').trim();
  const empresa = String(req.body.empresa ?? row.empresa ?? '').trim();

  if (nombre.length < 3 || !correo.includes('@')) {
    return res.status(400).json({ detail: 'Nombre o correo inválido' });
  }

  let salt = row.salt;
  let claveHash = row.claveHash;
  if (req.body.nuevaClave) {
    if (!verificarClave(String(req.body.claveActual || ''), row.salt, row.claveHash)) {
      return res.status(401).json({ detail: 'Contraseña actual incorrecta' });
    }
    if (String(req.body.nuevaClave).length < 6) {
      return res.status(400).json({ detail: 'La nueva contraseña debe tener al menos 6 caracteres' });
    }
    salt = crypto.randomBytes(16).toString('hex');
    claveHash = crearHash(String(req.body.nuevaClave), salt);
  }

  db.prepare(
    'UPDATE usuarios SET nombre = ?, correo = ?, telefono = ?, empresa = ?, salt = ?, claveHash = ? WHERE id = ?'
  ).run(nombre, correo, telefono, empresa, salt, claveHash, id);

  const actualizado = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  res.json(usuarioPublico(actualizado));
});

// --- ENDPOINTS CRUD ÓRDENES ---

app.get('/api/ordenes', (req, res) => {
  const rows = db.prepare('SELECT * FROM ordenes').all();
  res.json(rows);
});

app.post('/api/ordenes', (req, res) => {
  const { equipoId, clienteId = 'CLI-01', fechaIngreso, estado = 'INGRESADO', diagnostico } = req.body;
  const nuevoId = crypto.randomUUID().slice(0, 6).toUpperCase();

  db.prepare(
    'INSERT INTO ordenes (id, equipoId, clienteId, fechaIngreso, estado, diagnostico) VALUES (?, ?, ?, ?, ?, ?)'
  ).run(nuevoId, equipoId, clienteId, fechaIngreso, estado, diagnostico);

  const creada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(nuevoId);
  res.status(201).json(creada);
});

app.post('/api/ordenes/:id/cotizacion', (req, res) => {
  const { id } = req.params;
  const { diagnostico, montoTotal, detallesServicios } = req.body;

  db.prepare(
    "UPDATE ordenes SET diagnostico = ?, montoTotal = ?, detalleServicios = ?, estado = 'COTIZADO_PENDIENTE' WHERE id = ?"
  ).run(diagnostico, montoTotal, detallesServicios, id);

  const actualizada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(id);
  if (!actualizada) return res.status(404).json({ detail: 'Orden no encontrada' });
  res.json(actualizada);
});

app.put('/api/ordenes/:id/estado', (req, res) => {
  const { id } = req.params;
  const { nuevoEstado } = req.body;
  const estadoFinal = nuevoEstado === 'APROBADO' ? 'EN_REPARACION' : nuevoEstado;

  db.prepare('UPDATE ordenes SET estado = ? WHERE id = ?').run(estadoFinal, id);

  const actualizada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(id);
  if (!actualizada) return res.status(404).json({ detail: 'Orden no encontrada' });
  res.json(actualizada);
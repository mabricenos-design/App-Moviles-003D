const express = require('express');
const cors = require('cors');
const crypto = require('crypto');
const { DatabaseSync } = require('node:sqlite');

const app = express();
app.use(cors());
app.use(express.json());

// Base de datos SQLite persistente en archivo local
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
  )
`);

// Datos iniciales si la tabla está vacía
const count = db.prepare('SELECT COUNT(*) AS total FROM ordenes').get().total;
if (count === 0) {
  const insert = db.prepare(
    'INSERT INTO ordenes VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
  );
  insert.run('101', 'EQ-550', 'CLI-01', '10-10-2026', 'COTIZADO_PENDIENTE', 'Falla en tarjeta de video', 45000.0, 'Limpieza profunda');
  insert.run('102', 'EQ-720', 'CLI-01', '14-10-2026', 'INGRESADO', 'Revisión general de batería', 0.0, '');
}

// --- ENDPOINTS CRUD (100% compatibles con ApiService.kt) ---

app.post('/api/auth/login', (req, res) => {
  const { correo = '' } = req.body;
  const rol = correo.toLowerCase().includes('tecnico') ? 'TECNICO' : 'CLIENTE';
  res.json({
    token: 'jwt-token-mcmovil-2026',
    usuarioId: 'USR-01',
    rol,
    mensaje: 'Login exitoso'
  });
});

app.get('/api/ordenes', (req, res) => {
  const rows = db.prepare('SELECT * FROM ordenes').all();
  res.json(rows);
});

app.get('/api/usuarios/:id', (req, res) => {
  res.json({ id: req.params.id, nombre: 'Usuario MCmovil', correo: 'usuario@mcmovil.cl' });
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
});

app.delete('/api/ordenes/:id', (req, res) => {
  db.prepare('DELETE FROM ordenes WHERE id = ?').run(req.params.id);
  res.json({ mensaje: 'Orden eliminada' });
});

const PORT = 8080;
app.listen(PORT, '0.0.0.0', () => {
  console.log(`✅ Microservicio MCmovil Care activo en http://localhost:${PORT}/api/`);
});
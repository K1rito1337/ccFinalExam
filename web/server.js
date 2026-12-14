import './src/config/env.js';
import express from 'express';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import itemsRouter from './src/routes/items.routes.js';
import { pool } from './src/config/database.js';

const app = express();
const port = Number(process.env.PORT || 3000);
const currentFile = fileURLToPath(import.meta.url);
const currentDirectory = path.dirname(currentFile);

app.use(express.json({ limit: '100kb' }));
app.use(express.static(path.join(currentDirectory, 'public')));
app.use('/items', itemsRouter);

app.use((error, request, response, next) => {
  if (response.headersSent) {
    return next(error);
  }

  const status = Number(error.statusCode) || (error instanceof SyntaxError ? 400 : 500);
  if (status >= 500) {
    console.error(error);
  }

  response.status(status).json({
    error: status >= 500 ? 'Internal server error' : error.message
  });
});

const server = app.listen(port, () => {
  console.log(`LMS learning materials app is available at http://localhost:${port}`);
});

function shutdown() {
  server.close(async () => {
    await pool.end();
    process.exit(0);
  });
}

process.on('SIGINT', shutdown);
process.on('SIGTERM', shutdown);

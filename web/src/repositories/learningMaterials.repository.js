import { pool } from '../config/database.js';

const selectedColumns = 'id, course_id AS "courseId", title, description, type, resource_url AS "resourceUrl"';

export async function findAll() {
  const result = await pool.query(
    `SELECT ${selectedColumns} FROM learning_materials ORDER BY course_id, title`
  );
  return result.rows;
}

export async function findById(id) {
  const result = await pool.query(
    `SELECT ${selectedColumns} FROM learning_materials WHERE id = $1`,
    [id]
  );
  return result.rows[0] ?? null;
}

export async function insert(material) {
  const result = await pool.query(
    `INSERT INTO learning_materials (id, course_id, title, description, type, resource_url)
     VALUES ($1, $2, $3, $4, $5, $6)
     RETURNING ${selectedColumns}`,
    [material.id, material.courseId, material.title, material.description,
      material.type, material.resourceUrl]
  );
  return result.rows[0];
}

export async function replace(id, material) {
  const result = await pool.query(
    `UPDATE learning_materials
     SET course_id = $1, title = $2, description = $3, type = $4, resource_url = $5
     WHERE id = $6
     RETURNING ${selectedColumns}`,
    [material.courseId, material.title, material.description, material.type,
      material.resourceUrl, id]
  );
  return result.rows[0] ?? null;
}

export async function remove(id) {
  const result = await pool.query(
    'DELETE FROM learning_materials WHERE id = $1 RETURNING id',
    [id]
  );
  return result.rowCount > 0;
}

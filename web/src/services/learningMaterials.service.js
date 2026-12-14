import { randomUUID } from 'node:crypto';
import * as materialsRepository from '../repositories/learningMaterials.repository.js';

export class AppError extends Error {
  constructor(message, statusCode) {
    super(message);
    this.name = 'AppError';
    this.statusCode = statusCode;
  }
}

export async function listMaterials() {
  return materialsRepository.findAll();
}

export async function getMaterial(id) {
  const material = await materialsRepository.findById(id);
  if (!material) {
    throw new AppError('Learning material not found.', 404);
  }
  return material;
}

export async function createMaterial(input) {
  const material = validateInput(input);
  return materialsRepository.insert({ id: randomUUID(), ...material });
}

export async function updateMaterial(id, input) {
  const material = validateInput(input);
  const updatedMaterial = await materialsRepository.replace(id, material);
  if (!updatedMaterial) {
    throw new AppError('Learning material not found.', 404);
  }
  return updatedMaterial;
}

export async function deleteMaterial(id) {
  const deleted = await materialsRepository.remove(id);
  if (!deleted) {
    throw new AppError('Learning material not found.', 404);
  }
}

function validateInput(input) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) {
    throw new AppError('A JSON object is required.', 400);
  }

  const courseId = typeof input.courseId === 'string' ? input.courseId.trim() : '';
  const title = typeof input.title === 'string' ? input.title.trim() : '';
  const description = input.description ?? '';
  const type = typeof input.type === 'string' ? input.type.trim().toUpperCase() : '';
  const resourceUrl = typeof input.resourceUrl === 'string' ? input.resourceUrl.trim() : '';

  if (!courseId) {
    throw new AppError('Course ID is required.', 400);
  }
  if (courseId.length > 100) {
    throw new AppError('Course ID must be 100 characters or fewer.', 400);
  }
  if (!title) {
    throw new AppError('Title is required.', 400);
  }
  if (title.length > 200) {
    throw new AppError('Title must be 200 characters or fewer.', 400);
  }
  if (typeof description !== 'string') {
    throw new AppError('Description must be text.', 400);
  }
  if (!['PDF', 'VIDEO', 'ARTICLE', 'PRESENTATION', 'LINK'].includes(type)) {
    throw new AppError('Type must be PDF, VIDEO, ARTICLE, PRESENTATION, or LINK.', 400);
  }
  if (!resourceUrl) {
    throw new AppError('Resource URL is required.', 400);
  }
  try {
    const parsedUrl = new URL(resourceUrl);
    if (!['http:', 'https:'].includes(parsedUrl.protocol)) {
      throw new Error('unsupported protocol');
    }
  } catch {
    throw new AppError('Resource URL must be a valid HTTP or HTTPS URL.', 400);
  }

  return { courseId, title, description: description.trim(), type, resourceUrl };
}

import * as materialsService from '../services/learningMaterials.service.js';

const handle = (action) => (request, response, next) => {
  Promise.resolve(action(request, response)).catch(next);
};

export const list = handle(async (request, response) => {
  response.json(await materialsService.listMaterials());
});

export const getById = handle(async (request, response) => {
  response.json(await materialsService.getMaterial(request.params.id));
});

export const create = handle(async (request, response) => {
  const material = await materialsService.createMaterial(request.body);
  response.status(201).json(material);
});

export const update = handle(async (request, response) => {
  const material = await materialsService.updateMaterial(request.params.id, request.body);
  response.json(material);
});

export const remove = handle(async (request, response) => {
  await materialsService.deleteMaterial(request.params.id);
  response.status(204).end();
});

import { Router } from 'express';
import * as itemsController from '../controllers/learningMaterials.controller.js';

const router = Router();

router.get('/', itemsController.list);
router.get('/:id', itemsController.getById);
router.post('/', itemsController.create);
router.put('/:id', itemsController.update);
router.delete('/:id', itemsController.remove);

export default router;

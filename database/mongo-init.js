db = db.getSiblingDB('lms_db');
if (!db.getCollectionNames().includes('learningMaterials')) {
    db.createCollection('learningMaterials');
}
db.learningMaterials.createIndex({ id: 1 }, { unique: true });

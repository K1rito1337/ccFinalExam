const form = document.querySelector('#item-form');
const formTitle = document.querySelector('#form-title');
const materialIdInput = document.querySelector('#material-id');
const courseIdInput = document.querySelector('#course-id');
const titleInput = document.querySelector('#title');
const descriptionInput = document.querySelector('#description');
const typeInput = document.querySelector('#type');
const resourceUrlInput = document.querySelector('#resource-url');
const submitButton = document.querySelector('#submit-button');
const cancelEditButton = document.querySelector('#cancel-edit');
const refreshButton = document.querySelector('#refresh-button');
const formMessage = document.querySelector('#form-message');
const itemList = document.querySelector('#item-list');
const itemCount = document.querySelector('#item-count');

form.addEventListener('submit', saveMaterial);
cancelEditButton.addEventListener('click', resetForm);
refreshButton.addEventListener('click', loadMaterials);
itemList.addEventListener('click', handleListClick);

loadMaterials();

async function loadMaterials() {
  refreshButton.disabled = true;
  try {
    const materials = await request('/items');
    renderMaterials(materials);
  } catch (error) {
    itemList.replaceChildren(makeMessage(error.message, true));
    itemCount.textContent = '0';
  } finally {
    refreshButton.disabled = false;
  }
}

async function saveMaterial(event) {
  event.preventDefault();
  showFormMessage('');

  const id = materialIdInput.value;
  const material = {
    courseId: courseIdInput.value,
    title: titleInput.value,
    description: descriptionInput.value,
    type: typeInput.value,
    resourceUrl: resourceUrlInput.value
  };

  submitButton.disabled = true;
  try {
    await request(id ? `/items/${encodeURIComponent(id)}` : '/items', {
      method: id ? 'PUT' : 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(material)
    });
    showFormMessage(id ? 'Изменения сохранены.' : 'Материал добавлен.');
    resetForm(false);
    await loadMaterials();
  } catch (error) {
    showFormMessage(error.message, true);
  } finally {
    submitButton.disabled = false;
  }
}

async function handleListClick(event) {
  const button = event.target.closest('button[data-action]');
  if (!button) return;

  const card = button.closest('[data-id]');
  const id = card.dataset.id;
  try {
    if (button.dataset.action === 'edit') {
      const material = await request(`/items/${encodeURIComponent(id)}`);
      materialIdInput.value = material.id;
      courseIdInput.value = material.courseId;
      titleInput.value = material.title;
      descriptionInput.value = material.description ?? '';
      typeInput.value = material.type;
      resourceUrlInput.value = material.resourceUrl;
      formTitle.textContent = 'Редактирование материала';
      submitButton.textContent = 'Сохранить изменения';
      cancelEditButton.classList.remove('hidden');
      showFormMessage('');
      titleInput.focus();
      window.scrollTo({ top: 0, behavior: 'smooth' });
      return;
    }

    if (button.dataset.action === 'delete') {
      const title = card.querySelector('.material-title').textContent;
      if (!window.confirm(`Удалить материал «${title}»?`)) return;
      button.disabled = true;
      await request(`/items/${encodeURIComponent(id)}`, { method: 'DELETE' });
      await loadMaterials();
    }
  } catch (error) {
    itemList.prepend(makeMessage(error.message, true));
    button.disabled = false;
  }
}

function renderMaterials(materials) {
  itemCount.textContent = String(materials.length);
  if (materials.length === 0) {
    itemList.replaceChildren(makeMessage('Пока нет материалов. Добавьте первый материал с помощью формы выше.'));
    return;
  }

  const rows = materials.map((material) => {
    const row = document.createElement('tr');
    row.className = 'material-row';
    row.dataset.id = material.id;

    const courseCell = document.createElement('td');
    courseCell.className = 'material-course';
    courseCell.textContent = material.courseId;

    const titleCell = document.createElement('td');
    titleCell.className = 'material-title';
    titleCell.textContent = material.title;

    const descriptionCell = document.createElement('td');
    descriptionCell.className = 'material-description';
    descriptionCell.textContent = material.description || 'Описание не указано.';

    const typeCell = document.createElement('td');
    const typeBadge = document.createElement('span');
    typeBadge.className = 'material-type';
    typeBadge.textContent = typeLabel(material.type);
    typeCell.append(typeBadge);

    const resourceCell = document.createElement('td');
    const resourceLink = document.createElement('a');
    resourceLink.className = 'resource-link';
    resourceLink.href = material.resourceUrl;
    resourceLink.target = '_blank';
    resourceLink.rel = 'noopener noreferrer';
    resourceLink.textContent = 'Открыть';
    resourceLink.setAttribute('aria-label', `Открыть материал: ${material.title}`);
    resourceCell.append(resourceLink);

    const actionsCell = document.createElement('td');
    const actions = document.createElement('div');
    actions.className = 'row-actions';
    actions.append(
      makeActionButton('edit', 'Изменить'),
      makeActionButton('delete', 'Удалить', 'button-danger')
    );
    actionsCell.append(actions);

    row.append(courseCell, titleCell, typeCell, descriptionCell, resourceCell, actionsCell);
    return row;
  });
  itemList.replaceChildren(...rows);
}

function typeLabel(type) {
  const labels = {
    PDF: 'PDF-документ',
    VIDEO: 'Видео',
    ARTICLE: 'Статья',
    PRESENTATION: 'Презентация',
    LINK: 'Ссылка'
  };
  return labels[type] || type;
}

function makeActionButton(action, text, extraClass = '') {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = `button button-secondary ${extraClass}`.trim();
  button.dataset.action = action;
  button.textContent = text;
  return button;
}

function makeMessage(text, isError = false) {
  const row = document.createElement('tr');
  row.className = 'message-row';
  const cell = document.createElement('td');
  cell.colSpan = 6;
  cell.className = isError ? 'empty-state error' : 'empty-state';
  cell.textContent = text;
  row.append(cell);
  return row;
}

function resetForm(clearMessage = true) {
  form.reset();
  materialIdInput.value = '';
  formTitle.textContent = 'Новый материал';
  submitButton.textContent = 'Добавить материал';
  cancelEditButton.classList.add('hidden');
  if (clearMessage) showFormMessage('');
}

function showFormMessage(message, isError = false) {
  formMessage.textContent = message;
  formMessage.classList.toggle('error', isError);
}

async function request(url, options = {}) {
  const response = await fetch(url, options);
  if (response.status === 204) return null;
  const result = await response.json();
  if (!response.ok) {
    throw new Error(result.error || 'Не удалось выполнить запрос.');
  }
  return result;
}

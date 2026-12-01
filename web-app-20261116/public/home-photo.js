// Photos are visual references held only in this tab. No network or storage API is used.
import {homeArt} from './home-visuals.js';

export const MAX_PHOTO_BYTES = 10 * 1024 * 1024;
export function validatePhoto(file) {
  if (!file || !['image/jpeg', 'image/png', 'image/webp'].includes(file.type)) {
    throw new Error('Choose a JPG, PNG or WebP photo. For an HEIC photo, export it as JPG first.');
  }
  if (!file.size) throw new Error('That file is empty. Please choose another photo.');
  if (file.size > MAX_PHOTO_BYTES) throw new Error('Choose a photo smaller than 10 MB.');
}

async function preparePhoto(file) {
  validatePhoto(file);
  const url = URL.createObjectURL(file);
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const scale = Math.min(1, 1400 / Math.max(img.naturalWidth, img.naturalHeight));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(img.naturalWidth * scale));
    canvas.height = Math.max(1, Math.round(img.naturalHeight * scale));
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    // Re-encoding also keeps the original file's EXIF metadata out of the preview.
    return {src: canvas.toDataURL('image/jpeg', .86)};
  } finally {
    URL.revokeObjectURL(url);
  }
}

export function renderHomeReference(container, kind, photo, label = 'Home') {
  container.classList.toggle('has-home-photo', !!photo);
  if (!photo) {
    container.setAttribute('aria-hidden', 'true');
    container.innerHTML = homeArt(kind);
    return;
  }
  container.removeAttribute('aria-hidden');
  const image = document.createElement('img');
  image.src = photo.src;
  image.alt = `${label}: your selected property photo`;
  container.replaceChildren(image);
}

export function mountHomePhoto(container, {label = 'Your home', onChange = () => {}} = {}) {
  let photo = null, revision = 0;
  container.classList.add('home-photo');
  container.innerHTML = `<div class="photo-heading"><strong>Add a property photo</strong><span>Optional</span></div>
    <div class="photo-body"><div class="photo-preview" hidden></div><div class="photo-controls">
      <p class="photo-prompt">Keep the home you’re considering in view, then choose its type below.</p>
      <div class="photo-actions"><button type="button" class="photo-choose">Choose photo</button><button type="button" class="photo-camera">Take photo</button><button type="button" class="photo-remove" hidden>Remove</button></div>
      <input class="photo-file" type="file" accept="image/jpeg,image/png,image/webp" hidden>
      <input class="photo-capture" type="file" accept="image/jpeg,image/png,image/webp" capture="environment" hidden>
      <p class="photo-status" role="status" aria-live="polite"></p>
    </div></div>
    <p class="photo-privacy">Only in this tab; cleared on reload. Photos are for reference and do not affect the estimate.</p>`;
  const el = s => container.querySelector(s);
  el('.photo-file').setAttribute('aria-label', `Choose a photo for ${label}`);
  el('.photo-capture').setAttribute('aria-label', `Take a photo for ${label}`);
  el('.photo-choose').setAttribute('aria-label', `Choose photo for ${label}`);
  el('.photo-camera').setAttribute('aria-label', `Take photo for ${label}`);
  el('.photo-remove').setAttribute('aria-label', `Remove photo for ${label}`);
  function draw() {
    const preview = el('.photo-preview');
    preview.hidden = !photo;
    preview.replaceChildren();
    if (photo) {
      const img = document.createElement('img');
      img.src = photo.src;
      img.alt = `${label}: selected property photo`;
      preview.append(img);
    }
    el('.photo-remove').hidden = !photo;
    el('.photo-choose').textContent = photo ? 'Change photo' : 'Choose photo';
    el('.photo-prompt').textContent = photo ? 'Photo added. Select the home type and enter your unit’s floor area below.' : 'Keep the home you’re considering in view, then choose its type below.';
  }
  async function pick(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    const attempt = ++revision;
    el('.photo-status').textContent = 'Preparing photo…';
    el('.photo-status').classList.remove('photo-error');
    try {
      const prepared = await preparePhoto(file);
      if (attempt !== revision) return;
      photo = prepared;
      draw();
      el('.photo-status').textContent = 'Photo ready — choose the home type below.';
      onChange(photo);
    } catch (error) {
      if (attempt !== revision) return;
      el('.photo-status').textContent = error.message.includes('Choose') || error.message.includes('empty') ? error.message : 'This photo could not be opened. Try another JPG, PNG or WebP image.';
      el('.photo-status').classList.add('photo-error');
    }
  }
  el('.photo-choose').addEventListener('click', () => el('.photo-file').click());
  el('.photo-camera').addEventListener('click', () => el('.photo-capture').click());
  el('.photo-file').addEventListener('change', pick);
  el('.photo-capture').addEventListener('change', pick);
  el('.photo-remove').addEventListener('click', () => {
    revision++; photo = null; draw();
    el('.photo-status').textContent = 'Photo removed.';
    el('.photo-status').classList.remove('photo-error');
    onChange(null);
  });
  return {
    get: () => photo,
    set(value) {
      revision++; photo = value; draw();
      el('.photo-status').textContent = value ? 'Photo added from your estimate.' : '';
      el('.photo-status').classList.remove('photo-error');
      onChange(photo);
    }
  };
}

// Image previews stay in tab memory; classification uses the same-origin server endpoint.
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

export function mountHomePhoto(container, {label = 'Your home', onChange = () => {}, onConfirm = () => {}} = {}) {
  let photo = null, revision = 0, pending = null, configured = null;
  container.classList.add('home-photo');
  container.innerHTML = `<div class="photo-heading"><strong>Identify your home from a photo</strong><span>Optional</span></div>
    <div class="photo-body"><div class="photo-preview" hidden></div><div class="photo-controls">
      <p class="photo-prompt">Upload an exterior photo for an automatic home-type suggestion.</p>
      <div class="photo-actions"><button type="button" class="photo-choose">Choose photo</button><button type="button" class="photo-camera">Take photo</button><button type="button" class="photo-remove" hidden>Remove</button></div>
      <input class="photo-file" type="file" accept="image/jpeg,image/png,image/webp" hidden>
      <input class="photo-capture" type="file" accept="image/jpeg,image/png,image/webp" capture="environment" hidden>
      <p class="photo-status" role="status" aria-live="polite"></p><div class="photo-suggestion" hidden></div>
    </div></div>
    <p class="photo-privacy">When recognition is connected, uploading sends a resized photo to OpenAI for type recognition. Confirm the suggestion before it changes your estimate. HomePulse does not save photos; previews clear on reload. <a href="https://platform.openai.com/docs/guides/your-data" target="_blank" rel="noopener">Provider data policy</a>.</p>`;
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
    el('.photo-prompt').textContent = photo ? 'Review the photo suggestion and enter your own unit’s floor area below.' : 'Upload an exterior photo for an automatic home-type suggestion.';
  }
  fetch('/api/home-type', {cache:'no-store'}).then(r => r.ok ? r.json() : null).then(state => {
    if (!state || typeof state.configured !== 'boolean') return;
    configured = state.configured;
    if (!configured && !photo) {
      el('.photo-heading strong').textContent = 'Add a property photo';
      el('.photo-prompt').textContent = 'Automatic recognition is not connected yet. Add a reference photo and choose the home type below.';
    }
  }).catch(() => {});
  async function pick(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    const attempt = ++revision;
    pending?.abort(); pending = new AbortController();
    const controller = pending;
    el('.photo-suggestion').hidden = true; el('.photo-suggestion').replaceChildren();
    el('.photo-status').textContent = 'Preparing photo…';
    el('.photo-status').classList.remove('photo-error');
    try {
      const prepared = await preparePhoto(file);
      if (attempt !== revision) return;
      photo = prepared;
      draw();
      onChange(photo);
      if (configured === false) {
        el('.photo-status').textContent = 'Photo added for reference. Automatic recognition is not connected; choose the home type below.';
        return;
      }
      el('.photo-status').textContent = 'Identifying the home type…';
      const timeout = setTimeout(() => controller.abort(), 30_000);
      try {
        const result = await fetch('/api/home-type', {method:'POST', headers:{'Content-Type':'application/json'},
          body:JSON.stringify({image:photo.src}), signal:controller.signal});
        const suggestion = await result.json();
        if (attempt !== revision) return;
        if (!result.ok) throw new Error(suggestion.error?.message || 'Photo recognition is unavailable. Choose the home type below.');
        photo = {...photo, suggestion};
        showSuggestion(suggestion);
      } finally { clearTimeout(timeout); }

    } catch (error) {
      if (attempt !== revision) return;
      el('.photo-status').textContent = error.name === 'AbortError' ? 'Photo recognition timed out. Choose the home type below.' : (photo ? error.message : 'This photo could not be opened. Choose a JPG, PNG or WebP under 10 MB.');
      el('.photo-status').classList.add('photo-error');
    }
  }
  function showSuggestion(suggestion) {
    const labels = {1:'Mobile / manufactured home',2:'Detached house',3:'Attached house / townhouse',4:'Apartment · building with 2–4 apartments',5:'Apartment · building with 5+ apartments'};
    const area = el('.photo-suggestion'); area.replaceChildren(); area.hidden = true;
    el('.photo-status').textContent = suggestion.message;
    const choices = suggestion.category === 'apartment' ? [4,5] : suggestion.suggested_home_type ? [suggestion.suggested_home_type] : [];
    if (!choices.length) return;
    area.hidden = false;
    for (const kind of choices) {
      const button = document.createElement('button'); button.type = 'button';
      button.textContent = suggestion.category === 'apartment' ? labels[kind] : 'Use ' + labels[kind].toLowerCase();
      button.addEventListener('click', () => {
        onConfirm(kind); area.hidden = true;
        el('.photo-status').textContent = labels[kind] + ' confirmed. You can change it below.';
      });
      area.append(button);
    }
  }
  el('.photo-choose').addEventListener('click', () => el('.photo-file').click());
  el('.photo-camera').addEventListener('click', () => el('.photo-capture').click());
  el('.photo-file').addEventListener('change', pick);
  el('.photo-capture').addEventListener('change', pick);
  el('.photo-remove').addEventListener('click', () => {
    revision++; pending?.abort(); photo = null; draw(); el('.photo-suggestion').hidden = true;
    el('.photo-status').textContent = 'Photo removed.';
    el('.photo-status').classList.remove('photo-error');
    onChange(null);
  });
  return {
    get: () => photo,
    set(value) {
      revision++; pending?.abort(); photo = value; draw(); el('.photo-suggestion').hidden = true;
      el('.photo-status').textContent = value ? 'Photo added from your estimate.' : '';
      el('.photo-status').classList.remove('photo-error');
      onChange(photo);
    }
  };
}

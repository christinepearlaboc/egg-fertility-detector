// Minimal Vue 3 app (CDN) for the upload UI
// Expects a meta tag <meta name="csrf-token" content="{{ csrf_token }}"> to exist in the page
// and a mount point <div id="egg-app"> around the upload form area.

(() => {
  const { createApp, ref } = Vue;

  createApp({
    setup() {
      const file = ref(null);
      const preview = ref('');
      const uploading = ref(false);
      const result = ref(null);
      const error = ref(null);

      function onFileChange(e) {
        const f = e.target.files && e.target.files[0];
        if (!f) return;
        if (!f.type.startsWith('image/')) {
          error.value = 'Please select an image file.';
          return;
        }
        file.value = f;
        const reader = new FileReader();
        reader.onload = (ev) => (preview.value = ev.target.result);
      }

      async function submit() {
        if (!file.value) return;
        uploading.value = true;
        error.value = null;
        result.value = null;

        const formData = new FormData();
        formData.append('image', file.value);

        // CSRF token
        const csrf = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');

        try {
          const resp = await fetch('/api/predict/', {
            method: 'POST',
            headers: csrf ? { 'X-CSRFToken': csrf } : {},
            body: formData,
          });

          if (!resp.ok) {
            const body = await resp.json().catch(() => ({}));
            error.value = body.error || `Server error: ${resp.status}`;
          } else {
            result.value = await resp.json();
          }
        } catch (e) {
          error.value = e.message || 'Network error';
        } finally {
          uploading.value = false;
        }
      }

      function clear() {
        file.value = null;
        preview.value = '';
        result.value = null;
        error.value = null;
        const input = document.getElementById('imageInput');
        if (input) input.value = '';
      }

      return { file, preview, uploading, result, error, onFileChange, submit, clear };
    }
  }).mount('#egg-app');
})();

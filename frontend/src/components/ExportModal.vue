<template>
  <div class="modal-overlay" @click="$emit('close')">
    <div class="modal" @click.stop>
      <h2>Export Project</h2>
      <div class="export-options">
        <a
          :href="`${apiBaseUrl}/projects/${projectId}/export/midi`"
          download
          class="export-btn"
          @click="handleDownload"
        >
          Download MIDI
        </a>
        <a
          :href="`${apiBaseUrl}/projects/${projectId}/export/sheet.pdf`"
          target="_blank"
          class="export-btn"
        >
          View Sheet Music PDF
        </a>
        <a
          :href="`${apiBaseUrl}/projects/${projectId}/export/tab.pdf`"
          target="_blank"
          class="export-btn"
        >
          View Tab PDF
        </a>
      </div>
      <button @click="$emit('close')" class="close-btn">Close</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  projectId: string
}>()

defineEmits<{
  close: []
}>()

const apiBaseUrl = computed(() => {
  const base = import.meta.env.VITE_API_URL || 'http://localhost:8000'
  return `${base}/api`
})

function handleDownload(event: Event) {
  // Add auth token to download
  const link = event.target as HTMLAnchorElement
  const url = link.href
  const token = localStorage.getItem('access_token')
  if (token) {
    // Use fetch to download with auth
    fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    }).then(response => response.blob())
      .then(blob => {
        const downloadUrl = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = downloadUrl
        a.download = `project-${props.projectId}.mid`
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        window.URL.revokeObjectURL(downloadUrl)
      })
    event.preventDefault()
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  width: 90%;
  max-width: 500px;
}

.modal h2 {
  margin: 0 0 1.5rem 0;
}

.export-options {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.export-btn {
  padding: 0.75rem 1.5rem;
  background: #667eea;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  text-align: center;
  display: block;
}

.export-btn:hover {
  background: #5568d3;
}

.close-btn {
  width: 100%;
  padding: 0.75rem;
  background: #e0e0e0;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.close-btn:hover {
  background: #d0d0d0;
}
</style>


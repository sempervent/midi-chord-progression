<template>
  <div class="projects-container">
    <header class="header">
      <h1>My Projects</h1>
      <div class="header-actions">
        <span class="username">{{ authStore.user?.username }}</span>
        <button @click="handleLogout" class="logout-btn">Logout</button>
      </div>
    </header>
    <div class="content">
      <div class="projects-header">
        <button @click="showCreateModal = true" class="create-btn">+ New Project</button>
      </div>
      <div v-if="loading" class="loading">Loading...</div>
      <div v-else-if="projects.length === 0" class="empty">
        <p>No projects yet. Create your first project!</p>
      </div>
      <div v-else class="projects-grid">
        <div
          v-for="project in projects"
          :key="project.id"
          class="project-card"
          @click="openProject(project.id)"
        >
          <h3>{{ project.name }}</h3>
          <p v-if="project.description">{{ project.description }}</p>
          <p class="date">Created: {{ formatDate(project.created_at) }}</p>
        </div>
      </div>
    </div>
    <div v-if="showCreateModal" class="modal-overlay" @click="showCreateModal = false">
      <div class="modal" @click.stop>
        <h2>Create New Project</h2>
        <form @submit.prevent="handleCreate">
          <div class="form-group">
            <label>Name</label>
            <input v-model="newProject.name" required />
          </div>
          <div class="form-group">
            <label>Description (optional)</label>
            <textarea v-model="newProject.description"></textarea>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showCreateModal = false">Cancel</button>
            <button type="submit" :disabled="creating">Create</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

interface Project {
  id: string
  name: string
  description: string | null
  created_at: string
  updated_at: string
}

const router = useRouter()
const authStore = useAuthStore()

const projects = ref<Project[]>([])
const loading = ref(true)
const showCreateModal = ref(false)
const creating = ref(false)
const newProject = ref({ name: '', description: '' })

async function fetchProjects() {
  try {
    const response = await api.get('/projects')
    projects.value = response.data
  } catch (error) {
    console.error('Failed to fetch projects:', error)
  } finally {
    loading.value = false
  }
}

async function handleCreate() {
  creating.value = true
  try {
    const response = await api.post('/projects', newProject.value)
    projects.value.push(response.data)
    showCreateModal.value = false
    newProject.value = { name: '', description: '' }
    router.push(`/projects/${response.data.id}`)
  } catch (error) {
    console.error('Failed to create project:', error)
  } finally {
    creating.value = false
  }
}

function openProject(id: string) {
  router.push(`/projects/${id}`)
}

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

function formatDate(dateString: string) {
  return new Date(dateString).toLocaleDateString()
}

onMounted(() => {
  fetchProjects()
})
</script>

<style scoped>
.projects-container {
  min-height: 100vh;
  background: #f5f5f5;
}

.header {
  background: white;
  padding: 1rem 2rem;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header h1 {
  margin: 0;
  color: #333;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.username {
  color: #666;
}

.logout-btn {
  padding: 0.5rem 1rem;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}

.logout-btn:hover {
  background: #c0392b;
}

.content {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.projects-header {
  margin-bottom: 2rem;
}

.create-btn {
  padding: 0.75rem 1.5rem;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 1rem;
  cursor: pointer;
}

.create-btn:hover {
  background: #5568d3;
}

.loading, .empty {
  text-align: center;
  padding: 3rem;
  color: #666;
}

.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.project-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.project-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.project-card h3 {
  margin: 0 0 0.5rem 0;
  color: #333;
}

.project-card p {
  margin: 0.5rem 0;
  color: #666;
}

.date {
  font-size: 0.875rem;
  color: #999;
}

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

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #555;
  font-weight: 500;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.form-group textarea {
  resize: vertical;
  min-height: 100px;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
  margin-top: 1.5rem;
}

.modal-actions button {
  padding: 0.75rem 1.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 1rem;
}

.modal-actions button[type="button"] {
  background: #e0e0e0;
}

.modal-actions button[type="submit"] {
  background: #667eea;
  color: white;
}

.modal-actions button:hover:not(:disabled) {
  opacity: 0.9;
}
</style>


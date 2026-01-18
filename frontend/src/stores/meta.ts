import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/services/api'

interface ChordQuality {
  value: string
  label: string
  display: string
}

export const useMetaStore = defineStore('meta', () => {
  const chordQualities = ref<ChordQuality[]>([])
  const loading = ref(false)

  async function fetchChordQualities() {
    if (chordQualities.value.length > 0) {
      return // Already loaded
    }
    loading.value = true
    try {
      const response = await api.get('/meta/chord-qualities')
      chordQualities.value = response.data.qualities
    } catch (error) {
      console.error('Failed to fetch chord qualities:', error)
    } finally {
      loading.value = false
    }
  }

  return {
    chordQualities,
    loading,
    fetchChordQualities
  }
})


import { describe, it, expect, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useAuthStore } from '../src/stores/auth'

describe('Auth Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('should initialize with no auth', () => {
    const store = useAuthStore()
    expect(store.isAuthenticated).toBe(false)
  })

  it('should set authenticated when token exists', () => {
    localStorage.setItem('access_token', 'test-token')
    const store = useAuthStore()
    expect(store.isAuthenticated).toBe(true)
  })
})


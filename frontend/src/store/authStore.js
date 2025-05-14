/**
 * Authentication store using Zustand
 * Manages user authentication state, login, signup, and logout
 */
import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import api from '../api/axios'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      // State
      token: null,
      user: null,
      loading: false,
      error: null,
      
      // Actions
      setToken: (token) => set({ token }),
      setUser: (user) => set({ user }),
      setLoading: (loading) => set({ loading }),
      setError: (error) => set({ error }),
      
      /**
       * Check if user is authenticated by validating token
       */
      checkAuth: async () => {
        const { token } = get()
        if (!token) return false
        
        try {
          // The token is stored - we'll consider this authenticated for now
          // In a production app, we would validate the token with the server
          return true
        } catch (error) {
          // If token validation fails, clear auth state
          get().logout()
          return false
        }
      },
      
      /**
       * Login user with email and password
       * @param {string} email - User email
       * @param {string} password - User password
       * @param {string} recaptchaToken - Google reCAPTCHA response token
       */
      login: async (email, password, recaptchaToken) => {
        set({ loading: true, error: null })
        
        try {
          let response;
          
          if (recaptchaToken) {
            // Use reCAPTCHA-enabled endpoint if token is provided
            response = await api.post('/auth/login-with-captcha', {
              email,
              password,
              recaptcha_token: recaptchaToken
            });
          } else {
            // Fallback to original login for backward compatibility
            // Use URLSearchParams for form data (OAuth2 expects this format)
            const formData = new URLSearchParams();
            formData.append('username', email); // FastAPI OAuth expects 'username'
            formData.append('password', password);
            
            response = await api.post('/auth/login', formData, {
              headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
              }
            });
          }
          
          const { access_token } = response.data
          
          // Store token and set auth header for future requests
          set({ 
            token: access_token,
            user: { email },
            loading: false 
          })
          
          // Set auth header for future requests
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
          
          return true
        } catch (error) {
          console.error('Login error:', error)
          set({ 
            loading: false, 
            error: error.response?.data?.detail || 'Login failed. Please check your credentials.' 
          })
          return false
        }
      },
      
      /**
       * Register new user
       * @param {string} email - User email
       * @param {string} password - User password
       * @param {string} recaptchaToken - Google reCAPTCHA response token
       */
      signup: async (email, password, recaptchaToken) => {
        set({ loading: true, error: null })
        
        try {
          await api.post('/auth/signup', {
            email,
            password,
            recaptcha_token: recaptchaToken
          })
          
          // Auto-login after successful signup - pass along the reCAPTCHA token
          return await get().login(email, password, recaptchaToken)
        } catch (error) {
          console.error('Signup error:', error)
          set({ 
            loading: false, 
            error: error.response?.data?.detail || 'Registration failed. Please try again.' 
          })
          return false
        }
      },
      
      /**
       * Logout user and clear auth state
       */
      logout: () => {
        // Clear auth header
        delete api.defaults.headers.common['Authorization']
        
        // Clear state
        set({ token: null, user: null, error: null })
      },
    }),
    {
      name: 'intelliprep-auth', // localStorage key
      partialize: (state) => ({ token: state.token, user: state.user }), // Only persist these fields
    }
  )
)

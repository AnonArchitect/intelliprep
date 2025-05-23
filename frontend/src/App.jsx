import { useState, useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'

// Layout components
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'

// Pages
import Login from './pages/Login'
import Signup from './pages/Signup'
import Dashboard from './pages/Dashboard'
import UploadResume from './pages/UploadResume'
import ResumeDetails from './pages/ResumeDetails'
import StartInterview from './pages/StartInterview'
import Interview from './pages/Interview'
import Report from './pages/Report'
import NotFound from './pages/NotFound'

/**
 * Main App component with routing configuration
 * Handles authentication state and protected routes
 */
function App() {
  const { token, checkAuth } = useAuthStore()
  const [loading, setLoading] = useState(true)

  // Check authentication status on app load
  useEffect(() => {
    const initAuth = async () => {
      await checkAuth()
      setLoading(false)
    }
    
    initAuth()
  }, [checkAuth])

  // Show loading state while checking auth
  if (loading) {
    return (
      <div className="flex items-center justify-center" style={{ height: '100vh' }}>
        <div className="spinner"></div>
        <p className="ml-md">Loading IntelliPrep...</p>
      </div>
    )
  }

  return (
    <Routes>
      {/* Public routes */}
      <Route path="/login" element={token ? <Navigate to="/dashboard" /> : <Login />} />
      <Route path="/signup" element={token ? <Navigate to="/dashboard" /> : <Signup />} />
      
      {/* Protected routes */}
      <Route element={<Layout />}>
        <Route path="/" element={<Navigate to="/dashboard" />} />
        
        <Route element={<ProtectedRoute />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/upload-resume" element={<UploadResume />} />
          <Route path="/resume/:resumeId" element={<ResumeDetails />} />
          <Route path="/start-interview" element={<StartInterview />} />
          <Route path="/interview/:sessionId" element={<Interview />} />
          <Route path="/report/:sessionId" element={<Report />} />
        </Route>
      </Route>
      
      {/* 404 route */}
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}

export default App

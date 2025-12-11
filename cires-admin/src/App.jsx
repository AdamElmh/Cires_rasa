import { ConfigProvider } from 'antd'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import AppLayout from './layout/AppLayout'
import Dashboard from './pages/Dashboard'
import Intents from './pages/Intents'
import Endpoints from './pages/Endpoints'
import Training from './pages/Training'
import TestChat from './pages/TestChat'
import Login from './pages/Login'
import { AuthProvider } from './auth/AuthProvider'
import PrivateRoute from './auth/PrivateRoute'

export default function App() {
  return (
    <ConfigProvider theme={{ token: { borderRadius: 8 }}}>
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route
              path="/"
              element={
                <PrivateRoute role="admin">
                  <AppLayout />
                </PrivateRoute>
              }
            >
              <Route index element={<Navigate to="/dashboard" replace />} />
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="intents" element={<Intents />} />
              <Route path="endpoints" element={<Endpoints />} />
              <Route path="training" element={<Training />} />
              <Route path="test" element={<TestChat />} />
            </Route>
            <Route path="*" element={<Navigate to="/dashboard" replace />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </ConfigProvider>
  )
}

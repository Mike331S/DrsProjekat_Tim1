import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Outlet, Route, Routes } from 'react-router-dom'
import { AuthProvider, useAuth } from './AuthContext'
import AuthForm from './AuthForm'
import Landscape from './Landscape'
import './style.css'

const roles = { hiker: 'Planinar', author: 'Autor', admin: 'Administrator' }

function ProtectedRoute() {
  return useAuth().user ? <Outlet /> : <Navigate to="/prijava" replace />
}

function Account() {
  const { user, logout } = useAuth()
  return (
    <section className="account">
      <p className="eyebrow">Moj nalog</p>
      <h1>{user.first_name} {user.last_name}</h1>
      <dl>
        <dt>Imejl adresa</dt><dd>{user.email}</dd>
        <dt>Uloga</dt><dd>{roles[user.role]}</dd>
      </dl>
      <button className="primary" onClick={() => logout()}>Odjavi se</button>
    </section>
  )
}

function App() {
  const { user } = useAuth()
  return (
    <Routes>
      <Route element={<ProtectedRoute />}>
        <Route path="/" element={<Account />} />
      </Route>
      <Route path="/prijava" element={user ? <Navigate to="/" replace /> : <AuthForm key="login" />} />
      <Route path="/registracija" element={user ? <Navigate to="/" replace /> : <AuthForm key="register" register />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <Landscape />
    <main><AuthProvider><App /></AuthProvider></main>
  </BrowserRouter>
)

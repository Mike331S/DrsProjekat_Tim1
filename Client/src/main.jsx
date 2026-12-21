import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Outlet, Route, Routes } from 'react-router-dom'
import { AuthProvider, useAuth } from './AuthContext'
import AuthForm from './AuthForm'
import Landscape from './Landscape'
import './style.css'
import Navigation from './Navigation'
import TrailList from './TrailList'
import TrailDetails from './TrailDetails'
import TrailForm from './TrailForm'
import CrossingList from './CrossingList'


const roles = { hiker: 'Planinar', author: 'Autor', admin: 'Administrator' }

function ProtectedRoute() {
  return useAuth().user ? <Outlet /> : <Navigate to="/prijava" replace />
}

function AuthorRoute() {
  const { user } = useAuth()

  if (!user) {
    return <Navigate to="/prijava" replace />
  }

  if (user.role !== 'author') {
    return <Navigate to="/" replace />
  }

  return <Outlet />
}

function Account() {
  const { user } = useAuth()
  return (
    <section className="account">
      <p className="eyebrow">Moj nalog</p>
      <h1>{user.first_name} {user.last_name}</h1>
      <dl>
        <dt>Imejl adresa</dt><dd>{user.email}</dd>
        <dt>Uloga</dt><dd>{roles[user.role]}</dd>
      </dl>
    </section>
  )
}

function App() {
  const { user } = useAuth()

  return (
    <>
      <Navigation />

      <Routes>
        <Route path="/" element={<TrailList />} />
        <Route path="/staze/:id" element={<TrailDetails />} />

        <Route element={<ProtectedRoute />}>
          <Route path="/nalog" element={<Account />} />
          <Route
            path="/dnevnik"
            element={
              user?.role === 'hiker' || user?.role === 'author'
                ? <CrossingList />
                : <Navigate to="/" replace />
            }
        />
      </Route>

        <Route element={<AuthorRoute />}>
          <Route path="/staze/nova" element={<TrailForm />} />
        </Route>

        <Route path="/prijava" element={user ? <Navigate to="/" replace /> : <AuthForm key="login" />} />
        <Route path="/registracija" element={user ? <Navigate to="/" replace /> : <AuthForm key="register" register />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  )
}

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <Landscape />
    <main><AuthProvider><App /></AuthProvider></main>
  </BrowserRouter>
)

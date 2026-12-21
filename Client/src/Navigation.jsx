import { NavLink } from 'react-router-dom'
import { useAuth } from './AuthContext'

export default function Navigation() {
  const { user, logout } = useAuth()

  return (
    <nav className="navigation" aria-label="Glavna navigacija">
      <NavLink to="/" end>Staze</NavLink>

      {user?.role === 'author' && (
        <NavLink to="/staze/nova">Kreiraj stazu</NavLink>
      )}

      {(user?.role === 'hiker' || user?.role === 'author') && (
        <NavLink to="/dnevnik">Moj dnevnik</NavLink>
      )}

      {user ? (
        <>
          <NavLink to="/nalog">Moj nalog</NavLink>
          <button type="button" onClick={() => logout()}>
            Odjavi se
          </button>
        </>
      ) : (
        <>
          <NavLink to="/prijava">Prijava</NavLink>
          <NavLink to="/registracija">Registracija</NavLink>
        </>
      )}
    </nav>
  )
}
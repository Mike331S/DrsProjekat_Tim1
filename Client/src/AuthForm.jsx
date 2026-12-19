import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useAuth } from './AuthContext'
import { request } from './api'

function Password({ confirm = false, register = false }) {
  const [show, setShow] = useState(false)
  const name = confirm ? 'confirm' : 'password'
  return (
    <div className="field">
      <label htmlFor={name}>{confirm ? 'Potvrda lozinke' : 'Lozinka'}</label>
      <div className="password">
        <input id={name} name={name} type={show ? 'text' : 'password'} required
          minLength={8} maxLength={128} autoComplete={register ? 'new-password' : 'current-password'}
          placeholder={confirm ? 'Ponovite lozinku' : register ? 'Najmanje 8 znakova' : 'Unesite lozinku'} />
        <button type="button" aria-label={(show ? 'Sakrij' : 'Prikaži') + (confirm ? ' potvrdu' : ' lozinku')}
          onClick={() => setShow(!show)}>
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <path d="M2 12Q12 -3 22 12Q12 27 2 12Z" /><circle cx="12" cy="12" r="3" />
            {show && <path d="M3 3L21 21" />}
          </svg>
        </button>
      </div>
    </div>
  )
}

function Details() {
  const now = new Date()
  const today = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
  return (
    <>
      <label>Datum rođenja<input required type="date" name="birth_date" min="1900-01-01" max={today} autoComplete="bday" /></label>
      <label>Pol
        <select name="gender" required defaultValue="">
          <option disabled value="">Izaberite pol</option>
          <option value="female">Ženski</option><option value="male">Muški</option><option value="other">Drugo</option>
        </select>
      </label>
      <label className="wide">Država<input required name="country" autoComplete="country-name" maxLength={100} /></label>
      <div className="address wide">
        <label>Ulica<input required name="street" autoComplete="address-line1" maxLength={150} /></label>
        <label>Broj<input required name="house_number" maxLength={20} /></label>
      </div>
    </>
  )
}

function validate(data, register) {
  if (!/^[^\s@]+@[^\s@.]+(\.[^\s@.]+)+$/.test(data.email)) return 'Unesite ispravnu imejl adresu.'
  if (!data.password.trim() || [...data.password].length < 8) return 'Lozinka mora sadržati najmanje 8 znakova.'
  if (!register) return
  if (data.password !== data.confirm) return 'Lozinke se ne podudaraju.'
  const labels = { first_name: 'Ime', last_name: 'Prezime', country: 'Država', street: 'Ulica' }
  for (const [name, label] of Object.entries(labels)) {
    if (!/\p{L}/u.test(data[name])) return 'Polje „' + label + '” mora sadržati slova.'
  }
  if (!/[\p{L}\p{N}]/u.test(data.house_number)) return 'Unesite kućni broj ili oznaku bb.'
}

export default function AuthForm({ register = false }) {
  const { login, notice } = useAuth()
  const navigate = useNavigate()
  const { state } = useLocation()
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)
  const message = error || state?.success || (!register && notice)

  async function submit(event) {
    event.preventDefault()
    const data = Object.fromEntries(new FormData(event.currentTarget))
    const problem = validate(data, register)
    if (problem) return setError(problem)
    setPending(true)
    setError('')
    try {
      if (register) {
        delete data.confirm
        const result = await request('auth/register', { method: 'POST', body: data })
        navigate('/prijava', { replace: true, state: { success: result.message, email: data.email } })
      } else {
        await login(data)
      }
    } catch (err) {
      setError(err.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <section className={register ? 'registration' : 'login'}>
      <p className="eyebrow">Planinarska zajednica</p>
      <h1>{register ? 'Registracija' : 'Prijava'}</h1>
      <p className="intro">{register ? 'Popunite sva polja da biste kreirali nalog.' : 'Unesite podatke za pristup svom nalogu.'}</p>
      <form onSubmit={submit}>
        {register && <>
          <label>Ime<input required name="first_name" autoComplete="given-name" maxLength={80} /></label>
          <label>Prezime<input required name="last_name" autoComplete="family-name" maxLength={80} /></label>
        </>}
        <label className="wide">Imejl adresa
          <input name="email" type="email" required maxLength={254} autoComplete="email"
            defaultValue={state?.email || ''} placeholder="ime@primer.rs" />
        </label>
        {register && <Details />}
        <Password register={register} />
        {register && <Password register confirm />}
        {message && <p className="wide message" role={error ? 'alert' : 'status'}>{message}</p>}
        <button className="primary wide" disabled={pending}>
          {pending ? 'Sačekajte…' : register ? 'Kreiraj nalog' : 'Prijavi se'}
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12H20M13 5L20 12L13 19" /></svg>
        </button>
      </form>
      <p className="switch">
        {register ? <>Već imate nalog? <Link to="/prijava">Prijavite se</Link></>
          : <>Nemate nalog? <Link to="/registracija">Registrujte se</Link></>}
      </p>
    </section>
  )
}

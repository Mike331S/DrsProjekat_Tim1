import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from './AuthContext'

export default function TrailForm() {
  const { api } = useAuth()
  const navigate = useNavigate()

  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)

  async function submit(event) {
    event.preventDefault()

    const data = Object.fromEntries(
      new FormData(event.currentTarget)
    )

    data.length_km = Number(data.length_km)
    data.elevation_m = Number(data.elevation_m)
    data.peak_latitude = Number(data.peak_latitude)
    data.peak_longitude = Number(data.peak_longitude)
    data.duration_minutes = Number(data.duration_minutes)

    setError('')
    setPending(true)

    try {
      const result = await api('trails', {
        method: 'POST',
        body: data
    })

      navigate(`/staze/${result.trail.id}`)
    } catch (err) {
      setError(err.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <section className="trail-form">
      <p className="eyebrow">Planinarska zajednica</p>
      <h1>Kreiraj stazu</h1>
      <p className="intro">
        Unesite podatke o novoj planinarskoj stazi.
      </p>

      <form onSubmit={submit}>
        <label>
          Naziv staze
          <input name="name" required maxLength={150} />
        </label>

        <label>
          Planinski masiv
          <input name="massif" required maxLength={100} />
        </label>

        <label>
          Dužina staze (km)
          <input name="length_km" type="number"
            min="0.01" max="10000" step="any" required />
        </label>

        <label>
          Težina staze
          <select name="difficulty" required defaultValue="">
            <option value="" disabled>Izaberite težinu</option>
            <option value="easy">Laka</option>
            <option value="medium">Srednja</option>
            <option value="hard">Zahtevna</option>
          </select>
        </label>

        <label>
          Nadmorska visina (m)
          <input name="elevation_m" type="number"
            min="-500" max="9000" required />
        </label>

        <label>
          Geografska širina vrha
          <input name="peak_latitude" type="number"
            min="-90" max="90" step="any" required />
        </label>

        <label>
          Geografska dužina vrha
          <input name="peak_longitude" type="number"
            min="-180" max="180" step="any" required />
        </label>

        <label>
          Procenjeno trajanje uspona (min)
          <input name="duration_minutes" type="number"
            min="1" max="525600" required />
        </label>

        {error && (
          <p className="message wide" role="alert">
            {error}
          </p>
        )}

        <button className="primary wide" disabled={pending}>
          {pending ? 'Sačekajte…' : 'Kreiraj stazu'}
        </button>
      </form>
    </section>
  )
}
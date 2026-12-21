import { useState } from 'react'
import { useAuth } from './AuthContext'

export default function CrossingForm({ trailId, onCreated }) {
  const { api } = useAuth()

  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)
  const [success, setSuccess] = useState('')

  async function submit(event) {
    event.preventDefault()

    const form = event.currentTarget
    const data = Object.fromEntries(new FormData(form))

    const duration = Number(data.hours) * 60 + Number(data.minutes)

    setError('')
    setSuccess('')

    if (duration <= 0) {
      setError('Trajanje prelaska mora biti veće od nule.')
      return
    }

    setPending(true)

    try {
      const result = await api('crossings', {
        method: 'POST',
        body: {
          trail_id: Number(trailId),
          crossing_date: data.crossing_date,
          duration_minutes: duration,
          distance_km: Number(data.distance_km),
          weather: data.weather
        }
      })

      form.reset()
      setSuccess(result.message)
      onCreated()
    } catch (err) {
      setError(err.message)
    } finally {
      setPending(false)
    }
  }

  return (
    <section className="trail-form">
      <h2>Evidentiraj prelazak</h2>

      <form onSubmit={submit}>
        <label className="wide">
          Datum prelaska
          <input
            name="crossing_date"
            type="date"
            required
          />
        </label>

        <label>
          Sati
          <input
            name="hours"
            type="number"
            min="0"
            max="8760"
            defaultValue="0"
            required
          />
        </label>

        <label>
          Minuti
          <input
            name="minutes"
            type="number"
            min="0"
            max="59"
            defaultValue="0"
            required
          />
        </label>

        <label>
          Pređena distanca (km)
          <input
            name="distance_km"
            type="number"
            min="0.01"
            max="10000"
            step="any"
            required
          />
        </label>

        <label>
          Vremenski uslovi
          <select name="weather" required defaultValue="">
            <option value="" disabled>Izaberite uslove</option>
            <option value="sunny">Sunčano</option>
            <option value="cloudy">Oblačno</option>
            <option value="rain">Kiša</option>
            <option value="snow">Sneg</option>
            <option value="fog">Magla</option>
          </select>
        </label>

        {error && (
          <p className="message wide" role="alert">
            {error}
          </p>
        )}

        {success && (
          <p className="wide" role="status">
            {success}
          </p>
        )}

        <button className="primary wide" disabled={pending}>
          {pending ? 'Sačekajte…' : 'Sačuvaj prelazak'}
        </button>
      </form>
    </section>
  )
}
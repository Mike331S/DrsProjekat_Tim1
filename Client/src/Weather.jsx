import { useEffect, useState } from 'react'
import { request } from './api'

export default function Weather({ trailId }) {
  const [weather, setWeather] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    async function loadWeather() {
      setLoading(true)
      setError('')
      setWeather(null)

      try {
        const data = await request(`trails/${trailId}/weather`, {
          signal: controller.signal
        })

        setWeather(data)
      } catch (err) {
        if (!controller.signal.aborted) {
          setError('Vremenski podaci trenutno nisu dostupni.')
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    loadWeather()

    return () => controller.abort()
  }, [trailId])

  return (
    <div className="weather-card">
      <h2>Trenutni vremenski uslovi</h2>

      {loading && <p>Učitavanje vremenskih podataka...</p>}

      {error && (
        <p className="message" role="alert">{error}</p>
      )}

      {!loading && !error && weather && (
        <>
          <div className="weather-grid">
            <div className="weather-item">
              <span>Temperatura</span>
              <strong>{weather.temperature ?? '—'} °C</strong>
            </div>

            <div className="weather-item">
              <span>Brzina vetra</span>
              <strong>{weather.wind_speed ?? '—'} km/h</strong>
            </div>

            <div className="weather-item">
              <span>Padavine</span>
              <strong>{weather.precipitation ?? '—'} mm</strong>
            </div>

            <div className="weather-item">
              <span>Vidljivost</span>
              <strong>
                {weather.visibility == null
                  ? '—'
                  : (weather.visibility / 1000).toFixed(2)} km
              </strong>
            </div>
          </div>

          <p className="weather-source">
            Izvor podataka: Open-Meteo
          </p>
        </>
      )}
    </div>
  )
}
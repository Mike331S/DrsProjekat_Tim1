import { useEffect, useState } from 'react'
import { useAuth } from './AuthContext'

const weatherConditions = {
  sunny: 'Sunčano',
  cloudy: 'Oblačno',
  rain: 'Kiša',
  snow: 'Sneg',
  fog: 'Magla'
}

export default function CrossingList({ trailId, refresh = 0 }) {
  const { api } = useAuth()

  const [crossings, setCrossings] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    async function loadCrossings() {
      setLoading(true)
      setError('')

      try {
        const path = trailId
          ? `crossings/trail/${trailId}`
          : 'crossings/me'

        const data = await api(path, {
          signal: controller.signal
        })

        setCrossings(data.crossings)
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(err.message)
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false)
        }
      }
    }

    loadCrossings()

    return () => controller.abort()
  }, [trailId, refresh, api])

  if (loading) return <p>Učitavanje prelazaka...</p>

  if (error) return (
    <p className="message" role="alert">{error}</p>
  )

  return (
    <section className="trail-list">
      <h2>
        {trailId ? 'Prelasci staze' : 'Moj dnevnik prelazaka'}
      </h2>

      {crossings.length === 0 ? (
        <p>Trenutno nema evidentiranih prelazaka.</p>
      ) : (
        <div className="trail-grid">
          {crossings.map(crossing => (
            <article key={crossing.id} className="trail-card">
              <h3>
                {trailId
                  ? `${crossing.first_name} ${crossing.last_name}`
                  : crossing.trail_name}
              </h3>

              <p>Datum: {crossing.crossing_date}</p>

              <p>
                Trajanje: {Math.floor(crossing.duration_minutes / 60)} h
                {' '}{crossing.duration_minutes % 60} min
              </p>

              <p>Distanca: {crossing.distance_km} km</p>

              <p>
                Vremenski uslovi: {weatherConditions[crossing.weather]}
              </p>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}
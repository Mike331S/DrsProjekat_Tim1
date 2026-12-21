
import { useEffect, useState } from 'react'
import { request } from './api'
import { Link } from 'react-router-dom'

const difficulties = {
  easy: 'Laka',
  medium: 'Srednja',
  hard: 'Zahtevna'
}

export default function TrailList() {
  const [trails, setTrails] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadTrails() {
      try {
        const data = await request('trails')
        setTrails(data.trails)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }

    loadTrails()
  }, [])

  if (loading) return <p>Učitavanje staza...</p>
  if (error) return <p role="alert">{error}</p>

  return (
    <section className="trail-list">
      <p className="eyebrow">Planinarska zajednica</p>
      <h1>Planinarske staze</h1>

      {trails.length === 0 ? (
        <p>Trenutno nema dostupnih staza.</p>
      ) : (
        <div className="trail-grid">
          {trails.map(trail => (
            <article key={trail.id} className="trail-card">
              <h2>{trail.name}</h2>
              <p>{trail.massif}</p>
              <p>Dužina: {trail.length_km} km</p>
              <p>Težina: {difficulties[trail.difficulty]}</p>
              <p>Nadmorska visina: {trail.elevation_m} m</p>
              <p>Trajanje: {trail.duration_minutes} min</p>
              <Link to={`/staze/${trail.id}`}>
                    Pogledaj detalje
              </Link>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

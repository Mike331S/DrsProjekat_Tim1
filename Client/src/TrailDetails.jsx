
import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { request } from './api'
import { useAuth } from './AuthContext'
import CrossingForm from './CrossingForm'
import CrossingList from './CrossingList'
import Weather from './Weather'

const difficulties = {
  easy: 'Laka',
  medium: 'Srednja',
  hard: 'Zahtevna'
}

export default function TrailDetails() {
  const { id } = useParams()

  const { user } = useAuth()
  const [refresh, setRefresh] = useState(0)

  const [trail, setTrail] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const controller = new AbortController()

    async function loadTrail() {
      setLoading(true)
      setError('')

      try {
        const data = await request(`trails/${id}`, {
          signal: controller.signal
        })
        setTrail(data.trail)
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

    loadTrail()

    return () => controller.abort()
  }, [id])

  if (loading) return <p>Učitavanje staze...</p>

  if (error) return (
    <section>
      <p className="message" role="alert">{error}</p>
      <Link to="/">Nazad na staze</Link>
    </section>
  )

  return (
    <section className="trail-details">
      <p className="eyebrow">Detalji planinarske staze</p>
      <h1>{trail.name}</h1>

      <dl>
        <dt>Planinski masiv</dt>
        <dd>{trail.massif}</dd>

        <dt>Dužina staze</dt>
        <dd>{trail.length_km} km</dd>

        <dt>Težina</dt>
        <dd>{difficulties[trail.difficulty]}</dd>

        <dt>Nadmorska visina</dt>
        <dd>{trail.elevation_m} m</dd>

        <dt>Geografska širina vrha</dt>
        <dd>{trail.peak_latitude}</dd>

        <dt>Geografska dužina vrha</dt>
        <dd>{trail.peak_longitude}</dd>

        <dt>Procenjeno trajanje uspona</dt>
        <dd>{trail.duration_minutes} min</dd>
      </dl>

      <Weather trailId={id} />
	  
          {(user?.role === 'hiker' || user?.role === 'author') && (
        <CrossingForm
          trailId={id}
          onCreated={() => setRefresh(previous => previous + 1)}
        />
      )}

      <CrossingList trailId={id} refresh={refresh} />

      <Link to="/">Nazad na staze</Link>
    </section>
  )
}

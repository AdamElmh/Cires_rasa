import { useEffect, useState } from 'react'
import { Card, Statistic, Row, Col } from 'antd'
import { getJson, api } from '../api/client'

export default function Dashboard() {
  const [counts, setCounts] = useState({ intents: 0, endpoints: 0, lastTraining: '-' })

  useEffect(() => {
    (async () => {
      try {
        // match backend actual routes
        const intents = await getJson(api.get('/intents/list'))
        const endpoints = await getJson(api.get('/list-endpoints'))

        setCounts({
          intents: intents.length,
          endpoints: endpoints.length,
          lastTraining: '—',
        })
      } catch (e) {
        console.error("Dashboard load failed:", e)
      }
    })()
  }, [])

  return (
    <Row gutter={[16,16]}>
      <Col xs={24} md={8}>
        <Card><Statistic title="Intents" value={counts.intents} /></Card>
      </Col>
      <Col xs={24} md={8}>
        <Card><Statistic title="Endpoints" value={counts.endpoints} /></Card>
      </Col>
      <Col xs={24} md={8}>
        <Card><Statistic title="Last Training" value={counts.lastTraining} /></Card>
      </Col>
    </Row>
  )
}

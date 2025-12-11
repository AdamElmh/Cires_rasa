import { useState } from 'react'
import { Input, Button, List, Space, Typography, message } from 'antd'
import { api } from '../api/client'

export default function TestChat() {
  const [msg, setMsg] = useState('')
  const [log, setLog] = useState([])

  const send = async () => {
    const text = msg.trim()
    if (!text) return
    setMsg('')
    setLog(l => [...l, { role: 'user', text }])
    try {
      const res = await api.post('/chat', { message: text })
      const bot = (res.data?.[0]?.text) || JSON.stringify(res.data)
      setLog(l => [...l, { role: 'bot', text: bot }])
    } catch (e) {
      message.error('Chat proxy not available (optional).')
      console.error('Chat error:', e)
    }
  }

  return (
    <Space direction="vertical" style={{ width: '100%' }}>
      <List
        bordered
        dataSource={log}
        renderItem={(i) => (
          <List.Item style={{ background: i.role === 'user' ? '#f6ffed' : '#e6f4ff' }}>
            <Typography.Text strong>{i.role === 'user' ? 'You' : 'Bot'}: </Typography.Text>&nbsp;{i.text}
          </List.Item>
        )}
      />
      <Space.Compact style={{ width: '100%' }}>
        <Input value={msg} onChange={e => setMsg(e.target.value)} onPressEnter={send} placeholder="Type a message..." />
        <Button type="primary" onClick={send}>Send</Button>
      </Space.Compact>
    </Space>
  )
}
// This component provides a simple chat interface to interact with the chatbot.
// It allows users to send messages and receive responses, displaying the conversation history in a list format
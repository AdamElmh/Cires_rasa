import { Button, Space, Typography, message } from 'antd'
import { api } from '../api/client'

export default function Training() {
  const triggerRetrain = async () => {
    try {
      // If you added a backend route /admin/retrain that calls rasa_writer.retrain_rasa()
      await api.post('/admin/retrain')
      message.success('Retraining triggered')
    } catch {
      message.error('Retrain endpoint not available (optional). Add it on backend if needed.')
    }
  }
  return (
    <Space direction="vertical">
      <Typography.Title level={4}>Rasa Training</Typography.Title>
      <Typography.Paragraph>You already retrain automatically on /intents/add. This button is optional.</Typography.Paragraph>
      <Button type="primary" onClick={triggerRetrain}>Retrain Now</Button>
    </Space>
  )
}
// This component provides a button to trigger Rasa retraining manually.
// It uses the Ant Design library for styling and user interaction.
import { useEffect, useState } from 'react'
import { Table, Button, Modal, Form, Input, Select, Space, message, Typography, Popconfirm } from 'antd'
import { getJson, api } from '../api/client'
import MethodTag from '../components/MethodTag'

const methods = ['GET', 'POST', 'PUT', 'DELETE'].map(m => ({ label: m, value: m }))

export default function Endpoints() {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(false)
  const [open, setOpen] = useState(false)
  const [form] = Form.useForm()
  const [editing, setEditing] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const list = await getJson(api.get('/list-endpoints'))
      setData(list)
    } finally { setLoading(false) }
  }
  useEffect(() => { load() }, [])

  const onEdit = (record) => {
    setEditing(true)
    setOpen(true)
    form.setFieldsValue(record)  // prefill form
  }

  const onDelete = async (id) => {
    try {
      await api.delete(`/delete-endpoint/${id}`)
      message.success("Endpoint deleted")
      load()
    } catch (e) {
      console.error("Delete failed:", e)
      message.error("Failed to delete")
    }
  }

  const onSave = async () => {
    try {
      const v = await form.validateFields()
      if (editing && v.id) {
        await api.put(`/update-endpoint/${v.id}`, v)
        Modal.success({
          title: 'Endpoint Updated',
          content: `The endpoint "${v.name}" has been updated successfully.`,
        })
      } else {
        await api.post('/add-endpoint', v)
        Modal.success({
          title: 'Endpoint Added',
          content: `The endpoint "${v.name}" has been added successfully.`,
        })
      }
      setOpen(false)
      form.resetFields()
      load()
    } catch (e) {
      console.error("Save failed:", e)
      message.error("Failed to save endpoint")
    }
  }

  const columns = [
    { title: 'ID', dataIndex: 'id', width: 80 },
    { title: 'Name', dataIndex: 'name' },
    { title: 'Local Path', dataIndex: 'path', render: (v) => <Typography.Text code>{v}</Typography.Text> },
    { 
      title: 'Method', 
      dataIndex: 'method', 
      render: (method) => <MethodTag method={method} /> 
    },
    { title: 'Target URL', dataIndex: 'endpoint_url', ellipsis: true },
    {
      title: 'Actions',
      render: (_, record) => (
        <Space>
          <Button size="small" onClick={() => onEdit(record)}>Edit</Button>
          <Popconfirm
            title="Are you sure you want to delete this endpoint?"
            description="This action cannot be undone."
            okText="Yes, delete it"
            cancelText="No"
            onConfirm={() => onDelete(record.id)}
          >
            <Button size="small" danger>Delete</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <>
      <Space style={{ marginBottom: 12 }}>
        <Button type="primary" onClick={() => { setEditing(false); setOpen(true) }}>Add Endpoint</Button>
        <Button onClick={load} loading={loading}>Refresh</Button>
      </Space>
      <Table rowKey="id" columns={columns} dataSource={data} loading={loading} />

      <Modal
        title={editing ? "Edit Endpoint" : "Add Endpoint"}
        open={open}
        onOk={onSave}
        onCancel={() => { setOpen(false); setEditing(false); form.resetFields() }}
        okText="Save"
      >
        <Form layout="vertical" form={form}>
          <Form.Item name="id" hidden><Input /></Form.Item>
          <Form.Item label="Name" name="name" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item label="Local Path" name="path" rules={[{ required: true }]}><Input placeholder="/active-agents" /></Form.Item>
          <Form.Item label="Method" name="method" rules={[{ required: true }]}><Select options={methods} /></Form.Item>
          <Form.Item label="Target API URL" name="endpoint_url" rules={[{ required: true }]}><Input placeholder="https://..." /></Form.Item>
          <Form.Item label="Payload template (JSON)" name="payload_template"><Input.TextArea autoSize /></Form.Item>
          <Form.Item label="Response model (optional)" name="response_model"><Input /></Form.Item>
        </Form>
      </Modal>
    </>
  )
}

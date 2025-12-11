import { useEffect, useMemo, useState } from 'react'
import { Table, Button, Modal, Form, Input, Select, Typography, Tag, Space, message } from 'antd'
import { getJson, api } from '../api/client'
import MethodTag from '../components/MethodTag'   // ✅ use your MethodTag

export default function Intents() {
  const [loading, setLoading] = useState(false)
  const [intents, setIntents] = useState([])
  const [endpoints, setEndpoints] = useState([])
  const [open, setOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form] = Form.useForm()

  // ✅ Context-aware APIs (no warnings)
  const [modal, modalContextHolder] = Modal.useModal()
  const [msgApi, msgContextHolder] = message.useMessage()

  const load = async () => {
    setLoading(true)
    try {
      const [ilist, elist] = await Promise.all([
        getJson(api.get('/intents/list')),
        getJson(api.get('/list-endpoints')),
      ])
      setIntents(ilist)
      setEndpoints(elist)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  // ✅ pretty endpoint options (id • MethodTag + path)
  const endpointOptions = useMemo(
    () => endpoints.map(e => ({
      value: e.id,
      label: (
        <Space>
          <Typography.Text type="secondary">{e.id} •</Typography.Text>
          <MethodTag method={e.method} />
          <Typography.Text code>{e.path}</Typography.Text>
        </Space>
      ),
    })),
    [endpoints]
  )

  const onDelete = (intentName) => {
    modal.confirm({
      title: 'Confirm Delete',
      content: `Are you sure you want to delete intent "${intentName}"?`,
      okText: 'Yes, delete',
      cancelText: 'Cancel',
      onOk: async () => {
        try {
          await api.delete(`/intents/${intentName}`)
          msgApi.success('Intent deleted')
          load()
        } catch (e) {
          console.error('Delete failed:', e)
          msgApi.error('Failed to delete intent')
        }
      },
    })
  }

  const onEdit = (record) => {
    setEditing(record)
    form.setFieldsValue({
      ...record,
      examples: (record.examples || []).join('\n'),
    })
    setOpen(true)
  }

  const onSave = async () => {
    try {
      const v = await form.validateFields()
      const examples = (v.examples || '').split('\n').map(s => s.trim()).filter(Boolean)

      modal.confirm({
        title: editing ? 'Confirm Update' : 'Confirm Add',
        content: editing
          ? `Update intent "${v.intent_name}"?`
          : `Add new intent "${v.intent_name}"?`,
        okText: editing ? 'Update' : 'Add',
        cancelText: 'Cancel',
        onOk: async () => {
          try {
            if (editing) {
              await api.put(`/intents/${editing.intent_name}`, { ...v, examples })
              msgApi.success('Intent updated')
            } else {
              await api.post('/intents/add', { ...v, examples })
              msgApi.success('Intent added')
            }
            setOpen(false)
            setEditing(null)
            form.resetFields()
            load()
          } catch (e) {
            console.error('Save failed:', e)
            msgApi.error('Failed to save intent')
          }
        },
      })
    } catch (e) {
      console.error('Validation failed:', e)
    }
  }

  const columns = [
    { title: 'Intent', dataIndex: 'intent_name' },
    { 
      title: 'Endpoint', 
      render: (_, r) => (
        <Space>
          <MethodTag method={r.method} />
          <Typography.Text code>{r.path}</Typography.Text>
        </Space>
      ),
    },
    {
      title: 'Params',
      render: (_, r) => (
        <Space size={[4, 4]} wrap>
          {r.path_params?.map(p => <Tag key={'p-' + p} color="blue">{p}:path</Tag>)}
          {r.query_params?.map(p => <Tag key={'q-' + p} color="green">{p}:query</Tag>)}
          {r.body_params?.map(p => <Tag key={'b-' + p} color="purple">{p}:body</Tag>)}
        </Space>
      ),
    },
    { title: 'Template', dataIndex: 'response_template', ellipsis: true },
    {
      title: 'Actions',
      render: (_, record) => (
        <Space>
          <Button size="small" onClick={() => onEdit(record)}>Edit</Button>
          <Button danger size="small" onClick={() => onDelete(record.intent_name)}>Delete</Button>
        </Space>
      ),
    },
  ]

  return (
    <>
      {/* holders enable themed/context-aware APIs */}
      {modalContextHolder}
      {msgContextHolder}

      <Space style={{ marginBottom: 12 }}>
        <Button type="primary" onClick={() => { setEditing(null); setOpen(true) }}>Add Intent</Button>
        <Button onClick={load} loading={loading}>Refresh</Button>
      </Space>

      <Table rowKey="id" loading={loading} columns={columns} dataSource={intents} />

      <Modal
        title={editing ? 'Edit Intent' : 'Add Intent'}
        open={open}
        onOk={onSave}
        onCancel={() => { setOpen(false); setEditing(null) }}
        okText="Save"
      >
        <Form layout="vertical" form={form}>
          <Form.Item label="Intent name" name="intent_name" rules={[{ required: true }]}>
            <Input placeholder="e.g., get_active_agents" disabled={!!editing} />
          </Form.Item>
          <Form.Item label="Link to Endpoint" name="endpoint_id" rules={[{ required: true }]}>
            <Select options={endpointOptions} showSearch optionFilterProp="label" />
          </Form.Item>

          <Form.Item label="Path params" name="path_params">
            <Select mode="tags" tokenSeparators={[',']} placeholder="urn, buildingId" />
          </Form.Item>
          <Form.Item label="Query params" name="query_params">
            <Select mode="tags" tokenSeparators={[',']} placeholder="date_from, date_to" />
          </Form.Item>
          <Form.Item label="Body params" name="body_params">
            <Select mode="tags" tokenSeparators={[',']} placeholder="enabled, groupsUrns" />
          </Form.Item>

          <Form.Item label="Response template" name="response_template">
            <Input.TextArea placeholder="e.g., Active agents: {names}" autoSize />
          </Form.Item>

          <Form.Item label="Training examples (one per line)" name="examples">
            <Input.TextArea autoSize={{ minRows: 4 }} placeholder={`show me active agents\nlist active agents`} />
          </Form.Item>
        </Form>
      </Modal>
    </>
  )
}

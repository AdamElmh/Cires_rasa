import { Layout, Menu, theme, Button } from 'antd'
import { DatabaseOutlined, DeploymentUnitOutlined, ToolOutlined, MessageOutlined, DashboardOutlined, LogoutOutlined } from '@ant-design/icons'
import { Link, useLocation, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../auth/AuthProvider'

const { Header, Sider, Content } = Layout

export default function AppLayout() {
  const { token } = theme.useToken()
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()

  const selectedKey = '/' + (location.pathname.split('/')[1] || '')

  const items = [
    { key: '/dashboard', icon: <DashboardOutlined />, label: <Link to="/dashboard">Dashboard</Link> },
    { key: '/intents', icon: <DeploymentUnitOutlined />, label: <Link to="/intents">Intents</Link> },
    { key: '/endpoints', icon: <DatabaseOutlined />, label: <Link to="/endpoints">Endpoints</Link> },
    { key: '/training', icon: <ToolOutlined />, label: <Link to="/training">Training</Link> },
    { key: '/test', icon: <MessageOutlined />, label: <Link to="/test">Test Chat</Link> },
  ]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider breakpoint="lg" collapsedWidth="0">
        <div style={{ color: 'white', padding: 16, fontWeight: 700 }}>TracUP Admin</div>
        <Menu theme="dark" mode="inline" selectedKeys={[selectedKey]} items={items} />
      </Sider>
      <Layout>
        <Header style={{ background: token.colorBgContainer, paddingLeft: 16, display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ fontWeight: 600 }}>Chatbot Control Center</div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <span style={{ opacity: 0.7 }}>{user?.username}</span>
            <Button icon={<LogoutOutlined />} onClick={async () => { await logout(); navigate('/login', { replace: true }); }}>
              Logout
            </Button>
          </div>
        </Header>
        <Content style={{ margin: 16 }}>
          <div style={{ padding: 16, background: token.colorBgContainer, borderRadius: 8 }}>
            <Outlet />
          </div>
        </Content>
      </Layout>
    </Layout>
  )
}

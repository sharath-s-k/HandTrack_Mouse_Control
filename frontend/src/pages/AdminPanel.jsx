import { useQuery } from '@tanstack/react-query'
import api from '../services/api'
import { Users, Activity, BarChart3, Shield } from 'lucide-react'

export default function AdminPanel() {
  const { data: users, isLoading: usersLoading } = useQuery({
    queryKey: ['admin-users'],
    queryFn: async () => {
      // Note: This would require an admin endpoint
      return []
    }
  })

  const { data: sessions } = useQuery({
    queryKey: ['admin-sessions'],
    queryFn: async () => {
      // Note: This would require an admin endpoint
      return []
    }
  })

  const stats = [
    {
      name: 'Total Users',
      value: users?.length || 0,
      icon: Users,
      color: 'text-blue-600'
    },
    {
      name: 'Active Sessions',
      value: sessions?.length || 0,
      icon: Activity,
      color: 'text-green-600'
    },
    {
      name: 'Admin Users',
      value: users?.filter(u => u.is_admin).length || 0,
      icon: Shield,
      color: 'text-purple-600'
    }
  ]

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Admin Panel</h1>
        <p className="text-gray-600 mt-2">System administration and monitoring</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.name} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600">{stat.name}</p>
                  <p className="text-2xl font-bold mt-2">{stat.value}</p>
                </div>
                <Icon className={`w-8 h-8 ${stat.color}`} />
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-xl font-semibold mb-4">User Management</h2>
          <p className="text-gray-500 text-center py-8">
            User management features coming soon
          </p>
        </div>

        <div className="card">
          <h2 className="text-xl font-semibold mb-4">System Analytics</h2>
          <p className="text-gray-500 text-center py-8">
            Analytics dashboard coming soon
          </p>
        </div>
      </div>
    </div>
  )
}


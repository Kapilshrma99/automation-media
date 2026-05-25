import React from 'react'
import { Play, CheckCircle, AlertCircle, Upload } from 'lucide-react'
import { StatCard } from './UI'

export const Dashboard = ({ stats }) => {
  const statsData = [
    { label: 'Total Videos', value: stats?.total || 0, icon: Play },
    { label: 'Approved', value: stats?.approved || 0, icon: CheckCircle },
    { label: 'Uploaded', value: stats?.uploaded || 0, icon: Upload },
    { label: 'Failed', value: stats?.failed || 0, icon: AlertCircle }
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-4xl font-bold mb-2">Dashboard</h1>
        <p className="text-gray-400">Overview of your YouTube Shorts generation activity</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {statsData.map((stat, index) => (
          <StatCard key={index} {...stat} />
        ))}
      </div>

      {stats?.pending > 0 && (
        <div className="card p-4 bg-yellow-900 border-yellow-700">
          <p className="text-yellow-200">
            <span className="font-semibold">{stats.pending}</span> videos are pending Telegram approval
          </p>
        </div>
      )}
    </div>
  )
}

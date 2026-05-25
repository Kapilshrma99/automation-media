import React, { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import { Menu, X, Home, Video, PlusCircle } from 'lucide-react'
import GeneratePage from './pages/GeneratePage'
import VideosPage from './pages/VideosPage'
import { Dashboard } from './components/Dashboard'
import { videoAPI } from './services/api'
import './index.css'

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [stats, setStats] = useState(null)

  useEffect(() => {
    loadStats()
    const interval = setInterval(loadStats, 10000)
    return () => clearInterval(interval)
  }, [])

  const loadStats = async () => {
    try {
      const response = await videoAPI.listVideos(0, 1)
      setStats(response.data)
    } catch (error) {
      console.error('Error loading stats:', error)
    }
  }

  return (
    <Router>
      <div className="flex h-screen bg-slate-900">
        {/* Sidebar */}
        <div className={`fixed lg:static w-64 bg-slate-800 border-r border-slate-700 overflow-y-auto transition-transform ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
          <div className="p-6">
            <h1 className="text-2xl font-bold text-blue-400">Faceless</h1>
            <p className="text-sm text-gray-400">YouTube Shorts Generator</p>
          </div>

          <nav className="px-4 space-y-2">
            <Link
              to="/"
              onClick={() => setSidebarOpen(false)}
              className="flex items-center gap-3 px-4 py-2 rounded-lg hover:bg-slate-700 text-gray-100"
            >
              <Home size={20} />
              Dashboard
            </Link>
            <Link
              to="/generate"
              onClick={() => setSidebarOpen(false)}
              className="flex items-center gap-3 px-4 py-2 rounded-lg hover:bg-slate-700 text-gray-100"
            >
              <PlusCircle size={20} />
              Generate
            </Link>
            <Link
              to="/videos"
              onClick={() => setSidebarOpen(false)}
              className="flex items-center gap-3 px-4 py-2 rounded-lg hover:bg-slate-700 text-gray-100"
            >
              <Video size={20} />
              All Videos
            </Link>
          </nav>

          <div className="p-4 mx-4 mt-8 bg-slate-700 rounded-lg border border-slate-600">
            <p className="text-sm text-gray-400">API Status</p>
            <p className="text-green-400 font-semibold">✓ Connected</p>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 flex flex-col overflow-hidden">
          {/* Header */}
          <header className="bg-slate-800 border-b border-slate-700 px-6 py-4 flex items-center justify-between">
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="lg:hidden p-2 hover:bg-slate-700 rounded"
            >
              {sidebarOpen ? <X /> : <Menu />}
            </button>
            <h2 className="text-xl font-semibold">YouTube Shorts Generator MVP</h2>
            <div className="text-sm text-gray-400">
              {stats && `${stats.total} total videos`}
            </div>
          </header>

          {/* Page Content */}
          <main className="flex-1 overflow-y-auto">
            <Routes>
              <Route path="/" element={<Dashboard stats={stats} />} />
              <Route path="/generate" element={<GeneratePage />} />
              <Route path="/videos" element={<VideosPage />} />
            </Routes>
          </main>
        </div>

        {/* Mobile Sidebar Overlay */}
        {sidebarOpen && (
          <div
            className="fixed inset-0 bg-black bg-opacity-50 lg:hidden"
            onClick={() => setSidebarOpen(false)}
          />
        )}
      </div>
    </Router>
  )
}

export default App

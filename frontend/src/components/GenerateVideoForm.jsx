import React, { useState } from 'react'
import { Wand2 } from 'lucide-react'
import { videoAPI } from '../services/api'
import { Loading, Toast } from './UI'

export const GenerateVideoForm = ({ onVideoGenerated }) => {
  const [formData, setFormData] = useState({
    topic: '',
    tone: 'motivational',
    duration: 30
  })
  const [loading, setLoading] = useState(false)
  const [toast, setToast] = useState(null)

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: name === 'duration' ? parseInt(value) : value
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    if (!formData.topic.trim()) {
      setToast({ message: 'Please enter a topic', type: 'warning' })
      return
    }

    setLoading(true)
    try {
      const response = await videoAPI.generateVideo(formData)
      setToast({ message: 'Video generation started!', type: 'success' })
      setFormData({ topic: '', tone: 'motivational', duration: 30 })
      onVideoGenerated(response.data)
    } catch (error) {
      setToast({ message: error.response?.data?.detail || 'Error generating video', type: 'error' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card p-8">
      <div className="flex items-center gap-3 mb-6">
        <Wand2 className="text-blue-400" />
        <h2 className="text-2xl font-bold">Generate New Short</h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div>
          <label className="block text-sm font-medium mb-2">Topic</label>
          <input
            type="text"
            name="topic"
            value={formData.topic}
            onChange={handleChange}
            placeholder="e.g., How to stay productive, AI trends 2024, Fitness tips..."
            className="input-field"
            disabled={loading}
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="block text-sm font-medium mb-2">Tone</label>
            <select
              name="tone"
              value={formData.tone}
              onChange={handleChange}
              className="select-field"
              disabled={loading}
            >
              <option value="motivational">Motivational</option>
              <option value="funny">Funny</option>
              <option value="educational">Educational</option>
              <option value="tech_news">Tech News</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Duration (seconds)</label>
            <select
              name="duration"
              value={formData.duration}
              onChange={handleChange}
              className="select-field"
              disabled={loading}
            >
              <option value={15}>15 seconds</option>
              <option value={30}>30 seconds</option>
              <option value={45}>45 seconds</option>
              <option value={60}>60 seconds</option>
            </select>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="btn btn-primary w-full py-3 font-semibold flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <Loading size="sm" />
              Generating...
            </>
          ) : (
            <>
              <Wand2 size={20} />
              Generate Video
            </>
          )}
        </button>
      </form>

      {toast && (
        <Toast
          message={toast.message}
          type={toast.type}
          onClose={() => setToast(null)}
        />
      )}
    </div>
  )
}

import React, { useState, useEffect } from 'react'
import { videoAPI } from '../services/api'
import { GenerateVideoForm } from '../components/GenerateVideoForm'
import { Loading, Toast } from '../components/UI'

export default function GeneratePage() {
  const [loading, setLoading] = useState(false)
  const [toast, setToast] = useState(null)
  const [recentVideo, setRecentVideo] = useState(null)

  const handleVideoGenerated = (data) => {
    setRecentVideo(data)
    setToast({ message: 'Video queued for generation!', type: 'success' })
  }

  return (
    <div className="container py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">Generate YouTube Short</h1>
        <p className="text-gray-400">
          Create a new AI-generated YouTube Short. Your video will be sent to Telegram for approval.
        </p>
      </div>

      <GenerateVideoForm onVideoGenerated={handleVideoGenerated} />

      {recentVideo && (
        <div className="mt-8 card p-6">
          <h3 className="text-lg font-semibold mb-4">Most Recent Generation</h3>
          <div className="bg-slate-700 rounded p-4">
            <p><span className="text-gray-400">ID:</span> <span className="font-mono">{recentVideo.id}</span></p>
            <p><span className="text-gray-400">Topic:</span> {recentVideo.topic}</p>
            <p><span className="text-gray-400">Status:</span> {recentVideo.status}</p>
            <p className="text-sm text-gray-500 mt-2">
              Video is being generated in the background. Check the Videos page to see updates.
            </p>
          </div>
        </div>
      )}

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

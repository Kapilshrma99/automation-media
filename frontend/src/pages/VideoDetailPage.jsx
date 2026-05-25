import React, { useState, useEffect } from 'react'
import { videoAPI } from '../services/api'
import { Loading, Toast } from '../components/UI'
import { StatusBadge } from '../components/VideoCard'
import { Play, Copy } from 'lucide-react'

export default function VideoDetailPage({ videoId }) {
  const [video, setVideo] = useState(null)
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState(null)

  useEffect(() => {
    loadVideo()
  }, [videoId])

  const loadVideo = async () => {
    try {
      const response = await videoAPI.getVideo(videoId)
      setVideo(response.data)
    } catch (error) {
      setToast({ message: 'Error loading video details', type: 'error' })
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="container py-16 flex items-center justify-center">
        <Loading size="lg" />
      </div>
    )
  }

  if (!video) {
    return (
      <div className="container py-8">
        <div className="card p-8 text-center">
          <p className="text-gray-400">Video not found</p>
        </div>
      </div>
    )
  }

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text)
    setToast({ message: 'Copied to clipboard!', type: 'success' })
  }

  return (
    <div className="container py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">{video.topic}</h1>
        <div className="flex gap-2 items-center">
          <StatusBadge status={video.status} />
          {video.youtube_url && (
            <a
              href={video.youtube_url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-sm btn-primary"
            >
              View on YouTube
            </a>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          {video.video_file_path && (
            <div className="card p-6">
              <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
                <Play size={20} />
                Video Preview
              </h2>
              <video
                src={video.video_file_path}
                controls
                className="w-full rounded-lg"
              />
            </div>
          )}

          {video.script && (
            <div className="card p-6">
              <h2 className="text-lg font-semibold mb-4">Script</h2>
              <div className="bg-slate-700 rounded p-4 text-gray-100 whitespace-pre-wrap">
                {video.script}
              </div>
            </div>
          )}

          {video.versions && video.versions.length > 0 && (
            <div className="card p-6">
              <h2 className="text-lg font-semibold mb-4">Versions</h2>
              <div className="space-y-2">
                {video.versions.map(version => (
                  <div key={version.id} className="bg-slate-700 p-3 rounded flex justify-between">
                    <span>Version {version.version_number}</span>
                    <span className="text-gray-400 text-sm">
                      {new Date(version.created_at).toLocaleDateString()}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="card p-6">
            <h3 className="font-semibold mb-4">Details</h3>
            <div className="space-y-3 text-sm">
              <div>
                <p className="text-gray-400">Status</p>
                <p className="font-semibold">{video.status}</p>
              </div>
              <div>
                <p className="text-gray-400">Tone</p>
                <p className="font-semibold capitalize">{video.tone}</p>
              </div>
              <div>
                <p className="text-gray-400">Duration</p>
                <p className="font-semibold">{video.duration} seconds</p>
              </div>
              <div>
                <p className="text-gray-400">Version</p>
                <p className="font-semibold">{video.current_version}</p>
              </div>
              <div>
                <p className="text-gray-400">Created</p>
                <p className="font-semibold">{new Date(video.created_at).toLocaleDateString()}</p>
              </div>
              {video.youtube_video_id && (
                <div>
                  <p className="text-gray-400">YouTube ID</p>
                  <div className="flex gap-2 items-center">
                    <p className="font-mono text-xs break-all">{video.youtube_video_id}</p>
                    <button
                      onClick={() => copyToClipboard(video.youtube_video_id)}
                      className="btn btn-sm btn-secondary"
                    >
                      <Copy size={14} />
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>

          {video.error_message && (
            <div className="card p-6 bg-red-900 border-red-700">
              <h3 className="font-semibold mb-2 text-red-200">Error</h3>
              <p className="text-sm text-red-100">{video.error_message}</p>
            </div>
          )}
        </div>
      </div>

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

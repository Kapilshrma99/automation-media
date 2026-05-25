import React, { useState, useEffect } from 'react'
import { videoAPI } from '../services/api'
import { VideoCard } from '../components/VideoCard'
import { Modal, Loading, Toast } from '../components/UI'

export default function VideosPage() {
  const [videos, setVideos] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [toast, setToast] = useState(null)
  const [filter, setFilter] = useState('')
  const [selectedVideo, setSelectedVideo] = useState(null)
  const [showPreview, setShowPreview] = useState(false)
  const [showYoutubeUpload, setShowYoutubeUpload] = useState(false)
  const [uploadData, setUploadData] = useState({
    title: '',
    description: '',
    tags: ''
  })

  const loadVideos = async (status = '') => {
    setLoading(true)
    try {
      const response = await videoAPI.listVideos(0, 50, status || null)
      setVideos(response.data.videos)
      setStats(response.data)
    } catch (error) {
      setToast({ message: 'Error loading videos', type: 'error' })
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadVideos(filter)
    const interval = setInterval(() => loadVideos(filter), 5000)
    return () => clearInterval(interval)
  }, [filter])

  const handleApprove = async (video) => {
    try {
      await videoAPI.approveVideo(video.id)
      setToast({ message: 'Video approved!', type: 'success' })
      loadVideos(filter)
    } catch (error) {
      setToast({ message: 'Error approving video', type: 'error' })
    }
  }

  const handleReject = async (video) => {
    try {
      await videoAPI.rejectVideo(video.id)
      setToast({ message: 'Video rejected', type: 'success' })
      loadVideos(filter)
    } catch (error) {
      setToast({ message: 'Error rejecting video', type: 'error' })
    }
  }

  const handleRegenerate = async (video) => {
    try {
      await videoAPI.regenerateVideo(video.id)
      setToast({ message: 'Video regeneration started!', type: 'success' })
      loadVideos(filter)
    } catch (error) {
      setToast({ message: 'Error regenerating video', type: 'error' })
    }
  }

  const handleUpload = (video) => {
    setSelectedVideo(video)
    setUploadData({
      title: video.topic,
      description: `Check out this amazing short about ${video.topic}! 🎬`,
      tags: video.tone
    })
    setShowYoutubeUpload(true)
  }

  const submitYoutubeUpload = async () => {
    try {
      await videoAPI.uploadToYoutube(selectedVideo.id, {
        title: uploadData.title,
        description: uploadData.description,
        tags: uploadData.tags.split(',').map(t => t.trim()),
        made_for_kids: false
      })
      setToast({ message: 'Upload started! Check YouTube soon.', type: 'success' })
      setShowYoutubeUpload(false)
      loadVideos(filter)
    } catch (error) {
      setToast({ message: 'Error uploading to YouTube', type: 'error' })
    }
  }

  if (loading && videos.length === 0) {
    return (
      <div className="container py-16 flex items-center justify-center">
        <Loading size="lg" />
      </div>
    )
  }

  return (
    <div className="container py-8">
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2">All Videos</h1>
        <p className="text-gray-400">Manage your generated YouTube Shorts</p>
      </div>

      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          <div className="card p-4 text-center">
            <p className="text-2xl font-bold text-blue-400">{stats.total}</p>
            <p className="text-sm text-gray-400">Total</p>
          </div>
          <div className="card p-4 text-center">
            <p className="text-2xl font-bold text-yellow-400">{stats.pending}</p>
            <p className="text-sm text-gray-400">Pending</p>
          </div>
          <div className="card p-4 text-center">
            <p className="text-2xl font-bold text-green-400">{stats.approved}</p>
            <p className="text-sm text-gray-400">Approved</p>
          </div>
          <div className="card p-4 text-center">
            <p className="text-2xl font-bold text-purple-400">{stats.uploaded}</p>
            <p className="text-sm text-gray-400">Uploaded</p>
          </div>
          <div className="card p-4 text-center">
            <p className="text-2xl font-bold text-red-400">{stats.failed}</p>
            <p className="text-sm text-gray-400">Failed</p>
          </div>
        </div>
      )}

      <div className="mb-6 flex flex-wrap gap-2">
        <button
          onClick={() => setFilter('')}
          className={`btn btn-sm ${!filter ? 'btn-primary' : 'btn-secondary'}`}
        >
          All
        </button>
        <button
          onClick={() => setFilter('sent_to_telegram')}
          className={`btn btn-sm ${filter === 'sent_to_telegram' ? 'btn-primary' : 'btn-secondary'}`}
        >
          Pending Review
        </button>
        <button
          onClick={() => setFilter('approved')}
          className={`btn btn-sm ${filter === 'approved' ? 'btn-primary' : 'btn-secondary'}`}
        >
          Approved
        </button>
        <button
          onClick={() => setFilter('uploaded')}
          className={`btn btn-sm ${filter === 'uploaded' ? 'btn-primary' : 'btn-secondary'}`}
        >
          Uploaded
        </button>
      </div>

      {videos.length === 0 ? (
        <div className="card p-12 text-center">
          <p className="text-gray-400 mb-4">No videos found</p>
          <p className="text-sm text-gray-500">Generate your first short from the Generate page</p>
        </div>
      ) : (
        <div>
          {videos.map(video => (
            <VideoCard
              key={video.id}
              video={video}
              onPreview={(v) => {
                setSelectedVideo(v)
                setShowPreview(true)
              }}
              onApprove={handleApprove}
              onReject={handleReject}
              onRegenerate={handleRegenerate}
              onUpload={handleUpload}
            />
          ))}
        </div>
      )}

      <Modal
        isOpen={showPreview}
        title={selectedVideo?.topic}
        onClose={() => setShowPreview(false)}
        actions={[
          <button key="close" onClick={() => setShowPreview(false)} className="btn btn-secondary">
            Close
          </button>
        ]}
      >
        {selectedVideo?.video_file_path ? (
          <video
            src={selectedVideo.video_file_path}
            controls
            className="w-full rounded-lg"
            style={{ maxHeight: '600px' }}
          />
        ) : (
          <div className="bg-slate-700 rounded p-12 text-center">
            <p className="text-gray-400">Video still generating...</p>
          </div>
        )}
      </Modal>

      <Modal
        isOpen={showYoutubeUpload}
        title="Upload to YouTube"
        onClose={() => setShowYoutubeUpload(false)}
        actions={[
          <button
            key="cancel"
            onClick={() => setShowYoutubeUpload(false)}
            className="btn btn-secondary"
          >
            Cancel
          </button>,
          <button
            key="upload"
            onClick={submitYoutubeUpload}
            className="btn btn-primary"
          >
            Upload
          </button>
        ]}
      >
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Title</label>
            <input
              type="text"
              value={uploadData.title}
              onChange={(e) => setUploadData(prev => ({ ...prev, title: e.target.value }))}
              className="input-field"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">Description</label>
            <textarea
              value={uploadData.description}
              onChange={(e) => setUploadData(prev => ({ ...prev, description: e.target.value }))}
              className="input-field"
              rows="4"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-2">Tags (comma separated)</label>
            <input
              type="text"
              value={uploadData.tags}
              onChange={(e) => setUploadData(prev => ({ ...prev, tags: e.target.value }))}
              className="input-field"
              placeholder="shorts, ai, entertainment"
            />
          </div>
        </div>
      </Modal>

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

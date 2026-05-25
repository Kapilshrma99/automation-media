import React from 'react'
import { AlertCircle, CheckCircle, Clock, Upload, Trash2 } from 'lucide-react'

const STATUS_CONFIG = {
  pending: { color: 'text-yellow-400', bgColor: 'bg-yellow-900', icon: Clock, label: 'Pending' },
  generated: { color: 'text-blue-400', bgColor: 'bg-blue-900', icon: Clock, label: 'Generated' },
  sent_to_telegram: { color: 'text-blue-400', bgColor: 'bg-blue-900', icon: Clock, label: 'Sent to Telegram' },
  approved: { color: 'text-green-400', bgColor: 'bg-green-900', icon: CheckCircle, label: 'Approved' },
  rejected: { color: 'text-red-400', bgColor: 'bg-red-900', icon: AlertCircle, label: 'Rejected' },
  uploaded: { color: 'text-purple-400', bgColor: 'bg-purple-900', icon: Upload, label: 'Uploaded' },
  failed: { color: 'text-red-400', bgColor: 'bg-red-900', icon: AlertCircle, label: 'Failed' }
}

export const StatusBadge = ({ status }) => {
  const config = STATUS_CONFIG[status] || STATUS_CONFIG.pending
  const Icon = config.icon

  return (
    <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm font-medium ${config.bgColor} ${config.color}`}>
      <Icon size={16} />
      {config.label}
    </div>
  )
}

export const VideoCard = ({ video, onPreview, onApprove, onReject, onRegenerate, onUpload }) => {
  return (
    <div className="card p-6 mb-4">
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <h3 className="text-lg font-semibold mb-2">{video.topic}</h3>
          <div className="flex gap-2 items-center mb-3">
            <StatusBadge status={video.status} />
            {video.current_version > 1 && (
              <span className="text-sm text-gray-400">v{video.current_version}</span>
            )}
          </div>
          <p className="text-sm text-gray-400">
            Created: {new Date(video.created_at).toLocaleDateString()}
          </p>
        </div>
      </div>

      {video.script && (
        <div className="mb-4">
          <p className="text-sm text-gray-300 line-clamp-2">{video.script}</p>
        </div>
      )}

      <div className="flex flex-wrap gap-2">
        {video.video_file_path && (
          <button
            onClick={() => onPreview(video)}
            className="btn btn-sm btn-secondary"
          >
            Preview
          </button>
        )}
        
        {(video.status === 'generated' || video.status === 'sent_to_telegram' || video.status === 'rejected') && (
          <>
            <button
              onClick={() => onApprove(video)}
              className="btn btn-sm btn-success"
            >
              Approve
            </button>
            <button
              onClick={() => onReject(video)}
              className="btn btn-sm btn-danger"
            >
              Reject
            </button>
            <button
              onClick={() => onRegenerate(video)}
              className="btn btn-sm btn-secondary"
            >
              Regenerate
            </button>
          </>
        )}
        
        {video.status === 'approved' && (
          <button
            onClick={() => onUpload(video)}
            className="btn btn-sm btn-primary"
          >
            Upload to YouTube
          </button>
        )}
      </div>

      {video.error_message && (
        <div className="mt-4 p-3 bg-red-900 border border-red-700 rounded text-red-200 text-sm">
          <p className="font-semibold">Error:</p>
          <p>{video.error_message}</p>
        </div>
      )}
    </div>
  )
}

import React from 'react'

export const Modal = ({ isOpen, title, onClose, children, actions }) => {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="card p-6 max-w-2xl w-full mx-4">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold">{title}</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-200 text-2xl"
          >
            ×
          </button>
        </div>

        <div className="mb-6">
          {children}
        </div>

        {actions && (
          <div className="flex gap-2 justify-end">
            {actions}
          </div>
        )}
      </div>
    </div>
  )
}

export const Loading = ({ size = 'md' }) => {
  const sizeClass = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12'
  }[size]

  return (
    <div className={`loading-spinner ${sizeClass}`} />
  )
}

export const Toast = ({ message, type = 'info', onClose }) => {
  React.useEffect(() => {
    const timer = setTimeout(onClose, 3000)
    return () => clearTimeout(timer)
  }, [onClose])

  const bgColor = {
    success: 'bg-green-900 border-green-700 text-green-200',
    error: 'bg-red-900 border-red-700 text-red-200',
    info: 'bg-blue-900 border-blue-700 text-blue-200',
    warning: 'bg-yellow-900 border-yellow-700 text-yellow-200'
  }[type]

  return (
    <div className={`fixed bottom-4 right-4 p-4 rounded-lg border ${bgColor}`}>
      {message}
    </div>
  )
}

export const StatCard = ({ label, value, icon: Icon }) => {
  return (
    <div className="card p-6 flex items-center gap-4">
      {Icon && (
        <div className="flex-shrink-0">
          <Icon className="text-blue-400" size={32} />
        </div>
      )}
      <div className="flex-1">
        <p className="text-gray-400 text-sm">{label}</p>
        <p className="text-3xl font-bold text-white">{value}</p>
      </div>
    </div>
  )
}

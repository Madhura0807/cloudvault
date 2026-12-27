import { useState, useEffect, useRef } from 'react';
import { filesAPI, foldersAPI } from '../services/api';
import { File, Folder } from '../types';
import { Upload, Search, Grid, List, FolderPlus, MoreVertical, Download, Trash2, Edit2, FolderOpen, ArrowLeft } from 'lucide-react';

export default function MyFiles() {
  const [files, setFiles] = useState<File[]>([]);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [currentFolder, setCurrentFolder] = useState<Folder | null>(null);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');
  const [uploading, setUploading] = useState(false);
  const [showCreateFolderModal, setShowCreateFolderModal] = useState(false);
  const [newFolderName, setNewFolderName] = useState('');
  const [showFileMenu, setShowFileMenu] = useState<number | null>(null);
  const [editingFile, setEditingFile] = useState<number | null>(null);
  const [editingFileName, setEditingFileName] = useState('');
  const [showDeleteConfirm, setShowDeleteConfirm] = useState<number | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const dropZoneRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadData();
  }, [currentFolder, searchQuery, sortBy, sortOrder]);

  const loadData = async () => {
    setLoading(true);
    try {
      const [filesResponse, foldersResponse] = await Promise.all([
        filesAPI.getFiles({
          folder_id: currentFolder?.id,
          search: searchQuery || undefined,
          sort_by: sortBy,
          sort_order: sortOrder,
        }),
        foldersAPI.getFolders({ parent_folder_id: currentFolder?.id }),
      ]);
      setFiles(filesResponse.data);
      setFolders(foldersResponse.data);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    try {
      await filesAPI.upload(file, currentFolder?.id);
      loadData();
    } catch (error) {
      console.error('Upload failed:', error);
      alert('Failed to upload file');
    } finally {
      setUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleCreateFolder = async () => {
    if (!newFolderName.trim()) return;

    try {
      await foldersAPI.create({
        name: newFolderName,
        parent_folder_id: currentFolder?.id,
      });
      setNewFolderName('');
      setShowCreateFolderModal(false);
      loadData();
    } catch (error) {
      console.error('Failed to create folder:', error);
      alert('Failed to create folder');
    }
  };

  const handleDownload = async (file: File) => {
    try {
      const response = await filesAPI.downloadFile(file.id);
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.download = file.original_filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Download failed:', error);
      alert('Failed to download file');
    }
  };

  const handleDelete = async (fileId: number) => {
    try {
      await filesAPI.deleteFile(fileId);
      setShowDeleteConfirm(null);
      loadData();
    } catch (error) {
      console.error('Delete failed:', error);
      alert('Failed to delete file');
    }
  };

  const handleRename = async (file: File) => {
    if (!editingFileName.trim()) return;

    try {
      await filesAPI.updateFile(file.id, { original_filename: editingFileName });
      setEditingFile(null);
      loadData();
    } catch (error) {
      console.error('Rename failed:', error);
      alert('Failed to rename file');
    }
  };

  const handleNavigateToFolder = (folder: Folder) => {
    setCurrentFolder(folder);
  };

  const handleNavigateBack = () => {
    if (currentFolder?.parent_folder_id) {
      // Navigate to parent folder
      foldersAPI.getFolder(currentFolder.parent_folder_id).then((response) => {
        setCurrentFolder(response.data);
      });
    } else {
      setCurrentFolder(null);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  const getFileIcon = (mimeType: string) => {
    if (mimeType.startsWith('image/')) return '🖼️';
    if (mimeType === 'application/pdf') return '📄';
    if (mimeType.includes('word')) return '📝';
    if (mimeType === 'text/plain') return '📃';
    if (mimeType.startsWith('video/')) return '🎬';
    if (mimeType === 'application/zip') return '📦';
    return '📁';
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    if (dropZoneRef.current) {
      dropZoneRef.current.classList.add('border-primary-500', 'bg-primary-50');
    }
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    if (dropZoneRef.current) {
      dropZoneRef.current.classList.remove('border-primary-500', 'bg-primary-50');
    }
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    if (dropZoneRef.current) {
      dropZoneRef.current.classList.remove('border-primary-500', 'bg-primary-50');
    }

    const file = e.dataTransfer.files[0];
    if (file) {
      setUploading(true);
      try {
        await filesAPI.upload(file, currentFolder?.id);
        loadData();
      } catch (error) {
        console.error('Upload failed:', error);
        alert('Failed to upload file');
      } finally {
        setUploading(false);
      }
    }
  };

  return (
    <div className="p-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          {currentFolder && (
            <button
              onClick={handleNavigateBack}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ArrowLeft size={20} className="text-gray-600" />
            </button>
          )}
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {currentFolder ? currentFolder.name : 'My Files'}
            </h1>
            {currentFolder && (
              <p className="text-sm text-gray-500 mt-1">
                {folders.length} folders, {files.length} files
              </p>
            )}
          </div>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setShowCreateFolderModal(true)}
            className="btn-secondary flex items-center gap-2"
          >
            <FolderPlus size={18} />
            New Folder
          </button>
          <button
            onClick={() => fileInputRef.current?.click()}
            className="btn-primary flex items-center gap-2"
            disabled={uploading}
          >
            <Upload size={18} />
            {uploading ? 'Uploading...' : 'Upload'}
          </button>
          <input
            ref={fileInputRef}
            type="file"
            onChange={handleFileUpload}
            className="hidden"
            accept=".pdf,.docx,.txt,.png,.jpg,.jpeg,.mp4,.zip"
          />
        </div>
      </div>

      {/* Search and Sort */}
      <div className="flex items-center gap-4 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={20} />
          <input
            type="text"
            placeholder="Search files..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
          />
        </div>
        <select
          value={`${sortBy}-${sortOrder}`}
          onChange={(e) => {
            const [sort, order] = e.target.value.split('-');
            setSortBy(sort);
            setSortOrder(order as 'asc' | 'desc');
          }}
          className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent outline-none"
        >
          <option value="created_at-desc">Newest first</option>
          <option value="created_at-asc">Oldest first</option>
          <option value="name-asc">Name (A-Z)</option>
          <option value="name-desc">Name (Z-A)</option>
          <option value="size-desc">Size (largest)</option>
          <option value="size-asc">Size (smallest)</option>
        </select>
        <div className="flex items-center gap-1 border border-gray-300 rounded-lg p-1">
          <button
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded ${viewMode === 'grid' ? 'bg-primary-100 text-primary-600' : 'text-gray-500 hover:bg-gray-100'}`}
          >
            <Grid size={18} />
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={`p-2 rounded ${viewMode === 'list' ? 'bg-primary-100 text-primary-600' : 'text-gray-500 hover:bg-gray-100'}`}
          >
            <List size={18} />
          </button>
        </div>
      </div>

      {/* Drop Zone */}
      <div
        ref={dropZoneRef}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-xl p-8 mb-6 transition-colors ${
          uploading ? 'border-primary-500 bg-primary-50' : 'border-gray-300'
        }`}
      >
        <div className="text-center">
          <Upload className="mx-auto text-gray-400 mb-2" size={32} />
          <p className="text-gray-600">
            {uploading ? 'Uploading...' : 'Drag and drop files here, or click Upload'}
          </p>
        </div>
      </div>

      {/* Content */}
      {loading ? (
        <div className="animate-pulse space-y-4">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="h-16 bg-gray-200 rounded-lg"></div>
          ))}
        </div>
      ) : folders.length === 0 && files.length === 0 ? (
        <div className="text-center py-12">
          <FolderOpen className="mx-auto text-gray-400" size={48} />
          <p className="text-gray-500 mt-4">No files or folders yet</p>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Folders */}
          {folders.length > 0 && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-3">Folders</h3>
              {viewMode === 'grid' ? (
                <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
                  {folders.map((folder) => (
                    <div
                      key={folder.id}
                      onClick={() => handleNavigateToFolder(folder)}
                      className="p-4 border border-gray-200 rounded-xl hover:border-primary-300 hover:shadow-md transition-all cursor-pointer group"
                    >
                      <div className="aspect-square bg-yellow-50 rounded-lg flex items-center justify-center mb-3">
                        <FolderOpen className="text-yellow-500" size={40} />
                      </div>
                      <p className="text-sm font-medium text-gray-900 truncate">{folder.name}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="space-y-2">
                  {folders.map((folder) => (
                    <div
                      key={folder.id}
                      onClick={() => handleNavigateToFolder(folder)}
                      className="flex items-center gap-4 p-4 hover:bg-gray-50 rounded-lg transition-colors cursor-pointer"
                    >
                      <FolderOpen className="text-yellow-500" size={24} />
                      <p className="text-sm font-medium text-gray-900">{folder.name}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Files */}
          {files.length > 0 && (
            <div>
              <h3 className="text-sm font-medium text-gray-500 mb-3">Files</h3>
              {viewMode === 'grid' ? (
                <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
                  {files.map((file) => (
                    <div
                      key={file.id}
                      className="group relative p-4 border border-gray-200 rounded-xl hover:border-primary-300 hover:shadow-md transition-all"
                    >
                      <div className="aspect-square bg-gray-50 rounded-lg flex items-center justify-center mb-3">
                        <span className="text-4xl">{getFileIcon(file.mime_type)}</span>
                      </div>
                      {editingFile === file.id ? (
                        <input
                          type="text"
                          value={editingFileName}
                          onChange={(e) => setEditingFileName(e.target.value)}
                          onBlur={() => handleRename(file)}
                          onKeyDown={(e) => {
                            if (e.key === 'Enter') handleRename(file);
                            if (e.key === 'Escape') setEditingFile(null);
                          }}
                          className="w-full text-sm font-medium border border-gray-300 rounded px-2 py-1 outline-none focus:ring-2 focus:ring-primary-500"
                          autoFocus
                        />
                      ) : (
                        <p className="text-sm font-medium text-gray-900 truncate">{file.original_filename}</p>
                      )}
                      <p className="text-xs text-gray-500 mt-1">{formatFileSize(file.file_size)}</p>
                      <button
                        onClick={() => setShowFileMenu(showFileMenu === file.id ? null : file.id)}
                        className="absolute top-2 right-2 p-1 hover:bg-gray-100 rounded opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        <MoreVertical size={16} className="text-gray-500" />
                      </button>
                      {showFileMenu === file.id && (
                        <div className="absolute top-10 right-2 bg-white border border-gray-200 rounded-lg shadow-lg py-1 z-10">
                          <button
                            onClick={() => {
                              handleDownload(file);
                              setShowFileMenu(null);
                            }}
                            className="flex items-center gap-2 px-3 py-2 hover:bg-gray-50 w-full text-left text-sm"
                          >
                            <Download size={16} />
                            Download
                          </button>
                          <button
                            onClick={() => {
                              setEditingFile(file.id);
                              setEditingFileName(file.original_filename);
                              setShowFileMenu(null);
                            }}
                            className="flex items-center gap-2 px-3 py-2 hover:bg-gray-50 w-full text-left text-sm"
                          >
                            <Edit2 size={16} />
                            Rename
                          </button>
                          <button
                            onClick={() => {
                              setShowDeleteConfirm(file.id);
                              setShowFileMenu(null);
                            }}
                            className="flex items-center gap-2 px-3 py-2 hover:bg-red-50 text-red-600 w-full text-left text-sm"
                          >
                            <Trash2 size={16} />
                            Delete
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              ) : (
                <div className="space-y-2">
                  {files.map((file) => (
                    <div
                      key={file.id}
                      className="flex items-center gap-4 p-4 hover:bg-gray-50 rounded-lg transition-colors group"
                    >
                      <span className="text-2xl">{getFileIcon(file.mime_type)}</span>
                      <div className="flex-1 min-w-0">
                        {editingFile === file.id ? (
                          <input
                            type="text"
                            value={editingFileName}
                            onChange={(e) => setEditingFileName(e.target.value)}
                            onBlur={() => handleRename(file)}
                            onKeyDown={(e) => {
                              if (e.key === 'Enter') handleRename(file);
                              if (e.key === 'Escape') setEditingFile(null);
                            }}
                            className="w-full text-sm font-medium border border-gray-300 rounded px-2 py-1 outline-none focus:ring-2 focus:ring-primary-500"
                            autoFocus
                          />
                        ) : (
                          <p className="text-sm font-medium text-gray-900 truncate">{file.original_filename}</p>
                        )}
                        <p className="text-xs text-gray-500">{formatFileSize(file.file_size)}</p>
                      </div>
                      <button
                        onClick={() => setShowFileMenu(showFileMenu === file.id ? null : file.id)}
                        className="p-2 hover:bg-gray-100 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        <MoreVertical size={16} className="text-gray-500" />
                      </button>
                      {showFileMenu === file.id && (
                        <div className="absolute right-8 bg-white border border-gray-200 rounded-lg shadow-lg py-1 z-10">
                          <button
                            onClick={() => {
                              handleDownload(file);
                              setShowFileMenu(null);
                            }}
                            className="flex items-center gap-2 px-3 py-2 hover:bg-gray-50 w-full text-left text-sm"
                          >
                            <Download size={16} />
                            Download
                          </button>
                          <button
                            onClick={() => {
                              setEditingFile(file.id);
                              setEditingFileName(file.original_filename);
                              setShowFileMenu(null);
                            }}
                            className="flex items-center gap-2 px-3 py-2 hover:bg-gray-50 w-full text-left text-sm"
                          >
                            <Edit2 size={16} />
                            Rename
                          </button>
                          <button
                            onClick={() => {
                              setShowDeleteConfirm(file.id);
                              setShowFileMenu(null);
                            }}
                            className="flex items-center gap-2 px-3 py-2 hover:bg-red-50 text-red-600 w-full text-left text-sm"
                          >
                            <Trash2 size={16} />
                            Delete
                          </button>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Create Folder Modal */}
      {showCreateFolderModal && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">Create New Folder</h2>
            <input
              type="text"
              value={newFolderName}
              onChange={(e) => setNewFolderName(e.target.value)}
              placeholder="Folder name"
              className="input-field mb-4"
              autoFocus
              onKeyDown={(e) => {
                if (e.key === 'Enter') handleCreateFolder();
                if (e.key === 'Escape') setShowCreateFolderModal(false);
              }}
            />
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setShowCreateFolderModal(false)}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={handleCreateFolder}
                className="btn-primary"
              >
                Create
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {showDeleteConfirm && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <h2 className="text-xl font-semibold mb-4">Delete File</h2>
            <p className="text-gray-600 mb-6">Are you sure you want to delete this file? This action cannot be undone.</p>
            <div className="flex justify-end gap-3">
              <button
                onClick={() => setShowDeleteConfirm(null)}
                className="btn-secondary"
              >
                Cancel
              </button>
              <button
                onClick={() => handleDelete(showDeleteConfirm)}
                className="btn-danger"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

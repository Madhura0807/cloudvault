export interface User {
  id: number;
  name: string;
  email: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
}

export interface File {
  id: number;
  original_filename: string;
  stored_filename: string;
  object_key: string;
  file_size: number;
  mime_type: string;
  owner_id: number;
  folder_id: number | null;
  created_at: string;
  updated_at: string;
}

export interface Folder {
  id: number;
  name: string;
  owner_id: number;
  parent_folder_id: number | null;
  created_at: string;
}

export interface DashboardStats {
  total_storage_used: number;
  total_files: number;
  total_folders: number;
}

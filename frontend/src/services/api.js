// src/services/api.js
/**
 * Centralized API Service - All Endpoints Including AI Features
 * Enhanced for Priority 2,3,4: Flashcard View, Dashboard, Analytics
 */

import axios from 'axios';

const LOCAL_TOKEN_KEY = 'ap_token';
const BASE = process.env.REACT_APP_API_BASE || 'http://127.0.0.1:8000';

// WebSocket configuration
const WS_BASE = process.env.REACT_APP_WS_BASE || 'ws://127.0.0.1:8000';
let webSocket = null;
let reconnectAttempts = 0;
const MAX_RECONNECT_ATTEMPTS = 5;
let messageCallbacks = [];

const apiClient = axios.create({
  baseURL: BASE,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
});

// ============================================================================
// INTERCEPTORS
// ============================================================================

apiClient.interceptors.request.use(
  (config) => {
    try {
      console.log(`🌐 API Request: ${config.method?.toUpperCase()} ${config.url}`);
    } catch (e) {}
    return config;
  },
  (error) => {
    console.error('❌ API Request Error:', error);
    return Promise.reject(error);
  }
);

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('❌ API Response Error:', error.response?.status, error.message);
    
    // Handle 401 Unauthorized - Token expired
    if (error.response?.status === 401) {
      console.warn('Authentication expired. Redirecting to login...');
      // Clear token and redirect to login
      setAuthToken(null);
      window.dispatchEvent(new Event('unauthorized'));
    }
    
    return Promise.reject(error);
  }
);

// ============================================================================
// ERROR HANDLING
// ============================================================================

const extractErrorMessage = (error) => {
  if (!error) return 'Unknown error';
  if (error.response) {
    const data = error.response.data;
    if (!data) return error.response.statusText || 'Request failed';
    if (typeof data === 'string') return data;
    if (Array.isArray(data)) {
      try {
        return data.map((d) => (d?.detail || JSON.stringify(d))).join('; ');
      } catch {
        return String(data);
      }
    }
    if (data.detail) return data.detail;
    if (data.message) return data.message;
    try {
      const s = JSON.stringify(data);
      return s.length > 300 ? s.slice(0, 300) + '...' : s;
    } catch {
      return String(data);
    }
  }
  if (error.message) return error.message;
  return String(error);
};

// ============================================================================
// WEBSOCKET / REAL-TIME
// ============================================================================

export const connectWebSocket = () => {
  try {
    const token = localStorage.getItem(LOCAL_TOKEN_KEY);
    if (!token) {
      console.warn('No authentication token available for WebSocket');
      return null;
    }

    const wsUrl = `${WS_BASE}/ws/1?token=${token}`;  // User ID 1 for demo
    webSocket = new WebSocket(wsUrl);

    webSocket.onopen = () => {
      console.log('✅ WebSocket connected');
      reconnectAttempts = 0;
      window.dispatchEvent(new CustomEvent('websocket-connected'));
    };

    webSocket.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log('📨 WebSocket message:', data);
        
        // Notify all registered callbacks
        messageCallbacks.forEach(callback => {
          try {
            callback(data);
          } catch (err) {
            console.error('Error in WebSocket callback:', err);
          }
        });

        // Dispatch global event for React components
        window.dispatchEvent(new CustomEvent('websocket-message', { detail: data }));
      } catch (err) {
        console.error('Error parsing WebSocket message:', err, event.data);
      }
    };

    webSocket.onerror = (error) => {
      console.error('❌ WebSocket error:', error);
      window.dispatchEvent(new CustomEvent('websocket-error', { detail: error }));
    };

    webSocket.onclose = (event) => {
      console.log('🔌 WebSocket disconnected:', event.code, event.reason);
      window.dispatchEvent(new CustomEvent('websocket-disconnected'));
      
      // Attempt reconnection
      if (reconnectAttempts < MAX_RECONNECT_ATTEMPTS) {
        reconnectAttempts++;
        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts), 30000);
        console.log(`Reconnecting in ${delay}ms... (attempt ${reconnectAttempts}/${MAX_RECONNECT_ATTEMPTS})`);
        setTimeout(connectWebSocket, delay);
      }
    };

    return webSocket;
  } catch (error) {
    console.error('Failed to connect WebSocket:', error);
    return null;
  }
};

export const disconnectWebSocket = () => {
  if (webSocket) {
    webSocket.close(1000, 'User disconnected');
    webSocket = null;
  }
  messageCallbacks = [];
};

export const onWebSocketMessage = (callback) => {
  if (typeof callback === 'function') {
    messageCallbacks.push(callback);
    return () => {
      messageCallbacks = messageCallbacks.filter(cb => cb !== callback);
    };
  }
};

export const sendWebSocketMessage = (message) => {
  if (webSocket && webSocket.readyState === WebSocket.OPEN) {
    try {
      const payload = typeof message === 'string' ? message : JSON.stringify(message);
      webSocket.send(payload);
      return true;
    } catch (error) {
      console.error('Failed to send WebSocket message:', error);
      return false;
    }
  }
  console.warn('WebSocket not connected');
  return false;
};

export const getWebSocketStatus = () => {
  if (!webSocket) return 'disconnected';
  switch (webSocket.readyState) {
    case WebSocket.CONNECTING: return 'connecting';
    case WebSocket.OPEN: return 'connected';
    case WebSocket.CLOSING: return 'closing';
    case WebSocket.CLOSED: return 'disconnected';
    default: return 'unknown';
  }
};

// ============================================================================
// AUTH
// ============================================================================

export const setAuthToken = (token) => {
  if (token) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${token}`;
    try { localStorage.setItem(LOCAL_TOKEN_KEY, token); } catch (_) {}
  } else {
    delete apiClient.defaults.headers.common['Authorization'];
    try { localStorage.removeItem(LOCAL_TOKEN_KEY); } catch (_) {}
    disconnectWebSocket();
  }
};

try {
  const saved = localStorage.getItem(LOCAL_TOKEN_KEY);
  if (saved) {
    apiClient.defaults.headers.common['Authorization'] = `Bearer ${saved}`;
  }
} catch (e) {}

export const login = async (username, password) => {
  try {
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);

    const res = await apiClient.post('/auth/login', params, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });

    const data = res.data;
    if (data?.access_token) {
      setAuthToken(data.access_token);
      // Connect WebSocket after successful login
      setTimeout(connectWebSocket, 500);
    }
    return data;
  } catch (err) {
    const msg = extractErrorMessage(err);
    console.error('Login error:', msg, err);
    throw new Error(msg);
  }
};

export const logout = async () => {
  try {
    await apiClient.post('/auth/logout');
  } catch (err) {
    console.warn('Logout API error (may be expected):', err.message);
  } finally {
    setAuthToken(null);
    window.dispatchEvent(new Event('logged-out'));
  }
};

export const getCurrentUser = async () => {
  try {
    const res = await apiClient.get('/auth/me');
    return res.data;
  } catch (err) {
    const msg = extractErrorMessage(err);
    console.error('getCurrentUser error:', msg, err);
    throw new Error(msg);
  }
};

// ============================================================================
// PRIORITY 2: RFP FLASHCARD & AI ENDPOINTS
// ============================================================================

export const getRFPFlashcard = async (rfpId, includeAI = true, includeComments = true) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.get(`/rfps/${id}/flashcard`, {
      params: { include_ai: includeAI, include_comments: includeComments }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch RFP flashcard.');
  }
};

export const analyzeRFPWithAI = async (rfpId, regenerate = false) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.post(`/rfps/${id}/analyze`, {
      provider: "groq",
      regenerate: regenerate
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to start AI analysis.');
  }
};

export const getRFPAIAnalysis = async (rfpId) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.get(`/rfps/${id}/ai-analysis`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch AI analysis.');
  }
};

export const addRFPComment = async (rfpId, content, commentType = "general", parentCommentId = null) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.post(`/rfps/${id}/comments`, {
      content,
      comment_type: commentType,
      parent_comment_id: parentCommentId
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to add comment.');
  }
};

export const resolveComment = async (rfpId, commentId) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.put(`/rfps/${id}/comments/${commentId}/resolve`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to resolve comment.');
  }
};

export const quickAIAnalyze = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await apiClient.post('/ai/quick-analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Quick AI analysis failed.');
  }
};

export const getAIStats = async () => {
  try {
    const response = await apiClient.get('/ai/stats');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch AI stats.');
  }
};

// ============================================================================
// PRIORITY 3: ENHANCED DASHBOARD
// ============================================================================

export const getEnhancedDashboard = async (filters = {}) => {
  try {
    const response = await apiClient.get('/dashboard/enhanced', { params: filters });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch enhanced dashboard.');
  }
};

// ============================================================================
// PRIORITY 4: ADVANCED ANALYTICS
// ============================================================================

export const getAdvancedAnalytics = async (period = "30d", compareToPrevious = false) => {
  try {
    const response = await apiClient.get('/analytics/advanced', {
      params: { period, compare_to_previous: compareToPrevious }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch advanced analytics.');
  }
};

// ============================================================================
// EXISTING RFP ENDPOINTS (ENHANCED)
// ============================================================================

export const getAllRFPs = async (page = 1, limit = 20, filters = {}) => {
  try {
    const params = { page, limit, ...filters };
    const response = await apiClient.get('/rfps', { params });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch RFPs.');
  }
};

export const getRFPById = async (rfpId) => {
  try {
    const id = Number(rfpId);
    if (!id || isNaN(id)) throw new Error('Invalid RFP ID.');
    const response = await apiClient.get(`/rfps/${id}`);
    return response.data;
  } catch (error) {
    if (error.response?.status === 404) throw new Error('RFP not found.');
    throw new Error(extractErrorMessage(error) || 'Failed to fetch RFP details.');
  }
};

export const uploadRFP = async (file, onUploadProgress = null) => {
  try {
    if (!file || !file.name) throw new Error('No file provided.');
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      throw new Error('Only PDF files are supported.');
    }

    const formData = new FormData();
    formData.append('file', file);

    const response = await apiClient.post('/rfps/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: onUploadProgress || ((e) => {
        if (!e.total) return;
        const pct = Math.round((e.loaded * 100) / e.total);
        console.log(`Upload Progress: ${pct}%`);
      }),
    });

    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to upload RFP.');
  }
};

export const approveRFP = async (rfpId) => {
  try {
    const id = Number(rfpId);
    if (!id || isNaN(id)) throw new Error('Invalid RFP ID.');
    const response = await apiClient.post(`/rfps/${id}/approve`);
    return response.data;
  } catch (error) {
    if (error.response?.status === 404) {
      throw new Error('RFP not found.');
    } else if (error.response?.status === 400) {
      throw new Error(extractErrorMessage(error) || 'RFP is not in the correct status for approval.');
    } else {
      throw new Error(extractErrorMessage(error) || 'Failed to approve RFP.');
    }
  }
};

export const rejectRFP = async (rfpId, reason) => {
  try {
    const id = Number(rfpId);
    if (!id || isNaN(id)) throw new Error('Invalid RFP ID.');
    if (!reason || typeof reason !== 'string') throw new Error('A rejection reason is required.');

    const response = await apiClient.post(`/rfps/${id}/reject`, { reason });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to reject RFP.');
  }
};

export const rejectRFPWithDetails = async (rfpId, reason, comment = null) => {
  try {
    const id = Number(rfpId);
    if (!id || isNaN(id)) throw new Error('Invalid RFP ID.');
    if (!reason) throw new Error('Rejection reason is required.');

    const response = await apiClient.post(`/rfps/${id}/reject-with-details`, {
      reason,
      comment: comment || null
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to reject RFP.');
  }
};

export const getRejectionHistory = async (rfpId) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.get(`/rfps/${id}/rejection-history`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch rejection history.');
  }
};

export const deleteRFP = async (rfpId) => {
  try {
    const id = Number(rfpId);
    if (!id || isNaN(id)) throw new Error('Invalid RFP ID.');
    const response = await apiClient.delete(`/rfps/${id}`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to delete RFP.');
  }
};

export const restoreRFP = async (rfpId) => {
  try {
    const id = Number(rfpId);
    if (!id || isNaN(id)) throw new Error('Invalid RFP ID.');
    const response = await apiClient.post(`/rfps/${id}/restore`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to restore RFP.');
  }
};

export const getRecycleBin = async () => {
  try {
    const response = await apiClient.get('/rfps/recycle-bin/list');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch recycle bin.');
  }
};

export const updateRFPStatus = async (rfpId, newStatus, stage = null, progress = null, notes = null) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.put(`/rfps/${id}/update-status`, {
      new_status: newStatus,
      stage: stage,
      progress: progress,
      notes: notes
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to update RFP status.');
  }
};

export const assignTeamToRFP = async (rfpId, userIds, roles = null) => {
  try {
    const id = Number(rfpId);
    const response = await apiClient.post(`/rfps/${id}/assign-team`, {
      user_ids: userIds,
      roles: roles
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to assign team.');
  }
};

// ============================================================================
// SEARCH ENDPOINTS
// ============================================================================

export const advancedSearch = async (query, filters = {}) => {
  try {
    const params = { q: query, ...filters };
    const response = await apiClient.get('/search', { params });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Search failed');
  }
};

export const getSearchFilters = async () => {
  try {
    const response = await apiClient.get('/search/filters');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch filters');
  }
};

export const getSearchSuggestions = async (query) => {
  try {
    const response = await apiClient.get('/search/suggestions', {
      params: { q: query }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch suggestions');
  }
};

// ============================================================================
// EXPORT ENDPOINTS
// ============================================================================

export const exportRFPsToExcel = async (filters = {}) => {
  try {
    const response = await apiClient.get('/rfps/export/excel', {
      params: filters,
      responseType: 'blob'
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to export Excel');
  }
};

export const exportRFPsToPDF = async (filters = {}) => {
  try {
    const response = await apiClient.get('/rfps/export/pdf', {
      params: filters,
      responseType: 'blob'
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to export PDF');
  }
};

// ============================================================================
// ACTIVITY LOG ENDPOINTS
// ============================================================================

export const getActivityLogs = async (limit = 50, rfpId = null) => {
  try {
    const params = { limit };
    if (rfpId) params.rfp_id = rfpId;
    
    const response = await apiClient.get('/activity-logs', { params });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch activity logs.');
  }
};

// ============================================================================
// NOTIFICATIONS
// ============================================================================

export const getNotifications = async (unreadOnly = false) => {
  try {
    const response = await apiClient.get('/notifications', {
      params: { unread_only: unreadOnly }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch notifications.');
  }
};

export const markNotificationAsRead = async (notificationId) => {
  try {
    const response = await apiClient.post(`/notifications/${notificationId}/read`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to mark notification as read.');
  }
};

export const markAllNotificationsAsRead = async () => {
  try {
    const response = await apiClient.post('/notifications/mark-all-read');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to mark all notifications as read.');
  }
};

// ============================================================================
// STATISTICS
// ============================================================================

export const getStats = async () => {
  try {
    const response = await apiClient.get('/stats');
    return response.data;
  } catch (error) {
    throw new Error('Failed to fetch system statistics.');
  }
};

export const getAnalytics = async () => {
  try {
    const response = await apiClient.get('/analytics/dashboard');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch analytics.');
  }
};

// ============================================================================
// PRICING ENGINE
// ============================================================================

export const getLivePrices = async () => {
  try {
    const response = await apiClient.get('/pricing/live-prices');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch live prices.');
  }
};

export const getPriceTrends = async (metal) => {
  try {
    const response = await apiClient.get(`/pricing/trends/${metal}`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch price trends.');
  }
};

export const calculateCablePricing = async (cableType, lengthMeters, quantity) => {
  try {
    const response = await apiClient.post('/pricing/calculate', null, {
      params: { cable_type: cableType, length_meters: lengthMeters, quantity: quantity }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to calculate pricing.');
  }
};

// ============================================================================
// WEB SCRAPING
// ============================================================================

export const runWebScraping = async () => {
  try {
    const response = await apiClient.post('/scraping/run');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to run web scraping.');
  }
};

// ============================================================================
// UTILITY ENDPOINTS
// ============================================================================

export const createSampleData = async (count = 10) => {
  try {
    const response = await apiClient.post('/utils/create-sample-data', null, {
      params: { count }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to create sample data.');
  }
};

export const cleanupTempFiles = async () => {
  try {
    const response = await apiClient.get('/utils/cleanup-temp');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to cleanup temp files.');
  }
};

export const getHealth = async () => {
  try {
    const response = await apiClient.get('/health');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to get health status.');
  }
};

// ============================================================================
// FILE MANAGEMENT
// ============================================================================

export const downloadFile = async (fileId, fileName = 'download') => {
  try {
    const response = await apiClient.get(`/files/${fileId}`, {
      responseType: 'blob'
    });
    
    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', fileName);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    
    return true;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to download file.');
  }
};

export const downloadFileByPath = async (filePath, fileName = null) => {
  try {
    const response = await apiClient.get(`/files/download`, {
      params: { path: filePath },
      responseType: 'blob'
    });
    
    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', fileName || filePath.split('/').pop());
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
    
    return true;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to download file.');
  }
};

// ============================================================================
// USERS MANAGEMENT
// ============================================================================

export const getAllUsers = async () => {
  try {
    const response = await apiClient.get('/users');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch users.');
  }
};

export const getUserById = async (userId) => {
  try {
    const response = await apiClient.get(`/users/${userId}`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch user.');
  }
};

export const createUser = async (userData) => {
  try {
    const response = await apiClient.post('/users', userData);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to create user.');
  }
};

export const updateUser = async (userId, userData) => {
  try {
    const response = await apiClient.put(`/users/${userId}`, userData);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to update user.');
  }
};

export const deleteUser = async (userId) => {
  try {
    const response = await apiClient.delete(`/users/${userId}`);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to delete user.');
  }
};

// ============================================================================
// DASHBOARD WIDGETS (FOR PRIORITY 3)
// ============================================================================

export const getDashboardWidgets = async () => {
  try {
    const response = await apiClient.get('/dashboard/widgets');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch dashboard widgets.');
  }
};

export const updateDashboardLayout = async (layout) => {
  try {
    const response = await apiClient.post('/dashboard/layout', { layout });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to update dashboard layout.');
  }
};

// ============================================================================
// ANALYTICS EXPORT
// ============================================================================

export const exportAnalyticsData = async (format = 'csv', filters = {}) => {
  try {
    const response = await apiClient.get(`/analytics/export/${format}`, {
      params: filters,
      responseType: 'blob'
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || `Failed to export analytics as ${format}.`);
  }
};

// ============================================================================
// AI CONFIGURATION
// ============================================================================

export const getAIConfig = async () => {
  try {
    const response = await apiClient.get('/ai/config');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch AI configuration.');
  }
};

export const updateAIConfig = async (config) => {
  try {
    const response = await apiClient.put('/ai/config', config);
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to update AI configuration.');
  }
};

export const testAIProvider = async (provider) => {
  try {
    const response = await apiClient.post('/ai/test-provider', { provider });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to test AI provider.');
  }
};

// ============================================================================
// BATCH OPERATIONS
// ============================================================================

export const batchAnalyzeRFPs = async (rfpIds) => {
  try {
    const response = await apiClient.post('/rfps/batch/analyze', { rfp_ids: rfpIds });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to batch analyze RFPs.');
  }
};

export const batchUpdateStatus = async (rfpIds, newStatus) => {
  try {
    const response = await apiClient.post('/rfps/batch/update-status', {
      rfp_ids: rfpIds,
      new_status: newStatus
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to batch update status.');
  }
};

export const batchAssignTeam = async (rfpIds, userIds) => {
  try {
    const response = await apiClient.post('/rfps/batch/assign-team', {
      rfp_ids: rfpIds,
      user_ids: userIds
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to batch assign team.');
  }
};

// ============================================================================
// REAL-TIME MONITORING
// ============================================================================

export const getSystemMetrics = async () => {
  try {
    const response = await apiClient.get('/monitoring/metrics');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch system metrics.');
  }
};

export const getActiveProcesses = async () => {
  try {
    const response = await apiClient.get('/monitoring/processes');
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch active processes.');
  }
};

export const getSystemLogs = async (lines = 100) => {
  try {
    const response = await apiClient.get('/monitoring/logs', {
      params: { lines }
    });
    return response.data;
  } catch (error) {
    throw new Error(extractErrorMessage(error) || 'Failed to fetch system logs.');
  }
};

// ============================================================================
// DEFAULT EXPORT
// ============================================================================

export default {
  // Auth
  setAuthToken,
  login,
  logout,
  getCurrentUser,
  
  // Priority 2: RFP Flashcard & AI
  getRFPFlashcard,
  analyzeRFPWithAI,
  getRFPAIAnalysis,
  addRFPComment,
  resolveComment,
  quickAIAnalyze,
  getAIStats,
  
  // Priority 3: Enhanced Dashboard
  getEnhancedDashboard,
  getDashboardWidgets,
  updateDashboardLayout,
  
  // Priority 4: Advanced Analytics
  getAdvancedAnalytics,
  exportAnalyticsData,
  
  // Existing RFP endpoints
  getAllRFPs,
  getRFPById,
  uploadRFP,
  approveRFP,
  rejectRFP,
  rejectRFPWithDetails,
  getRejectionHistory,
  deleteRFP,
  restoreRFP,
  getRecycleBin,
  updateRFPStatus,
  assignTeamToRFP,
  
  // Batch operations
  batchAnalyzeRFPs,
  batchUpdateStatus,
  batchAssignTeam,
  
  // Search
  advancedSearch,
  getSearchFilters,
  getSearchSuggestions,
  
  // Export
  exportRFPsToExcel,
  exportRFPsToPDF,
  
  // Activity Logs
  getActivityLogs,
  
  // Notifications
  getNotifications,
  markNotificationAsRead,
  markAllNotificationsAsRead,
  
  // Statistics
  getStats,
  getAnalytics,
  
  // Pricing Engine
  getLivePrices,
  getPriceTrends,
  calculateCablePricing,
  
  // Web Scraping
  runWebScraping,
  
  // Utility
  createSampleData,
  cleanupTempFiles,
  getHealth,
  
  // File Management
  downloadFile,
  downloadFileByPath,
  
  // Users Management
  getAllUsers,
  getUserById,
  createUser,
  updateUser,
  deleteUser,
  
  // AI Configuration
  getAIConfig,
  updateAIConfig,
  testAIProvider,
  
  // Monitoring
  getSystemMetrics,
  getActiveProcesses,
  getSystemLogs,
  
  // WebSocket functions
  connectWebSocket,
  disconnectWebSocket,
  onWebSocketMessage,
  sendWebSocketMessage,
  getWebSocketStatus,
};
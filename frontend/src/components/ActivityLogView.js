// src/components/ActivityLogView.js
import React, { useEffect, useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  CircularProgress,
  Alert,
  TextField,
  MenuItem,
  Grid,
  IconButton,
  Tooltip,
  Avatar,
} from '@mui/material';
import RefreshIcon from '@mui/icons-material/Refresh';
import FilterListIcon from '@mui/icons-material/FilterList';
import { getActivityLogs } from '../services/api';

// Action type colors and icons
const ACTION_STYLES = {
  UPLOAD: { color: 'primary', icon: '📤', label: 'Upload' },
  WORKFLOW_STARTED: { color: 'info', icon: '🚀', label: 'Workflow Started' },
  APPROVE: { color: 'success', icon: '✅', label: 'Approved' },
  REJECT: { color: 'error', icon: '❌', label: 'Rejected' },
  DELETE: { color: 'warning', icon: '🗑️', label: 'Deleted' },
  RESTORE: { color: 'success', icon: '♻️', label: 'Restored' },
  ERROR: { color: 'error', icon: '⚠️', label: 'Error' },
  VIEW: { color: 'default', icon: '👁️', label: 'Viewed' },
  UPDATE: { color: 'info', icon: '✏️', label: 'Updated' },
};

function ActivityLogView() {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filterType, setFilterType] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');

  const fetchLogs = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getActivityLogs(100); // Get last 100 logs
      setLogs(data || []);
    } catch (err) {
      console.error('Error fetching activity logs:', err);
      setError(err.message || 'Failed to load activity logs');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, []);

  // Filter logs
  const filteredLogs = logs.filter((log) => {
    const matchesType = filterType === 'all' || log.action_type === filterType;
    const matchesSearch = 
      searchTerm === '' ||
      log.description.toLowerCase().includes(searchTerm.toLowerCase()) ||
      (log.rfp_id && log.rfp_id.toString().includes(searchTerm));
    return matchesType && matchesSearch;
  });

  // Format timestamp
  const formatTimestamp = (timestamp) => {
    if (!timestamp) return 'N/A';
    const date = new Date(timestamp);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} min${diffMins > 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
    
    return date.toLocaleString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  // Get unique action types for filter
  const actionTypes = ['all', ...new Set(logs.map(log => log.action_type))];

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', py: 8 }}>
        <CircularProgress size={60} />
      </Box>
    );
  }

  return (
    <Box sx={{ p: 3 }}>
      {/* Header */}
      <Paper sx={{ p: 3, mb: 3, boxShadow: 2 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Box>
            <Typography variant="h4" fontWeight={700} gutterBottom>
              📋 Activity Log & Audit Trail
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Complete history of all system activities and user actions
            </Typography>
          </Box>
          <Tooltip title="Refresh logs">
            <IconButton onClick={fetchLogs} color="primary">
              <RefreshIcon />
            </IconButton>
          </Tooltip>
        </Box>

        {/* Filters */}
        <Grid container spacing={2} alignItems="center">
          <Grid item xs={12} md={4}>
            <TextField
              fullWidth
              size="small"
              placeholder="Search by description or RFP ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              InputProps={{
                startAdornment: <FilterListIcon sx={{ mr: 1, color: 'text.secondary' }} />,
              }}
            />
          </Grid>
          <Grid item xs={12} md={3}>
            <TextField
              fullWidth
              select
              size="small"
              label="Filter by Action"
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
            >
              {actionTypes.map((type) => (
                <MenuItem key={type} value={type}>
                  {type === 'all' ? 'All Actions' : ACTION_STYLES[type]?.label || type}
                </MenuItem>
              ))}
            </TextField>
          </Grid>
          <Grid item xs={12} md={5}>
            <Box sx={{ display: 'flex', gap: 1, alignItems: 'center' }}>
              <Typography variant="body2" color="text.secondary">
                Showing {filteredLogs.length} of {logs.length} activities
              </Typography>
            </Box>
          </Grid>
        </Grid>
      </Paper>

      {/* Error Alert */}
      {error && (
        <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Activity Table */}
      <TableContainer component={Paper} sx={{ boxShadow: 2 }}>
        <Table>
          <TableHead sx={{ backgroundColor: '#f5f5f5' }}>
            <TableRow>
              <TableCell sx={{ fontWeight: 700 }}>Action</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Description</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>RFP ID</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>User</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Time</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Details</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filteredLogs.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center" sx={{ py: 8 }}>
                  <Typography variant="h6" color="text.secondary">
                    {logs.length === 0 ? '📭 No activity logs yet' : '🔍 No logs match your filters'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    {logs.length === 0 
                      ? 'Start uploading RFPs to see activity here'
                      : 'Try adjusting your search or filter criteria'}
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              filteredLogs.map((log) => {
                const actionStyle = ACTION_STYLES[log.action_type] || { 
                  color: 'default', 
                  icon: '📝', 
                  label: log.action_type 
                };

                return (
                  <TableRow 
                    key={log.id}
                    sx={{ 
                      '&:hover': { backgroundColor: '#f9f9f9' },
                      transition: 'background-color 0.2s'
                    }}
                  >
                    {/* Action Type */}
                    <TableCell>
                      <Chip
                        icon={
                          <Avatar sx={{ width: 20, height: 20, fontSize: '12px' }}>
                            {actionStyle.icon}
                          </Avatar>
                        }
                        label={actionStyle.label}
                        color={actionStyle.color}
                        size="small"
                        sx={{ fontWeight: 600 }}
                      />
                    </TableCell>

                    {/* Description */}
                    <TableCell>
                      <Typography variant="body2" sx={{ maxWidth: 400 }}>
                        {log.description}
                      </Typography>
                    </TableCell>

                    {/* RFP ID */}
                    <TableCell>
                      {log.rfp_id ? (
                        <Chip 
                          label={`#${log.rfp_id}`} 
                          size="small" 
                          variant="outlined"
                          sx={{ fontWeight: 600 }}
                        />
                      ) : (
                        <Typography variant="body2" color="text.secondary">—</Typography>
                      )}
                    </TableCell>

                    {/* User */}
                    <TableCell>
                      <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                        <Avatar sx={{ width: 28, height: 28, fontSize: '12px', bgcolor: 'primary.main' }}>
                          {log.user_id ? `U${log.user_id}` : '?'}
                        </Avatar>
                        <Typography variant="body2">
                          User {log.user_id || 'System'}
                        </Typography>
                      </Box>
                    </TableCell>

                    {/* Timestamp */}
                    <TableCell>
                      <Tooltip title={new Date(log.timestamp).toLocaleString()}>
                        <Typography variant="body2" color="text.secondary">
                          {formatTimestamp(log.timestamp)}
                        </Typography>
                      </Tooltip>
                    </TableCell>

                    {/* Additional Details */}
                    <TableCell>
                      {log.metadata && Object.keys(log.metadata).length > 0 ? (
                        <Tooltip title={JSON.stringify(log.metadata, null, 2)}>
                          <Chip 
                            label="View Details" 
                            size="small" 
                            variant="outlined"
                            clickable
                          />
                        </Tooltip>
                      ) : (
                        <Typography variant="body2" color="text.secondary">—</Typography>
                      )}
                    </TableCell>
                  </TableRow>
                );
              })
            )}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Statistics Footer */}
      {logs.length > 0 && (
        <Paper sx={{ p: 2, mt: 3, boxShadow: 1 }}>
          <Grid container spacing={2}>
            <Grid item xs={12} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="primary" fontWeight={700}>
                  {logs.length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Total Activities
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="success.main" fontWeight={700}>
                  {logs.filter(l => l.action_type === 'APPROVE').length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Approvals
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="error.main" fontWeight={700}>
                  {logs.filter(l => l.action_type === 'REJECT').length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Rejections
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} md={3}>
              <Box sx={{ textAlign: 'center' }}>
                <Typography variant="h6" color="primary" fontWeight={700}>
                  {logs.filter(l => l.action_type === 'UPLOAD').length}
                </Typography>
                <Typography variant="body2" color="text.secondary">
                  Uploads
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </Paper>
      )}
    </Box>
  );
}

export default ActivityLogView;
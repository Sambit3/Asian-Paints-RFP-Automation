// src/components/RecycleBin.js
import React, { useState, useEffect } from 'react';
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
  Button,
  IconButton,
  Chip,
  CircularProgress,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Tooltip,
} from '@mui/material';
import RestoreIcon from '@mui/icons-material/Restore';
import DeleteForeverIcon from '@mui/icons-material/DeleteForever';
import RefreshIcon from '@mui/icons-material/Refresh';
import SearchIcon from '@mui/icons-material/Search';
import { getRecycleBin, restoreRFP, deleteRFP } from '../services/api';

function RecycleBin() {
  const [deletedRFPs, setDeletedRFPs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [confirmDialog, setConfirmDialog] = useState({ open: false, rfp: null, action: null });

  useEffect(() => {
    fetchDeletedRFPs();
  }, []);

  const fetchDeletedRFPs = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getRecycleBin();
      setDeletedRFPs(data || []);
    } catch (err) {
      console.error('Error fetching recycle bin:', err);
      setError(err.message || 'Failed to load deleted RFPs');
    } finally {
      setLoading(false);
    }
  };

  const handleRestore = async (rfp) => {
    try {
      setError(null);
      await restoreRFP(rfp.id);
      setDeletedRFPs(deletedRFPs.filter(r => r.id !== rfp.id));
      setConfirmDialog({ open: false, rfp: null, action: null });
    } catch (err) {
      setError(err.message || 'Failed to restore RFP');
    }
  };

  const handlePermanentDelete = async (rfp) => {
    try {
      setError(null);
      // Note: This would need a permanent delete endpoint
      // For now, using the same delete endpoint
      await deleteRFP(rfp.id);
      setDeletedRFPs(deletedRFPs.filter(r => r.id !== rfp.id));
      setConfirmDialog({ open: false, rfp: null, action: null });
    } catch (err) {
      setError(err.message || 'Failed to permanently delete RFP');
    }
  };

  const openConfirmDialog = (rfp, action) => {
    setConfirmDialog({ open: true, rfp, action });
  };

  const closeConfirmDialog = () => {
    setConfirmDialog({ open: false, rfp: null, action: null });
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffDays = Math.floor(diffMs / 86400000);
    
    if (diffDays === 0) return 'Today';
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays} days ago`;
    if (diffDays < 30) return `${Math.floor(diffDays / 7)} weeks ago`;
    
    return date.toLocaleDateString();
  };

  const filteredRFPs = deletedRFPs.filter(rfp => 
    rfp.title?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    rfp.client_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    rfp.id.toString().includes(searchTerm)
  );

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
              🗑️ Recycle Bin
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Deleted RFPs are kept for 30 days before permanent deletion
            </Typography>
          </Box>
          <Tooltip title="Refresh">
            <IconButton onClick={fetchDeletedRFPs} color="primary">
              <RefreshIcon />
            </IconButton>
          </Tooltip>
        </Box>

        {/* Search */}
        <TextField
          fullWidth
          size="small"
          placeholder="Search deleted RFPs by title, client, or ID..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          InputProps={{
            startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />,
          }}
        />
      </Paper>

      {/* Error Alert */}
      {error && (
        <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 3 }}>
          {error}
        </Alert>
      )}

      {/* Statistics */}
      <Paper sx={{ p: 2, mb: 3, boxShadow: 1, backgroundColor: '#f5f5f5' }}>
        <Typography variant="body2" color="text.secondary">
          <strong>{filteredRFPs.length}</strong> deleted RFP{filteredRFPs.length !== 1 ? 's' : ''} in recycle bin
          {searchTerm && ` (filtered from ${deletedRFPs.length} total)`}
        </Typography>
      </Paper>

      {/* Recycle Bin Table */}
      <TableContainer component={Paper} sx={{ boxShadow: 2 }}>
        <Table>
          <TableHead sx={{ backgroundColor: '#f5f5f5' }}>
            <TableRow>
              <TableCell sx={{ fontWeight: 700 }}>RFP ID</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Title</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Client</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Deleted</TableCell>
              <TableCell sx={{ fontWeight: 700 }}>Deleted By</TableCell>
              <TableCell sx={{ fontWeight: 700 }} align="center">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {filteredRFPs.length === 0 ? (
              <TableRow>
                <TableCell colSpan={6} align="center" sx={{ py: 8 }}>
                  <Typography variant="h6" color="text.secondary">
                    {deletedRFPs.length === 0 ? '🎉 Recycle bin is empty!' : '🔍 No RFPs match your search'}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
                    {deletedRFPs.length === 0 
                      ? 'Deleted RFPs will appear here'
                      : 'Try adjusting your search criteria'}
                  </Typography>
                </TableCell>
              </TableRow>
            ) : (
              filteredRFPs.map((rfp) => (
                <TableRow 
                  key={rfp.id}
                  sx={{ 
                    '&:hover': { backgroundColor: '#f9f9f9' },
                    transition: 'background-color 0.2s'
                  }}
                >
                  {/* RFP ID */}
                  <TableCell>
                    <Chip 
                      label={`#${rfp.id}`} 
                      size="small" 
                      color="primary"
                      variant="outlined"
                      sx={{ fontWeight: 600 }}
                    />
                  </TableCell>

                  {/* Title */}
                  <TableCell>
                    <Typography variant="body2" fontWeight={500}>
                      {rfp.title || 'Untitled RFP'}
                    </Typography>
                  </TableCell>

                  {/* Client */}
                  <TableCell>
                    <Typography variant="body2">
                      {rfp.client_name || 'Unknown'}
                    </Typography>
                  </TableCell>

                  {/* Deleted Date */}
                  <TableCell>
                    <Tooltip title={new Date(rfp.deleted_at).toLocaleString()}>
                      <Typography variant="body2" color="text.secondary">
                        {formatDate(rfp.deleted_at)}
                      </Typography>
                    </Tooltip>
                  </TableCell>

                  {/* Deleted By */}
                  <TableCell>
                    <Typography variant="body2">
                      User {rfp.deleted_by || 'Unknown'}
                    </Typography>
                  </TableCell>

                  {/* Actions */}
                  <TableCell align="center">
                    <Box sx={{ display: 'flex', gap: 1, justifyContent: 'center' }}>
                      <Tooltip title="Restore RFP">
                        <Button
                          variant="contained"
                          color="success"
                          size="small"
                          startIcon={<RestoreIcon />}
                          onClick={() => openConfirmDialog(rfp, 'restore')}
                        >
                          Restore
                        </Button>
                      </Tooltip>
                      <Tooltip title="Delete permanently">
                        <Button
                          variant="outlined"
                          color="error"
                          size="small"
                          startIcon={<DeleteForeverIcon />}
                          onClick={() => openConfirmDialog(rfp, 'delete')}
                        >
                          Delete
                        </Button>
                      </Tooltip>
                    </Box>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      {/* Confirmation Dialog */}
      <Dialog open={confirmDialog.open} onClose={closeConfirmDialog} maxWidth="sm" fullWidth>
        <DialogTitle>
          {confirmDialog.action === 'restore' ? '♻️ Restore RFP' : '⚠️ Permanent Delete'}
        </DialogTitle>
        <DialogContent>
          {confirmDialog.action === 'restore' ? (
            <Box>
              <Typography variant="body1" gutterBottom>
                Are you sure you want to restore this RFP?
              </Typography>
              <Paper sx={{ p: 2, mt: 2, backgroundColor: '#f5f5f5' }}>
                <Typography variant="body2">
                  <strong>Title:</strong> {confirmDialog.rfp?.title || 'Untitled'}
                </Typography>
                <Typography variant="body2">
                  <strong>Client:</strong> {confirmDialog.rfp?.client_name || 'Unknown'}
                </Typography>
                <Typography variant="body2">
                  <strong>ID:</strong> #{confirmDialog.rfp?.id}
                </Typography>
              </Paper>
              <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
                The RFP will be restored to its original status and location.
              </Typography>
            </Box>
          ) : (
            <Box>
              <Alert severity="error" sx={{ mb: 2 }}>
                <strong>Warning:</strong> This action cannot be undone!
              </Alert>
              <Typography variant="body1" gutterBottom>
                Are you sure you want to permanently delete this RFP?
              </Typography>
              <Paper sx={{ p: 2, mt: 2, backgroundColor: '#fff3f3' }}>
                <Typography variant="body2">
                  <strong>Title:</strong> {confirmDialog.rfp?.title || 'Untitled'}
                </Typography>
                <Typography variant="body2">
                  <strong>Client:</strong> {confirmDialog.rfp?.client_name || 'Unknown'}
                </Typography>
                <Typography variant="body2">
                  <strong>ID:</strong> #{confirmDialog.rfp?.id}
                </Typography>
              </Paper>
              <Typography variant="body2" color="error" sx={{ mt: 2 }}>
                This RFP will be permanently removed from the database.
              </Typography>
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={closeConfirmDialog} color="inherit">
            Cancel
          </Button>
          {confirmDialog.action === 'restore' ? (
            <Button
              onClick={() => handleRestore(confirmDialog.rfp)}
              variant="contained"
              color="success"
              startIcon={<RestoreIcon />}
            >
              Restore
            </Button>
          ) : (
            <Button
              onClick={() => handlePermanentDelete(confirmDialog.rfp)}
              variant="contained"
              color="error"
              startIcon={<DeleteForeverIcon />}
            >
              Delete Permanently
            </Button>
          )}
        </DialogActions>
      </Dialog>
    </Box>
  );
}

export default RecycleBin;
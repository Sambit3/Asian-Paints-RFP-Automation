// src/components/RFPDetailModal.js
import React, { useState, useEffect } from 'react';
import {
  Modal,
  Box,
  Typography,
  Button,
  CircularProgress,
  Alert,
  IconButton,
  Divider,
  Chip,
  Paper,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import CancelIcon from '@mui/icons-material/Cancel';
import BusinessIcon from '@mui/icons-material/Business';
import CalendarTodayIcon from '@mui/icons-material/CalendarToday';
import DescriptionIcon from '@mui/icons-material/Description';

import { getRFPById, approveRFP, rejectRFP } from '../services/api';

// Modal style
const modalStyle = {
  position: 'absolute',
  top: '50%',
  left: '50%',
  transform: 'translate(-50%, -50%)',
  width: { xs: '95%', sm: '90%', md: '80%', lg: '70%' },
  maxWidth: 1200,
  maxHeight: '90vh',
  bgcolor: 'background.paper',
  borderRadius: 3,
  boxShadow: 24,
  overflow: 'hidden',
  display: 'flex',
  flexDirection: 'column',
};

const getStatusColor = (status) => {
  switch (status) {
    case 'New': return 'info';
    case 'Awaiting Sales Approval': return 'warning';
    case 'In Analysis': return 'primary';
    case 'Completed': return 'success';
    case 'Rejected': return 'error';
    default: return 'default';
  }
};

const formatDate = (dateString) => {
  if (!dateString) return 'Not specified';
  try {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric', month: 'long', day: 'numeric',
    });
  } catch {
    return 'Invalid date';
  }
};

function RFPDetailModal({ open, onClose, rfpId, onActionSuccess }) {
  const [rfp, setRfp] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionLoading, setActionLoading] = useState(false);
  const [actionError, setActionError] = useState(null);

  // Reject dialog state
  const [isRejectDialogOpen, setIsRejectDialogOpen] = useState(false);
  const [rejectReason, setRejectReason] = useState('');
  const [rejectLoading, setRejectLoading] = useState(false);
  const [rejectError, setRejectError] = useState(null);

  const fetchRFPDetails = async () => {
    if (!rfpId) return;
    try {
      setLoading(true);
      setError(null);
      console.log(`📋 Fetching details for RFP ${rfpId}...`);
      const data = await getRFPById(rfpId);
      console.log('✅ RFP details fetched:', data);
      setRfp(data);
    } catch (err) {
      console.error('❌ Error fetching RFP details:', err);
      setError(err.message || 'Failed to load RFP details.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (open && rfpId) fetchRFPDetails();
    if (!open) {
      // reset transient state when modal closes
      setRfp(null);
      setError(null);
      setActionError(null);
      setRejectReason('');
      setRejectError(null);
    }
  }, [open, rfpId]);

  const handleApprove = async () => {
    setActionLoading(true);
    setActionError(null);

    try {
      console.log(`✅ Approving RFP ${rfpId}...`);
      const result = await approveRFP(rfpId);
      console.log('✅ RFP approved successfully:', result);
      if (onActionSuccess) onActionSuccess(result);
      onClose();
    } catch (err) {
      console.error('❌ Error approving RFP:', err);
      setActionError(err.message || 'Failed to approve RFP. Please try again.');
    } finally {
      setActionLoading(false);
    }
  };

  // Open the reject reason dialog
  const handleRejectClick = () => {
    setRejectReason('');
    setRejectError(null);
    setIsRejectDialogOpen(true);
  };

  // Confirm reject (call API)
  const handleConfirmReject = async () => {
    setRejectLoading(true);
    setRejectError(null);

    try {
      console.log(`⛔ Rejecting RFP ${rfpId} with reason:`, rejectReason);
      const result = await rejectRFP(rfpId, rejectReason);
      console.log('⛔ RFP rejected successfully:', result);
      setIsRejectDialogOpen(false);
      if (onActionSuccess) onActionSuccess(result);
      onClose();
    } catch (err) {
      console.error('❌ Error rejecting RFP:', err);
      setRejectError(err.message || 'Failed to reject RFP. Please try again.');
    } finally {
      setRejectLoading(false);
    }
  };

  const handleClose = () => {
    if (!actionLoading && !rejectLoading) {
      onClose();
    }
  };

  return (
    <Modal open={open} onClose={handleClose} aria-labelledby="rfp-detail-modal-title">
      <Box sx={modalStyle}>
        {/* Header */}
        <Box sx={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          p: 3,
          borderBottom: '1px solid',
          borderColor: 'divider',
          backgroundColor: 'primary.main',
        }}>
          <Typography id="rfp-detail-modal-title" variant="h5" sx={{ fontWeight: 700, color: 'white' }}>
            RFP Details
          </Typography>
          <IconButton onClick={handleClose} disabled={actionLoading || rejectLoading} sx={{ color: 'white' }}>
            <CloseIcon />
          </IconButton>
        </Box>

        {/* Body */}
        <Box sx={{ flex: 1, overflow: 'auto', p: 3 }}>
          {loading && (
            <Box sx={{ display: 'flex', justifyContent: 'center', py: 8 }}>
              <CircularProgress size={60} />
            </Box>
          )}

          {error && !loading && <Alert severity="error" sx={{ mb: 3 }}>{error}</Alert>}

          {actionError && <Alert severity="error" sx={{ mb: 3 }} onClose={() => setActionError(null)}>{actionError}</Alert>}

          {rfp && !loading && (
            <Box>
              <Box sx={{ mb: 3 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 2 }}>
                  <Chip label={rfp.status} color={getStatusColor(rfp.status)} sx={{ fontWeight: 600 }} />
                  <Typography variant="caption" sx={{ color: 'text.secondary' }}>ID: {rfp.id}</Typography>
                </Box>

                <Typography variant="h4" sx={{ fontWeight: 700, mb: 2, color: 'primary.main' }}>
                  {rfp.title || 'Untitled RFP'}
                </Typography>

                <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                    <BusinessIcon sx={{ fontSize: 20, color: 'text.secondary' }} />
                    <Typography variant="body1"><strong>Client:</strong> {rfp.client_name || 'Unknown'}</Typography>
                  </Box>

                  {rfp.submission_deadline && (
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <CalendarTodayIcon sx={{ fontSize: 20, color: 'text.secondary' }} />
                      <Typography variant="body1"><strong>Deadline:</strong> {formatDate(rfp.submission_deadline)}</Typography>
                    </Box>
                  )}

                  {rfp.file_path && (
                    <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                      <DescriptionIcon sx={{ fontSize: 20, color: 'text.secondary' }} />
                      <Typography variant="body1"><strong>File:</strong> {rfp.file_path.split('/').pop()}</Typography>
                    </Box>
                  )}
                </Box>
              </Box>

              <Divider sx={{ my: 3 }} />

              {rfp.status === 'Awaiting Sales Approval' && (
                <Paper elevation={1} sx={{ p: 3, backgroundColor: '#fff8e1', mb: 3 }}>
                  <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, color: 'warning.dark' }}>
                    📋 AI-Generated Summary
                  </Typography>
                  <Typography variant="body1" sx={{ whiteSpace: 'pre-wrap' }}>
                    The AI has extracted metadata and generated an initial summary.
                    This RFP is ready for your review. Please approve to proceed with
                    detailed technical and pricing analysis.
                  </Typography>
                </Paper>
              )}

              {rfp.status === 'Completed' && (
                <>
                  <Paper elevation={1} sx={{ p: 3, mb: 3 }}>
                    <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, color: 'primary.main' }}>
                      🔧 Technical Analysis
                    </Typography>
                    <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap', color: 'text.secondary' }}>
                      Technical compliance analysis has been completed.
                    </Typography>
                  </Paper>

                  <Paper elevation={1} sx={{ p: 3, mb: 3 }}>
                    <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, color: 'primary.main' }}>
                      💰 Pricing Analysis
                    </Typography>
                    <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap', color: 'text.secondary' }}>
                      Pricing breakdown has been generated.
                    </Typography>
                  </Paper>

                  <Paper elevation={1} sx={{ p: 3, backgroundColor: '#e8f5e9' }}>
                    <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, color: 'success.dark' }}>
                      ✅ Final Response Document
                    </Typography>
                    <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
                      A complete, professional RFP response has been generated.
                    </Typography>
                  </Paper>
                </>
              )}

              {rfp.status === 'In Analysis' && (
                <Paper elevation={1} sx={{ p: 3, backgroundColor: '#e3f2fd' }}>
                  <Typography variant="h6" sx={{ fontWeight: 600, mb: 2, color: 'primary.main' }}>
                    🔄 Analysis in Progress
                  </Typography>
                  <Typography variant="body1">
                    Technical and pricing analyses are currently being performed.
                  </Typography>
                </Paper>
              )}
            </Box>
          )}
        </Box>

        {/* Footer / actions */}
        {rfp && rfp.status === 'Awaiting Sales Approval' && (
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2, p: 3, borderTop: '1px solid', borderColor: 'divider', backgroundColor: 'background.default' }}>
            <Button variant="outlined" color="error" startIcon={<CancelIcon />} onClick={handleRejectClick} disabled={actionLoading || rejectLoading} sx={{ minWidth: 120 }}>
              Reject
            </Button>

            <Button variant="contained" color="secondary" startIcon={actionLoading ? <CircularProgress size={20} color="inherit" /> : <CheckCircleIcon />} onClick={handleApprove} disabled={actionLoading || rejectLoading} sx={{ minWidth: 120 }}>
              {actionLoading ? 'Approving...' : 'Approve'}
            </Button>
          </Box>
        )}

        {rfp && rfp.status !== 'Awaiting Sales Approval' && (
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', p: 3, borderTop: '1px solid', borderColor: 'divider', backgroundColor: 'background.default' }}>
            <Button variant="outlined" onClick={handleClose} disabled={actionLoading || rejectLoading} sx={{ minWidth: 120 }}>
              Close
            </Button>
          </Box>
        )}

        {/* Reject Reason Dialog */}
        <Dialog open={isRejectDialogOpen} onClose={() => !rejectLoading && setIsRejectDialogOpen(false)} fullWidth maxWidth="sm">
          <DialogTitle>Reject RFP</DialogTitle>
          <DialogContent>
            <Typography variant="body2" sx={{ mb: 2 }}>
              Please provide a brief reason for rejecting this RFP. This will be saved with the record.
            </Typography>

            {rejectError && <Alert severity="error" sx={{ mb: 2 }}>{rejectError}</Alert>}

            <TextField
              autoFocus
              label="Reject Reason"
              value={rejectReason}
              onChange={(e) => setRejectReason(e.target.value)}
              placeholder="Enter reason for rejection (required)"
              fullWidth
              multiline
              minRows={3}
              disabled={rejectLoading}
            />
          </DialogContent>

          <DialogActions>
            <Button onClick={() => setIsRejectDialogOpen(false)} disabled={rejectLoading}>Cancel</Button>
            <Button onClick={handleConfirmReject} variant="contained" color="error" disabled={rejectLoading || !rejectReason.trim()}>
              {rejectLoading ? <CircularProgress size={18} color="inherit" /> : 'Confirm Reject'}
            </Button>
          </DialogActions>
        </Dialog>
      </Box>
    </Modal>
  );
}

export default RFPDetailModal;

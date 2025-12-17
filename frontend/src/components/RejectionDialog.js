import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  FormControl,
  FormLabel,
  RadioGroup,
  FormControlLabel,
  Radio,
  TextField,
  Box,
  Alert,
  CircularProgress,
} from '@mui/material';
import api from '../services/api';

const REJECTION_REASONS = [
  { value: 'technical_mismatch', label: '⚙️ Technical Mismatch', desc: 'Our capabilities don\'t align' },
  { value: 'pricing_out_of_range', label: '💰 Pricing Out of Range', desc: 'Cost exceeds budget parameters' },
  { value: 'timeline_conflict', label: '⏱️ Timeline Conflict', desc: 'Deadline doesn\'t align with capacity' },
  { value: 'capacity_unavailable', label: '📊 Capacity Unavailable', desc: 'Insufficient resources available' },
  { value: 'quality_concerns', label: '⚠️ Quality Concerns', desc: 'Quality standards cannot be met' },
  { value: 'other', label: '❓ Other Reason', desc: 'Other reason' },
];

export default function RejectionDialog({ open, onClose, rfpId, rfpTitle, onSuccess }) {
  const [selectedReason, setSelectedReason] = useState('');
  const [comment, setComment] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleConfirm = async () => {
    if (!selectedReason) {
      setError('Please select a rejection reason');
      return;
    }

    setLoading(true);
    try {
      await api.post(`/rfps/${rfpId}/reject-with-details`, {
        reason: selectedReason,
        comment: comment || null
      });
      
      onSuccess?.();
      handleClose();
    } catch (err) {
      setError(err.message || 'Failed to reject RFP');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setSelectedReason('');
    setComment('');
    setError(null);
    onClose();
  };

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle sx={{ fontWeight: 700, fontSize: '18px' }}>
        Reject RFP
      </DialogTitle>
      
      <DialogContent sx={{ pt: 3 }}>
        {error && (
          <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ mb: 2, p: 2, backgroundColor: '#f5f5f5', borderRadius: 1 }}>
          <span style={{ fontWeight: 600, color: '#555' }}>{rfpTitle}</span>
        </Box>

        <FormControl component="fieldset" fullWidth sx={{ mb: 3 }}>
          <FormLabel component="legend" sx={{ fontWeight: 700, mb: 2 }}>
            Rejection Reason *
          </FormLabel>
          <RadioGroup
            value={selectedReason}
            onChange={(e) => setSelectedReason(e.target.value)}
          >
            {REJECTION_REASONS.map((reason) => (
              <FormControlLabel
                key={reason.value}
                value={reason.value}
                control={<Radio />}
                label={
                  <Box>
                    <Box sx={{ fontWeight: 600 }}>{reason.label}</Box>
                    <Box sx={{ fontSize: '12px', color: '#666' }}>{reason.desc}</Box>
                  </Box>
                }
                sx={{ mb: 2 }}
              />
            ))}
          </RadioGroup>
        </FormControl>

        <TextField
          fullWidth
          multiline
          rows={4}
          label="Additional Comments (Optional)"
          placeholder="Provide context for this rejection..."
          value={comment}
          onChange={(e) => setComment(e.target.value.slice(0, 500))}
          maxLength={500}
          variant="outlined"
          helperText={`${comment.length} / 500`}
          disabled={loading}
        />
      </DialogContent>

      <DialogActions sx={{ p: 2 }}>
        <Button onClick={handleClose} disabled={loading}>
          Cancel
        </Button>
        <Button
          onClick={handleConfirm}
          variant="contained"
          color="error"
          disabled={loading || !selectedReason}
          startIcon={loading ? <CircularProgress size={20} /> : null}
        >
          {loading ? 'Rejecting...' : 'Confirm Rejection'}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
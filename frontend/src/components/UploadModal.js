/**
 * UploadModal Component
 * 
 * A professional modal dialog for uploading RFP PDF files.
 * Features drag-and-drop functionality, file validation, progress indication,
 * and error handling.
 * 
 * Props:
 * - open: Boolean to control modal visibility
 * - onClose: Function to call when modal should close
 * - onUploadSuccess: Function to call after successful upload
 */

import React, { useState } from 'react';
import {
  Modal,
  Box,
  Typography,
  Button,
  CircularProgress,
  Alert,
  IconButton,
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import PictureAsPdfIcon from '@mui/icons-material/PictureAsPdf';

// Import API service
import { uploadRFP } from '../services/api';


// ============================================================================
// MODAL STYLE CONFIGURATION
// ============================================================================

/**
 * Centered modal box styling
 * Creates a professional, centered dialog with rounded corners
 */
const modalStyle = {
  position: 'absolute',
  top: '50%',
  left: '50%',
  transform: 'translate(-50%, -50%)',
  width: { xs: '90%', sm: 600 },
  maxWidth: 600,
  bgcolor: 'background.paper',
  borderRadius: 3,
  boxShadow: 24,
  p: 0,
  maxHeight: '90vh',
  overflow: 'auto',
};


// ============================================================================
// UPLOADMODAL COMPONENT
// ============================================================================

/**
 * UploadModal Component
 * 
 * Provides a user-friendly interface for uploading RFP PDF files
 * with drag-and-drop support and real-time feedback.
 */
function UploadModal({ open, onClose, onUploadSuccess }) {
  // ============================================================================
  // STATE MANAGEMENT
  // ============================================================================

  // Selected file
  const [selectedFile, setSelectedFile] = useState(null);
  
  // Upload loading state
  const [uploading, setUploading] = useState(false);
  
  // Error message
  const [error, setError] = useState(null);
  
  // Drag over state for visual feedback
  const [isDragOver, setIsDragOver] = useState(false);


  // ============================================================================
  // EVENT HANDLERS
  // ============================================================================

  /**
   * Handle file selection from input
   */
  const handleFileSelect = (event) => {
    const file = event.target.files[0];
    validateAndSetFile(file);
  };

  /**
   * Handle drag over event
   */
  const handleDragOver = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragOver(true);
  };

  /**
   * Handle drag leave event
   */
  const handleDragLeave = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragOver(false);
  };

  /**
   * Handle file drop
   */
  const handleDrop = (event) => {
    event.preventDefault();
    event.stopPropagation();
    setIsDragOver(false);

    const file = event.dataTransfer.files[0];
    validateAndSetFile(file);
  };

  /**
   * Validate and set the selected file
   */
  const validateAndSetFile = (file) => {
    setError(null);

    if (!file) {
      return;
    }

    // Validate file type
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please select a PDF file. Only PDF files are supported.');
      return;
    }

    // Validate file size (max 50MB)
    const maxSize = 50 * 1024 * 1024; // 50MB in bytes
    if (file.size > maxSize) {
      setError('File size exceeds 50MB. Please select a smaller file.');
      return;
    }

    console.log('✅ File selected:', file.name);
    setSelectedFile(file);
  };

  /**
   * Handle upload button click
   */
  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file first.');
      return;
    }

    setUploading(true);
    setError(null);

    try {
      console.log('📤 Starting upload...');
      const result = await uploadRFP(selectedFile);
      
      console.log('✅ Upload successful:', result);
      
      // Call success callback
      if (onUploadSuccess) {
        onUploadSuccess(result);
      }

      // Reset state and close modal
      resetModal();
      onClose();
    } catch (err) {
      console.error('❌ Upload failed:', err);
      setError(err.message || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  /**
   * Reset modal state
   */
  const resetModal = () => {
    setSelectedFile(null);
    setError(null);
    setIsDragOver(false);
    setUploading(false);
  };

  /**
   * Handle modal close
   */
  const handleClose = () => {
    if (!uploading) {
      resetModal();
      onClose();
    }
  };


  // ============================================================================
  // RENDER
  // ============================================================================

  return (
    <Modal
      open={open}
      onClose={handleClose}
      aria-labelledby="upload-modal-title"
      aria-describedby="upload-modal-description"
    >
      <Box sx={modalStyle}>
        {/* Modal Header */}
        <Box
          sx={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            p: 3,
            borderBottom: '1px solid',
            borderColor: 'divider',
            backgroundColor: 'primary.main',
            borderRadius: '12px 12px 0 0',
          }}
        >
          <Typography
            id="upload-modal-title"
            variant="h6"
            sx={{
              fontWeight: 700,
              color: 'white',
            }}
          >
            Upload New RFP
          </Typography>
          <IconButton
            onClick={handleClose}
            disabled={uploading}
            sx={{
              color: 'white',
              '&:hover': {
                backgroundColor: 'rgba(255, 255, 255, 0.1)',
              },
            }}
          >
            <CloseIcon />
          </IconButton>
        </Box>

        {/* Modal Body */}
        <Box sx={{ p: 3 }}>
          {/* Error Alert */}
          {error && (
            <Alert severity="error" sx={{ mb: 3 }} onClose={() => setError(null)}>
              {error}
            </Alert>
          )}

          {/* Dropzone Area */}
          <Box
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
            sx={{
              border: '2px dashed',
              borderColor: isDragOver ? 'secondary.main' : 'divider',
              borderRadius: 2,
              padding: 4,
              textAlign: 'center',
              backgroundColor: isDragOver ? 'rgba(253, 186, 61, 0.05)' : 'background.default',
              cursor: 'pointer',
              transition: 'all 0.3s ease',
              '&:hover': {
                borderColor: 'secondary.main',
                backgroundColor: 'rgba(253, 186, 61, 0.05)',
              },
            }}
            onClick={() => document.getElementById('file-input').click()}
          >
            {/* Upload Icon */}
            <CloudUploadIcon
              sx={{
                fontSize: 64,
                color: isDragOver ? 'secondary.main' : 'text.secondary',
                mb: 2,
              }}
            />

            {/* Instructions */}
            {!selectedFile ? (
              <>
                <Typography variant="h6" sx={{ mb: 1, color: 'text.primary' }}>
                  Drop your PDF file here
                </Typography>
                <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
                  or click to browse your files
                </Typography>
                <Typography variant="caption" sx={{ color: 'text.disabled' }}>
                  Maximum file size: 50MB
                </Typography>
              </>
            ) : (
              // Selected File Display
              <Box>
                <PictureAsPdfIcon
                  sx={{
                    fontSize: 48,
                    color: 'error.main',
                    mb: 1,
                  }}
                />
                <Typography variant="subtitle1" sx={{ fontWeight: 600, mb: 0.5 }}>
                  {selectedFile.name}
                </Typography>
                <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
                  {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                </Typography>
                <Button
                  variant="outlined"
                  size="small"
                  onClick={(e) => {
                    e.stopPropagation();
                    setSelectedFile(null);
                    setError(null);
                  }}
                  disabled={uploading}
                >
                  Choose Different File
                </Button>
              </Box>
            )}

            {/* Hidden File Input */}
            <input
              id="file-input"
              type="file"
              accept=".pdf"
              onChange={handleFileSelect}
              style={{ display: 'none' }}
              disabled={uploading}
            />
          </Box>

          {/* Upload Instructions */}
          <Box sx={{ mt: 2 }}>
            <Typography variant="body2" sx={{ color: 'text.secondary', fontSize: '13px' }}>
              <strong>Note:</strong> The system will automatically extract metadata and generate
              a summary. You'll be able to review and approve before full processing.
            </Typography>
          </Box>
        </Box>

        {/* Modal Footer */}
        <Box
          sx={{
            display: 'flex',
            justifyContent: 'flex-end',
            gap: 2,
            p: 3,
            borderTop: '1px solid',
            borderColor: 'divider',
            backgroundColor: 'background.default',
          }}
        >
          <Button
            variant="outlined"
            onClick={handleClose}
            disabled={uploading}
            sx={{ minWidth: 100 }}
          >
            Cancel
          </Button>
          <Button
            variant="contained"
            color="secondary"
            onClick={handleUpload}
            disabled={!selectedFile || uploading}
            startIcon={
              uploading ? (
                <CircularProgress size={20} color="inherit" />
              ) : (
                <CloudUploadIcon />
              )
            }
            sx={{ minWidth: 100 }}
          >
            {uploading ? 'Uploading...' : 'Upload'}
          </Button>
        </Box>
      </Box>
    </Modal>
  );
}

export default UploadModal;
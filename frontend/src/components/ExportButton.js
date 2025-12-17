import React, { useState } from 'react';
import {
  Button,
  Menu,
  MenuItem,
  CircularProgress,
  Snackbar,
  Alert,
} from '@mui/material';
import FileDownloadIcon from '@mui/icons-material/FileDownload';
import api from '../services/api';

export default function ExportButton({ filters = {} }) {
  const [anchorEl, setAnchorEl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [notification, setNotification] = useState(null);

  const handleMenuOpen = (e) => {
    setAnchorEl(e.currentTarget);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
  };

  const downloadFile = (url, filename) => {
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleExportExcel = async () => {
    setLoading(true);
    try {
      const response = await api.get('/rfps/export/excel', {
        params: filters,
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      downloadFile(url, `rfps_${new Date().toISOString().slice(0,10)}.xlsx`);
      setNotification({ type: 'success', message: '✅ Excel file downloaded successfully!' });
      handleMenuClose();
    } catch (err) {
      setNotification({ type: 'error', message: '❌ Failed to export Excel' });
      console.error('Export error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleExportPDF = async () => {
    setLoading(true);
    try {
      const response = await api.get('/rfps/export/pdf', {
        params: filters,
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      downloadFile(url, `rfps_${new Date().toISOString().slice(0,10)}.pdf`);
      setNotification({ type: 'success', message: '✅ PDF file downloaded successfully!' });
      handleMenuClose();
    } catch (err) {
      setNotification({ type: 'error', message: '❌ Failed to export PDF' });
      console.error('Export error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Button
        variant="contained"
        color="primary"
        startIcon={loading ? <CircularProgress size={20} /> : <FileDownloadIcon />}
        onClick={handleMenuOpen}
        disabled={loading}
      >
        Export
      </Button>

      <Menu anchorEl={anchorEl} open={Boolean(anchorEl)} onClose={handleMenuClose}>
        <MenuItem onClick={handleExportExcel} disabled={loading}>
          📊 Export to Excel
        </MenuItem>
        <MenuItem onClick={handleExportPDF} disabled={loading}>
          📄 Export to PDF
        </MenuItem>
      </Menu>

      <Snackbar
        open={!!notification}
        autoHideDuration={4000}
        onClose={() => setNotification(null)}
      >
        <Alert severity={notification?.type} onClose={() => setNotification(null)}>
          {notification?.message}
        </Alert>
      </Snackbar>
    </>
  );
}
import React, { useEffect, useState } from 'react';
import { Snackbar, Alert, Box, Typography } from '@mui/material';

export default function RealtimeNotification() {
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    const handleUpdate = (event) => {
      const data = event.detail;
      
      const message = {
        id: Date.now(),
        type: data.type,
        content: getMessageContent(data),
        severity: getSeverity(data.type)
      };

      setNotifications(prev => [...prev, message]);
      
      // Auto-remove after 5 seconds
      setTimeout(() => {
        setNotifications(prev => prev.filter(n => n.id !== message.id));
      }, 5000);
    };

    window.addEventListener('rfpUpdate', handleUpdate);
    return () => window.removeEventListener('rfpUpdate', handleUpdate);
  }, []);

  const getMessageContent = (data) => {
    switch (data.type) {
      case 'rfp_rejected':
        return `RFP #${data.rfp_id} has been rejected (${data.reason})`;
      case 'rfp_approved':
        return `RFP #${data.rfp_id} has been approved`;
      case 'status_changed':
        return `RFP #${data.rfp_id} status changed to ${data.status}`;
      default:
        return 'System update received';
    }
  };

  const getSeverity = (type) => {
    if (type.includes('rejected')) return 'error';
    if (type.includes('approved')) return 'success';
    return 'info';
  };

  return (
    <Box sx={{ position: 'fixed', top: 20, right: 20, zIndex: 9999 }}>
      {notifications.map(notif => (
        <Snackbar key={notif.id} open={true} sx={{ mb: 2 }}>
          <Alert severity={notif.severity}>
            {notif.content}
          </Alert>
        </Snackbar>
      ))}
    </Box>
  );
}
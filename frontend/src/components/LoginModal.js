// src/components/LoginModal.js
import React, { useState } from 'react';
import {
  Box,
  Button,
  Dialog,
  DialogContent,
  DialogTitle,
  TextField,
  Typography,
  IconButton
} from '@mui/material';
import CloseIcon from '@mui/icons-material/Close';
import parseApiError from '../utils/parseApiError';
import api, { login, setAuthToken, getCurrentUser } from '../services/api';

export default function LoginModal({ open, onClose, onLoginSuccess }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [errMsg, setErrMsg] = useState(null);

  const handleSubmit = async (e) => {
    e && e.preventDefault();
    setErrMsg(null);
    setLoading(true);

    try {
      const data = await login(username, password);
      // login should return { access_token, token_type, user } per api.js
      const token = data?.access_token || data?.token;
      if (!token) throw new Error('No token received from server');

      // persist token for Axios instance
      setAuthToken(token);

      // optionally fetch user
      let user = null;
      try {
        user = await getCurrentUser();
      } catch (e) {
        // not critical for login flow
      }

      setLoading(false);
      if (onLoginSuccess) onLoginSuccess({ user, token });
      onClose();
    } catch (err) {
      setLoading(false);
      const nice = parseApiError(err);
      setErrMsg(nice);
      console.error('Login error (UI):', err);
    }
  };

  return (
    <Dialog open={open} onClose={onClose}>
      <DialogTitle>
        Sign in
        <IconButton
          onClick={onClose}
          sx={{ position: 'absolute', right: 8, top: 8 }}
        >
          <CloseIcon />
        </IconButton>
      </DialogTitle>

      <DialogContent>
        {errMsg && (
          <Box sx={{ mb: 2, p: 2, backgroundColor: '#fdecea', borderRadius: 1 }}>
            <Typography color="error">{errMsg}</Typography>
          </Box>
        )}

        <Box component="form" onSubmit={handleSubmit} sx={{ display: 'grid', gap: 2, minWidth: 360 }}>
          <TextField
            label="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            required
            fullWidth
          />
          <TextField
            label="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            type="password"
            required
            fullWidth
          />
          <Box sx={{ display: 'flex', justifyContent: 'flex-end', gap: 2 }}>
            <Button onClick={onClose} disabled={loading}>Cancel</Button>
            <Button type="submit" variant="contained" color="primary" disabled={loading}>
              {loading ? 'Signing in...' : 'Sign in'}
            </Button>
          </Box>
        </Box>
      </DialogContent>
    </Dialog>
  );
}

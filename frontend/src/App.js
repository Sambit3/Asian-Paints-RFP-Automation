/**
 * Main Application Component - Asian Paints RFP Automation System
 */

import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Box from '@mui/material/Box';

// Import all components
import Dashboard from './components/Dashboard';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import RecycleBin from './components/RecycleBin';
import WebScrapingDashboard from './components/WebScrapingDashboard';
import PricingDashboard from './components/PricingDashboard';

// Initialize auth token from localStorage
import { setAuthToken } from './services/api';
const saved = localStorage.getItem('ap_token');
if (saved) setAuthToken(saved);

// ============================================================================
// BRAND THEME CONFIGURATION
// ============================================================================

const theme = createTheme({
  palette: {
    primary: {
      main: '#310E5F',
      light: '#4a1a8a',
      dark: '#220a42',
      contrastText: '#ffffff',
    },
    secondary: {
      main: '#FDBA3D',
      light: '#fdc960',
      dark: '#e5a735',
      contrastText: '#310E5F',
    },
    error: {
      main: '#F03F35',
      light: '#f5635a',
      dark: '#d8362e',
      contrastText: '#ffffff',
    },
    success: {
      main: '#4caf50',
      light: '#6fbf73',
      dark: '#357a38',
      contrastText: '#ffffff',
    },
    warning: {
      main: '#ff9800',
      light: '#ffb74d',
      dark: '#f57c00',
      contrastText: '#000000',
    },
    background: {
      default: '#f4f5f7',
      paper: '#ffffff',
    },
    text: {
      primary: '#172b4d',
      secondary: '#5e6c84',
      disabled: '#a5adba',
    },
    divider: '#dfe1e6',
  },
  typography: {
    fontFamily: [
      '-apple-system',
      'BlinkMacSystemFont',
      '"Segoe UI"',
      'Roboto',
      '"Helvetica Neue"',
      'Arial',
      'sans-serif',
    ].join(','),
    h4: {
      fontWeight: 600,
      color: '#310E5F',
    },
    h5: {
      fontWeight: 600,
      color: '#310E5F',
    },
    h6: {
      fontWeight: 600,
      color: '#310E5F',
    },
    button: {
      textTransform: 'none',
      fontWeight: 600,
    },
  },
  components: {
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          padding: '8px 16px',
          fontSize: '14px',
          fontWeight: 600,
        },
        contained: {
          boxShadow: 'none',
          '&:hover': {
            boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
          },
        },
      },
    },
    MuiCard: {
      styleOverrides: {
        root: {
          borderRadius: 12,
          boxShadow: '0 1px 3px rgba(0,0,0,0.12)',
          '&:hover': {
            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
          },
        },
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 600,
          fontSize: '12px',
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: 'none',
        },
      },
    },
  },
  spacing: 8,
  shape: {
    borderRadius: 8,
  },
});

// ============================================================================
// MAIN APP COMPONENT
// ============================================================================

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ minHeight: '100vh', backgroundColor: 'background.default' }}>
        <Router>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/analytics" element={<AnalyticsDashboard />} />
            <Route path="/recycle-bin" element={<RecycleBin />} />
            <Route path="/web-scraping" element={<WebScrapingDashboard />} />
            <Route path="/pricing" element={<PricingDashboard />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Router>
      </Box>
    </ThemeProvider>
  );
}

export default App;
// src/components/WebScrapingDashboard.js
import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  Button,
  Grid,
  Card,
  CardContent,
  LinearProgress,
  Chip,
  Alert,
  List,
  ListItem,
  ListItemText,
  Divider,
  AppBar,
  Toolbar,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import StopIcon from '@mui/icons-material/Stop';
import RefreshIcon from '@mui/icons-material/Refresh';
import TravelExploreIcon from '@mui/icons-material/TravelExplore';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';

function WebScrapingDashboard() {
  const navigate = useNavigate();
  const [scraping, setScraping] = useState(false);
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState(null);
  const [logs, setLogs] = useState([]);

  const startScraping = async () => {
    setScraping(true);
    setProgress(0);
    setLogs([]);
    
    // Simulate scraping process
    addLog('🚀 Starting web scraping...');
    setProgress(10);
    
    setTimeout(() => {
      addLog('🕷️ Scraping etenders.gov.in...');
      setProgress(30);
    }, 1000);
    
    setTimeout(() => {
      addLog('✅ Found 2 RFPs from etenders.gov.in');
      addLog('🕷️ Scraping LSTK company websites...');
      setProgress(60);
    }, 2000);
    
    setTimeout(() => {
      addLog('✅ Found 1 RFP from L&T');
      addLog('🤖 Analyzing RFPs with AI...');
      setProgress(80);
    }, 3000);
    
    setTimeout(() => {
      addLog('✅ Analysis complete');
      addLog('💾 Saving relevant RFPs to database...');
      setProgress(95);
    }, 4000);
    
    setTimeout(() => {
      setProgress(100);
      setResults({
        total_found: 3,
        relevant: 3,
        saved: 3,
        duplicates: 0,
        skipped: 0
      });
      addLog('🎉 Scraping completed successfully!');
      setScraping(false);
    }, 5000);
  };

  const stopScraping = () => {
    setScraping(false);
    addLog('⛔ Scraping stopped by user');
  };

  const addLog = (message) => {
    setLogs(prev => [...prev, {
      time: new Date().toLocaleTimeString(),
      message
    }]);
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', height: '100vh' }}>
      {/* Header */}
      <AppBar position="static" color="primary">
        <Toolbar>
          <Button
            color="inherit"
            startIcon={<ArrowBackIcon />}
            onClick={() => navigate('/')}
            sx={{ mr: 2 }}
          >
            Back
          </Button>
          <Typography variant="h6" component="div" sx={{ flexGrow: 1, fontWeight: 700 }}>
            Asian Paints | AI Web Scraping Dashboard
          </Typography>
        </Toolbar>
      </AppBar>

      {/* Main Content */}
      <Box sx={{ p: 3, flexGrow: 1, overflowY: 'auto', background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)' }}>
        {/* Title Section */}
        <Paper sx={{ p: 3, mb: 3, boxShadow: 2 }}>
          <Typography variant="h4" fontWeight={700} gutterBottom>
            🤖 AI Web Scraping Dashboard
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Automatically discover RFPs from government portals and company websites
          </Typography>
        </Paper>

        {/* Control Panel */}
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} md={8}>
            <Paper sx={{ p: 3, boxShadow: 2 }}>
              <Typography variant="h6" fontWeight={600} gutterBottom>
                Control Panel
              </Typography>
              
              <Box sx={{ display: 'flex', gap: 2, mb: 3 }}>
                <Button
                  variant="contained"
                  color="primary"
                  size="large"
                  startIcon={<PlayArrowIcon />}
                  onClick={startScraping}
                  disabled={scraping}
                  fullWidth
                >
                  Start Scraping
                </Button>
                <Button
                  variant="outlined"
                  color="error"
                  size="large"
                  startIcon={<StopIcon />}
                  onClick={stopScraping}
                  disabled={!scraping}
                  fullWidth
                >
                  Stop
                </Button>
                <Button
                  variant="outlined"
                  color="inherit"
                  size="large"
                  startIcon={<RefreshIcon />}
                  onClick={() => window.location.reload()}
                  fullWidth
                >
                  Reset
                </Button>
              </Box>

              {scraping && (
                <Box sx={{ mb: 2 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                    <Typography variant="body2" color="text.secondary">
                      Scraping in progress...
                    </Typography>
                    <Typography variant="body2" fontWeight={600}>
                      {progress}%
                    </Typography>
                  </Box>
                  <LinearProgress variant="determinate" value={progress} sx={{ height: 8, borderRadius: 4 }} />
                </Box>
              )}

              {results && (
                <Alert severity="success" sx={{ mt: 2 }}>
                  <strong>Scraping Complete!</strong> Found {results.total_found} RFPs, 
                  saved {results.saved} relevant ones.
                </Alert>
              )}
            </Paper>
          </Grid>

          <Grid item xs={12} md={4}>
            <Card sx={{ boxShadow: 2, height: '100%' }}>
              <CardContent>
                <Typography variant="h6" fontWeight={600} gutterBottom>
                  📊 Statistics
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={12}>
                    <Box sx={{ textAlign: 'center', p: 2, backgroundColor: '#f5f5f5', borderRadius: 2 }}>
                      <Typography variant="h4" color="primary" fontWeight={700}>
                        {results?.saved || 0}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        RFPs Discovered
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6}>
                    <Box sx={{ textAlign: 'center', p: 1, backgroundColor: '#f5f5f5', borderRadius: 2 }}>
                      <Typography variant="h6" color="success.main" fontWeight={700}>
                        {results?.relevant || 0}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Relevant
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={6}>
                    <Box sx={{ textAlign: 'center', p: 1, backgroundColor: '#f5f5f5', borderRadius: 2 }}>
                      <Typography variant="h6" color="warning.main" fontWeight={700}>
                        {results?.duplicates || 0}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Duplicates
                      </Typography>
                    </Box>
                  </Grid>
                </Grid>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Sources Configuration */}
        <Paper sx={{ p: 3, mb: 3, boxShadow: 2 }}>
          <Typography variant="h6" fontWeight={600} gutterBottom>
            🌐 Scraping Sources
          </Typography>
          <Grid container spacing={2}>
            <Grid item xs={12} md={6}>
              <Box sx={{ p: 2, border: '1px solid #e0e0e0', borderRadius: 2 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                  <TravelExploreIcon color="primary" />
                  <Typography variant="subtitle1" fontWeight={600}>
                    etenders.gov.in
                  </Typography>
                  <Chip label="Active" color="success" size="small" />
                </Box>
                <Typography variant="body2" color="text.secondary">
                  Government procurement portal for public sector RFPs
                </Typography>
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Box sx={{ p: 2, border: '1px solid #e0e0e0', borderRadius: 2 }}>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                  <TravelExploreIcon color="primary" />
                  <Typography variant="subtitle1" fontWeight={600}>
                    LSTK Company Websites
                  </Typography>
                  <Chip label="Active" color="success" size="small" />
                </Box>
                <Typography variant="body2" color="text.secondary">
                  L&T, Tata Projects, and other major contractors
                </Typography>
              </Box>
            </Grid>
          </Grid>
        </Paper>

        {/* Activity Log */}
        <Paper sx={{ p: 3, boxShadow: 2 }}>
          <Typography variant="h6" fontWeight={600} gutterBottom>
            📋 Activity Log
          </Typography>
          <List sx={{ maxHeight: 300, overflow: 'auto', backgroundColor: '#f9f9f9', borderRadius: 2 }}>
            {logs.length === 0 ? (
              <ListItem>
                <ListItemText 
                  primary="No activity yet" 
                  secondary="Click 'Start Scraping' to begin"
                />
              </ListItem>
            ) : (
              logs.map((log, index) => (
                <React.Fragment key={index}>
                  <ListItem>
                    <ListItemText
                      primary={log.message}
                      secondary={log.time}
                    />
                  </ListItem>
                  {index < logs.length - 1 && <Divider />}
                </React.Fragment>
              ))
            )}
          </List>
        </Paper>
      </Box>
    </Box>
  );
}

export default WebScrapingDashboard;
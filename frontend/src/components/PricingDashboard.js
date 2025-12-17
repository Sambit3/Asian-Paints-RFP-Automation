// src/components/PricingDashboard.js
import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Grid,
  Card,
  CardContent,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  CircularProgress,
  Alert,
  AppBar,
  Toolbar,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';
import TrendingFlatIcon from '@mui/icons-material/TrendingFlat';
import RefreshIcon from '@mui/icons-material/Refresh';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

function PricingDashboard() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [metalPrices, setMetalPrices] = useState(null);
  const [priceHistory, setPriceHistory] = useState([]);
  const [analysis, setAnalysis] = useState(null);

  useEffect(() => {
    fetchPricingData();
  }, []);

  const fetchPricingData = async () => {
    setLoading(true);
    
    // Mock data - in production, fetch from backend
    setTimeout(() => {
      setMetalPrices({
        copper_per_kg: 750.50,
        aluminum_per_kg: 220.30,
        timestamp: new Date().toISOString(),
        source: 'Live API'
      });

      setPriceHistory([
        { date: '11/04', copper: 745, aluminum: 218 },
        { date: '11/05', copper: 748, aluminum: 219 },
        { date: '11/06', copper: 746, aluminum: 217 },
        { date: '11/07', copper: 751, aluminum: 221 },
        { date: '11/08', copper: 749, aluminum: 220 },
        { date: '11/09', copper: 752, aluminum: 222 },
        { date: '11/10', copper: 750, aluminum: 220 },
      ]);

      setAnalysis({
        copper: {
          trend: 'Rising',
          volatility: 7.5,
          recommendation: 'Consider buying soon as prices are increasing',
          change_7d: '+0.67%'
        },
        aluminum: {
          trend: 'Stable',
          volatility: 5.2,
          recommendation: 'Stable market - good time to procure',
          change_7d: '+0.92%'
        }
      });

      setLoading(false);
    }, 1000);
  };

  const getTrendIcon = (trend) => {
    switch (trend) {
      case 'Rising': return <TrendingUpIcon color="error" />;
      case 'Falling': return <TrendingDownIcon color="success" />;
      default: return <TrendingFlatIcon color="info" />;
    }
  };

  const getTrendColor = (trend) => {
    switch (trend) {
      case 'Rising': return 'error';
      case 'Falling': return 'success';
      default: return 'info';
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
        <CircularProgress size={60} />
      </Box>
    );
  }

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
            Asian Paints | Dynamic Pricing Dashboard
          </Typography>
          <Button
            variant="contained"
            color="secondary"
            startIcon={<RefreshIcon />}
            onClick={fetchPricingData}
          >
            Refresh Prices
          </Button>
        </Toolbar>
      </AppBar>

      {/* Main Content */}
      <Box sx={{ p: 3, flexGrow: 1, overflowY: 'auto', background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)' }}>
        {/* Title Section */}
        <Paper sx={{ p: 3, mb: 3, boxShadow: 2 }}>
          <Typography variant="h4" fontWeight={700} gutterBottom>
            💰 Dynamic Pricing Dashboard
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Real-time commodity prices and market intelligence
          </Typography>
        </Paper>

        {/* Current Prices */}
        <Grid container spacing={3} sx={{ mb: 3 }}>
          <Grid item xs={12} md={6}>
            <Card sx={{ boxShadow: 2, borderLeft: '4px solid #d32f2f' }}>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6" fontWeight={600}>
                    🔴 Copper Price
                  </Typography>
                  <Chip 
                    icon={getTrendIcon(analysis.copper.trend)}
                    label={analysis.copper.trend}
                    color={getTrendColor(analysis.copper.trend)}
                    size="small"
                  />
                </Box>
                <Typography variant="h3" fontWeight={700} color="primary" gutterBottom>
                  ₹{metalPrices.copper_per_kg.toFixed(2)}
                </Typography>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  per kilogram
                </Typography>
                <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
                  <Chip label={analysis.copper.change_7d} size="small" color="error" />
                  <Chip label={`Volatility: ${analysis.copper.volatility}%`} size="small" variant="outlined" />
                </Box>
                <Alert severity="info" sx={{ mt: 2 }}>
                  {analysis.copper.recommendation}
                </Alert>
              </CardContent>
            </Card>
          </Grid>

          <Grid item xs={12} md={6}>
            <Card sx={{ boxShadow: 2, borderLeft: '4px solid #2e7d32' }}>
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                  <Typography variant="h6" fontWeight={600}>
                    ⚪ Aluminum Price
                  </Typography>
                  <Chip 
                    icon={getTrendIcon(analysis.aluminum.trend)}
                    label={analysis.aluminum.trend}
                    color={getTrendColor(analysis.aluminum.trend)}
                    size="small"
                  />
                </Box>
                <Typography variant="h3" fontWeight={700} color="success.main" gutterBottom>
                  ₹{metalPrices.aluminum_per_kg.toFixed(2)}
                </Typography>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  per kilogram
                </Typography>
                <Box sx={{ display: 'flex', gap: 2, mt: 2 }}>
                  <Chip label={analysis.aluminum.change_7d} size="small" color="success" />
                  <Chip label={`Volatility: ${analysis.aluminum.volatility}%`} size="small" variant="outlined" />
                </Box>
                <Alert severity="success" sx={{ mt: 2 }}>
                  {analysis.aluminum.recommendation}
                </Alert>
              </CardContent>
            </Card>
          </Grid>
        </Grid>

        {/* Price History Chart */}
        <Paper sx={{ p: 3, mb: 3, boxShadow: 2 }}>
          <Typography variant="h6" fontWeight={600} gutterBottom>
            📈 7-Day Price Trend
          </Typography>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={priceHistory}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
              <XAxis dataKey="date" stroke="#666" />
              <YAxis stroke="#666" />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'white',
                  border: '1px solid #ddd',
                  borderRadius: '8px'
                }}
              />
              <Line 
                type="monotone" 
                dataKey="copper" 
                stroke="#d32f2f" 
                strokeWidth={3}
                dot={{ fill: '#d32f2f', r: 5 }}
                name="Copper (₹/kg)"
              />
              <Line 
                type="monotone" 
                dataKey="aluminum" 
                stroke="#2e7d32" 
                strokeWidth={3}
                dot={{ fill: '#2e7d32', r: 5 }}
                name="Aluminum (₹/kg)"
              />
            </LineChart>
          </ResponsiveContainer>
        </Paper>

        {/* Sample Pricing Table */}
        <Paper sx={{ p: 3, boxShadow: 2 }}>
          <Typography variant="h6" fontWeight={600} gutterBottom>
            💵 Sample Cable Pricing
          </Typography>
          <Typography variant="body2" color="text.secondary" gutterBottom sx={{ mb: 2 }}>
            Based on current metal prices (100m length, 1000 units)
          </Typography>
          <TableContainer>
            <Table>
              <TableHead sx={{ backgroundColor: '#f5f5f5' }}>
                <TableRow>
                  <TableCell sx={{ fontWeight: 700 }}>Cable Type</TableCell>
                  <TableCell sx={{ fontWeight: 700 }}>Metal</TableCell>
                  <TableCell sx={{ fontWeight: 700 }} align="right">Weight/Unit</TableCell>
                  <TableCell sx={{ fontWeight: 700 }} align="right">Total Weight</TableCell>
                  <TableCell sx={{ fontWeight: 700 }} align="right">Price/Unit</TableCell>
                  <TableCell sx={{ fontWeight: 700 }} align="right">Total Price</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                <TableRow sx={{ '&:hover': { backgroundColor: '#f9f9f9' } }}>
                  <TableCell>1.5mm²</TableCell>
                  <TableCell><Chip label="Copper" size="small" color="error" /></TableCell>
                  <TableCell align="right">1.5 kg</TableCell>
                  <TableCell align="right">1,500 kg</TableCell>
                  <TableCell align="right">₹1,688</TableCell>
                  <TableCell align="right"><strong>₹16,88,000</strong></TableCell>
                </TableRow>
                <TableRow sx={{ '&:hover': { backgroundColor: '#f9f9f9' } }}>
                  <TableCell>2.5mm²</TableCell>
                  <TableCell><Chip label="Copper" size="small" color="error" /></TableCell>
                  <TableCell align="right">2.5 kg</TableCell>
                  <TableCell align="right">2,500 kg</TableCell>
                  <TableCell align="right">₹2,814</TableCell>
                  <TableCell align="right"><strong>₹28,14,000</strong></TableCell>
                </TableRow>
                <TableRow sx={{ '&:hover': { backgroundColor: '#f9f9f9' } }}>
                  <TableCell>4.0mm²</TableCell>
                  <TableCell><Chip label="Copper" size="small" color="error" /></TableCell>
                  <TableCell align="right">4.0 kg</TableCell>
                  <TableCell align="right">4,000 kg</TableCell>
                  <TableCell align="right">₹4,502</TableCell>
                  <TableCell align="right"><strong>₹45,02,000</strong></TableCell>
                </TableRow>
                <TableRow sx={{ '&:hover': { backgroundColor: '#f9f9f9' } }}>
                  <TableCell>2.5mm²</TableCell>
                  <TableCell><Chip label="Aluminum" size="small" color="success" /></TableCell>
                  <TableCell align="right">2.0 kg</TableCell>
                  <TableCell align="right">2,000 kg</TableCell>
                  <TableCell align="right">₹660</TableCell>
                  <TableCell align="right"><strong>₹6,60,000</strong></TableCell>
                </TableRow>
              </TableBody>
            </Table>
          </TableContainer>
          <Alert severity="info" sx={{ mt: 2 }}>
            <strong>Note:</strong> Prices include metal cost, manufacturing (30%), overhead (15%), and profit margin (20%)
          </Alert>
        </Paper>
      </Box>
    </Box>
  );
}

export default PricingDashboard;
// src/components/AnalyticsDashboard.js
import React, { useEffect, useState } from 'react';
import {
  Box, Grid, Paper, Typography, CircularProgress, Card, CardContent,
  Button, ButtonGroup, Alert
} from '@mui/material';
import {
  LineChart, Line, XAxis, YAxis, Tooltip, PieChart, Pie, Cell,
  BarChart, Bar, ResponsiveContainer, Legend, CartesianGrid, AreaChart, Area
} from 'recharts';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import TrendingDownIcon from '@mui/icons-material/TrendingDown';
import { getAnalytics } from '../services/api';

const COLORS = ['#1976d2', '#2e7d32', '#ed6c02', '#d32f2f', '#9c27b0', '#0288d1'];

// KPI Card Component with Trend
const KPICard = ({ title, value, suffix, trend, color, inverse = false }) => {
  const isPositive = inverse ? trend < 0 : trend > 0;
  const trendColor = isPositive ? '#2e7d32' : '#d32f2f';
  
  return (
    <Card sx={{ 
      minWidth: 200, 
      borderLeft: `4px solid ${color}`,
      transition: 'all 0.3s ease',
      '&:hover': {
        transform: 'translateY(-4px)',
        boxShadow: 4
      }
    }}>
      <CardContent>
        <Typography variant="subtitle2" color="text.secondary" sx={{ fontWeight: 600, mb: 1 }}>
          {title}
        </Typography>
        <Typography variant="h4" fontWeight={700} sx={{ color, mb: 1 }}>
          {value !== null && value !== undefined ? `${value}${suffix || ''}` : '—'}
        </Typography>
        {trend !== undefined && trend !== null && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
            {isPositive ? (
              <TrendingUpIcon sx={{ fontSize: 18, color: trendColor }} />
            ) : (
              <TrendingDownIcon sx={{ fontSize: 18, color: trendColor }} />
            )}
            <Typography variant="body2" sx={{ color: trendColor, fontWeight: 600 }}>
              {Math.abs(trend)}% vs previous period
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  );
};

// Custom Pie Chart Label
const renderCustomLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, percent }) => {
  const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
  const x = cx + radius * Math.cos(-midAngle * Math.PI / 180);
  const y = cy + radius * Math.sin(-midAngle * Math.PI / 180);

  return (
    <text 
      x={x} 
      y={y} 
      fill="white" 
      textAnchor={x > cx ? 'start' : 'end'} 
      dominantBaseline="central"
      fontWeight="bold"
      fontSize="14"
    >
      {`${(percent * 100).toFixed(0)}%`}
    </text>
  );
};

export default function AnalyticsDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [timeRange, setTimeRange] = useState(30); // Default 30 days

  const fetchData = async (days) => {
    try {
      setLoading(true);
      setError(null);
      const res = await getAnalytics();
      setData(res);
    } catch (err) {
      console.error('Analytics fetch error:', err);
      setError(err.message || 'Failed to load analytics');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData(timeRange);
  }, [timeRange]);

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', py: 8 }}>
        <CircularProgress size={60} />
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="error" onClose={() => setError(null)}>
          {error}
        </Alert>
      </Box>
    );
  }

  if (!data) {
    return (
      <Box sx={{ p: 3 }}>
        <Alert severity="info">No analytics data available</Alert>
      </Box>
    );
  }

  const { kpis, charts, metrics } = data;

  return (
    <Box sx={{ p: 3, background: 'linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%)', minHeight: '100vh' }}>
      {/* Header */}
      <Box sx={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center', 
        mb: 3,
        backgroundColor: 'white',
        p: 3,
        borderRadius: 2,
        boxShadow: 1
      }}>
        <Box>
          <Typography variant="h4" fontWeight={700} sx={{ mb: 0.5 }}>
            📊 Analytics Dashboard
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Real-time insights and performance metrics
          </Typography>
        </Box>
        
        <ButtonGroup variant="contained" sx={{ boxShadow: 2 }}>
          {[7, 30, 90, 365].map((days) => (
            <Button
              key={days}
              onClick={() => setTimeRange(days)}
              sx={{
                backgroundColor: timeRange === days ? '#1976d2' : '#e0e0e0',
                color: timeRange === days ? 'white' : 'text.primary',
                '&:hover': {
                  backgroundColor: timeRange === days ? '#1565c0' : '#d5d5d5',
                },
              }}
            >
              {days === 365 ? '1 Year' : `${days} Days`}
            </Button>
          ))}
        </ButtonGroup>
      </Box>

      {/* KPI Cards */}
      <Grid container spacing={2} mb={3}>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Total RFPs"
            value={kpis.total_rfps}
            trend={kpis.rfp_growth}
            color="#1976d2"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Approval Rate"
            value={kpis.approval_rate}
            suffix="%"
            trend={kpis.approval_trend}
            color="#2e7d32"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Avg Processing Time"
            value={kpis.avg_processing_time}
            suffix="h"
            trend={kpis.processing_trend}
            color="#ed6c02"
            inverse={true}
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <KPICard
            title="Success Rate"
            value={kpis.success_rate}
            suffix="%"
            trend={kpis.success_trend}
            color="#9c27b0"
          />
        </Grid>
      </Grid>

      <Grid container spacing={2}>
        {/* RFPs Over Time */}
        <Grid item xs={12} md={8}>
          <Paper sx={{ p: 3, boxShadow: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>
              📈 RFP Submissions Over Time
            </Typography>
            <Typography variant="caption" color="text.secondary" display="block" mb={2}>
              Daily submission trends
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <AreaChart data={charts.rfps_over_time}>
                <defs>
                  <linearGradient id="colorRfps" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#1976d2" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#1976d2" stopOpacity={0}/>
                  </linearGradient>
                </defs>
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
                <Area 
                  type="monotone" 
                  dataKey="count" 
                  stroke="#1976d2" 
                  fillOpacity={1} 
                  fill="url(#colorRfps)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Status Distribution */}
        <Grid item xs={12} md={4}>
          <Paper sx={{ p: 3, boxShadow: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>
              🎯 Status Distribution
            </Typography>
            <Typography variant="caption" color="text.secondary" display="block" mb={2}>
              Current RFP states
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={charts.status_distribution}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={renderCustomLabel}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {charts.status_distribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
            <Box sx={{ mt: 2, display: 'flex', flexDirection: 'column', gap: 1 }}>
              {charts.status_distribution.map((item, index) => (
                <Box key={index} sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Box 
                    sx={{ 
                      width: 12, 
                      height: 12, 
                      borderRadius: '3px',
                      backgroundColor: COLORS[index % COLORS.length] 
                    }} 
                  />
                  <Typography variant="body2" sx={{ flex: 1 }}>{item.name}</Typography>
                  <Typography variant="body2" fontWeight={600}>{item.value}</Typography>
                </Box>
              ))}
            </Box>
          </Paper>
        </Grid>

        {/* Top Clients */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, boxShadow: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>
              🏢 Top Clients
            </Typography>
            <Typography variant="caption" color="text.secondary" display="block" mb={2}>
              RFPs by client organization
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={charts.rfps_by_client}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
                <XAxis dataKey="client" angle={-45} textAnchor="end" height={100} stroke="#666" />
                <YAxis stroke="#666" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'white',
                    border: '1px solid #ddd',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="count" fill="#1976d2" radius={[8, 8, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Processing Time Trend */}
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3, boxShadow: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>
              ⏱️ Processing Time Trend
            </Typography>
            <Typography variant="caption" color="text.secondary" display="block" mb={2}>
              Average hours to process
            </Typography>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={charts.processing_time_trend}>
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
                  dataKey="avg_hours" 
                  stroke="#ed6c02" 
                  strokeWidth={3}
                  dot={{ fill: '#ed6c02', r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Paper>
        </Grid>

        {/* Approval Funnel */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, boxShadow: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>
              🔄 Approval Funnel
            </Typography>
            <Typography variant="caption" color="text.secondary" display="block" mb={2}>
              RFP journey from submission to completion
            </Typography>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 3 }}>
              {charts.approval_funnel.map((stage, index) => {
                const maxCount = charts.approval_funnel[0].count;
                const widthPercent = (stage.count / maxCount) * 100;
                
                return (
                  <Box key={index} sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                    <Box
                      sx={{
                        width: `${widthPercent}%`,
                        minWidth: 200,
                        height: 60,
                        backgroundColor: COLORS[index],
                        borderRadius: 2,
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        px: 3,
                        color: 'white',
                        fontWeight: 600,
                        boxShadow: 2,
                        transition: 'all 0.3s ease',
                        '&:hover': {
                          transform: 'translateX(10px)',
                          boxShadow: 4
                        }
                      }}
                    >
                      <Typography fontWeight={600}>{stage.stage}</Typography>
                      <Typography 
                        sx={{ 
                          backgroundColor: 'rgba(255,255,255,0.2)', 
                          px: 2, 
                          py: 0.5, 
                          borderRadius: 1,
                          fontWeight: 700
                        }}
                      >
                        {stage.count}
                      </Typography>
                    </Box>
                    {index < charts.approval_funnel.length - 1 && (
                      <Typography variant="h6" color="text.secondary">→</Typography>
                    )}
                  </Box>
                );
              })}
            </Box>
          </Paper>
        </Grid>

        {/* Detailed Metrics Table */}
        <Grid item xs={12}>
          <Paper sx={{ p: 3, boxShadow: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>
              📊 Detailed Performance Metrics
            </Typography>
            <Typography variant="caption" color="text.secondary" display="block" mb={3}>
              Comprehensive system statistics
            </Typography>
            <Box sx={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                <thead>
                  <tr style={{ backgroundColor: '#f5f5f5' }}>
                    <th style={{ padding: '12px', textAlign: 'left', borderBottom: '2px solid #ddd' }}>Metric</th>
                    <th style={{ padding: '12px', textAlign: 'left', borderBottom: '2px solid #ddd' }}>Value</th>
                    <th style={{ padding: '12px', textAlign: 'left', borderBottom: '2px solid #ddd' }}>Change</th>
                    <th style={{ padding: '12px', textAlign: 'left', borderBottom: '2px solid #ddd' }}>Benchmark</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ '&:hover': { backgroundColor: '#f9f9f9' } }}>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>Average Approval Time</td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee', fontWeight: 700, color: '#1976d2' }}>
                      {metrics.avg_approval_time}h
                    </td>
                    <td style={{ 
                      padding: '12px', 
                      borderBottom: '1px solid #eee',
                      color: metrics.approval_time_trend > 0 ? '#d32f2f' : '#2e7d32',
                      fontWeight: 600
                    }}>
                      {metrics.approval_time_trend > 0 ? '+' : ''}{metrics.approval_time_trend}%
                    </td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>24h</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>Rejection Rate</td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee', fontWeight: 700, color: '#1976d2' }}>
                      {metrics.rejection_rate}%
                    </td>
                    <td style={{ 
                      padding: '12px', 
                      borderBottom: '1px solid #eee',
                      color: metrics.rejection_trend > 0 ? '#d32f2f' : '#2e7d32',
                      fontWeight: 600
                    }}>
                      {metrics.rejection_trend > 0 ? '+' : ''}{metrics.rejection_trend}%
                    </td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>&lt;15%</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>AI Accuracy Score</td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee', fontWeight: 700, color: '#1976d2' }}>
                      {metrics.ai_accuracy}%
                    </td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee', color: '#2e7d32', fontWeight: 600 }}>
                      +{metrics.ai_accuracy_trend}%
                    </td>
                    <td style={{ padding: '12px', borderBottom: '1px solid #eee' }}>&gt;85%</td>
                  </tr>
                  <tr>
                    <td style={{ padding: '12px' }}>Active Users</td>
                    <td style={{ padding: '12px', fontWeight: 700, color: '#1976d2' }}>
                      {metrics.active_users}
                    </td>
                    <td style={{ padding: '12px', color: '#2e7d32', fontWeight: 600 }}>
                      +{metrics.user_growth}%
                    </td>
                    <td style={{ padding: '12px' }}>-</td>
                  </tr>
                </tbody>
              </table>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}
import React from 'react';
import { 
  Card, CardContent, Typography, Box, Chip, Avatar, AvatarGroup,
  LinearProgress, Tooltip
} from '@mui/material';
import BusinessIcon from '@mui/icons-material/Business';
import CalendarTodayIcon from '@mui/icons-material/CalendarToday';
import FingerprintIcon from '@mui/icons-material/Fingerprint';
import TrendingUpIcon from '@mui/icons-material/TrendingUp';
import AttachMoneyIcon from '@mui/icons-material/AttachMoney';
import PeopleIcon from '@mui/icons-material/People';
import DragIndicatorIcon from '@mui/icons-material/DragIndicator';

const getStatusColor = (status) => {
  switch (status) {
    case 'New':
      return 'info';
    case 'Awaiting Sales Approval':
      return 'warning';
    case 'In Analysis':
      return 'primary';
    case 'Completed':
      return 'success';
    case 'Rejected':
      return 'error';
    default:
      return 'default';
  }
};

const getPriorityColor = (priority) => {
  switch (priority) {
    case 'high':
      return 'error';
    case 'medium':
      return 'warning';
    case 'low':
      return 'success';
    default:
      return 'default';
  }
};

const formatDate = (dateString) => {
  if (!dateString) return 'Not specified';
  try {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
    });
  } catch (error) {
    return 'Invalid date';
  }
};

// Calculate days remaining
const getDaysRemaining = (deadline) => {
  if (!deadline) return null;
  const now = new Date();
  const deadlineDate = new Date(deadline);
  const diffTime = deadlineDate - now;
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
  return diffDays;
};

// Get win probability color
const getWinProbabilityColor = (probability) => {
  if (!probability) return '#ccc';
  if (probability >= 70) return '#4caf50'; // Green
  if (probability >= 40) return '#ff9800'; // Orange
  return '#f44336'; // Red
};

// Enhanced RFPCard with drag handle
function RFPCard({ rfp, onClick, isDragging = false }) {
  const daysRemaining = getDaysRemaining(rfp.submission_deadline);
  const progress = rfp.stage_progress || 0;
  const winProbability = rfp.win_probability || 0;
  const priority = rfp.priority || 'medium';
  const estimatedValue = rfp.estimated_value || 0;
  
  return (
    <Card
      onClick={onClick}
      elevation={isDragging ? 8 : 2}
      sx={{
        backgroundColor: 'white',
        borderRadius: 2,
        cursor: 'pointer',
        transition: 'all 0.2s ease-in-out',
        border: '1px solid transparent',
        borderLeft: `4px solid ${getWinProbabilityColor(winProbability)}`,
        opacity: isDragging ? 0.8 : 1,
        transform: isDragging ? 'rotate(2deg)' : 'none',
        '&:hover': {
          transform: 'translateY(-4px)',
          boxShadow: '0 6px 16px rgba(0,0,0,0.15)',
          borderColor: '#310E5F',
        },
      }}
    >
      <CardContent sx={{ padding: 2, '&:last-child': { paddingBottom: 2 } }}>
        {/* Drag handle and header */}
        <Box sx={{ display: 'flex', alignItems: 'flex-start', mb: 1.5 }}>
          <Box sx={{ mr: 1, mt: 0.5, color: 'text.disabled' }}>
            <DragIndicatorIcon fontSize="small" />
          </Box>
          
          <Box sx={{ flex: 1 }}>
            {/* Status and Priority row */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
              <Chip
                label={rfp.status}
                color={getStatusColor(rfp.status)}
                size="small"
                sx={{ fontWeight: 600, fontSize: '11px', height: '22px' }}
              />
              
              <Chip
                label={priority.toUpperCase()}
                color={getPriorityColor(priority)}
                size="small"
                sx={{ fontWeight: 600, fontSize: '10px', height: '20px' }}
              />
            </Box>
            
            {/* Title */}
            <Typography
              variant="subtitle1"
              sx={{
                fontWeight: 700,
                mb: 1.5,
                color: 'primary.main',
                fontSize: '15px',
                lineHeight: 1.3,
                display: '-webkit-box',
                WebkitLineClamp: 2,
                WebkitBoxOrient: 'vertical',
                overflow: 'hidden',
                textOverflow: 'ellipsis',
                minHeight: '39px',
              }}
            >
              {rfp.title || 'Untitled RFP'}
            </Typography>
          </Box>
        </Box>

        {/* Progress Bar */}
        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
            <Typography variant="caption" sx={{ fontWeight: 600, color: 'text.secondary' }}>
              Progress
            </Typography>
            <Typography variant="caption" sx={{ fontWeight: 600, color: 'primary.main' }}>
              {progress}%
            </Typography>
          </Box>
          <LinearProgress 
            variant="determinate" 
            value={progress} 
            sx={{ 
              height: 6, 
              borderRadius: 3,
              backgroundColor: '#e0e0e0',
              '& .MuiLinearProgress-bar': {
                backgroundColor: '#4caf50',
              }
            }}
          />
        </Box>

        {/* Metrics Row */}
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
          {/* Win Probability */}
          <Tooltip title={`Win Probability: ${winProbability}%`}>
            <Box sx={{ textAlign: 'center' }}>
              <TrendingUpIcon sx={{ fontSize: 20, color: getWinProbabilityColor(winProbability) }} />
              <Typography variant="caption" sx={{ display: 'block', fontWeight: 700 }}>
                {winProbability}%
              </Typography>
            </Box>
          </Tooltip>
          
          {/* Estimated Value */}
          {estimatedValue > 0 && (
            <Tooltip title={`Estimated Value: ₹${estimatedValue}L`}>
              <Box sx={{ textAlign: 'center' }}>
                <AttachMoneyIcon sx={{ fontSize: 20, color: '#4caf50' }} />
                <Typography variant="caption" sx={{ display: 'block', fontWeight: 700 }}>
                  ₹{estimatedValue}L
                </Typography>
              </Box>
            </Tooltip>
          )}
          
          {/* Days Remaining */}
          {daysRemaining !== null && (
            <Tooltip title={`Days Remaining: ${daysRemaining}`}>
              <Box sx={{ textAlign: 'center' }}>
                <CalendarTodayIcon sx={{ fontSize: 20, color: daysRemaining < 7 ? '#f44336' : '#ff9800' }} />
                <Typography 
                  variant="caption" 
                  sx={{ 
                    display: 'block', 
                    fontWeight: 700,
                    color: daysRemaining < 7 ? '#f44336' : 'inherit'
                  }}
                >
                  {daysRemaining}d
                </Typography>
              </Box>
            </Tooltip>
          )}
        </Box>

        {/* Client and ID */}
        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', mb: 0.75, gap: 0.75 }}>
            <BusinessIcon sx={{ fontSize: '16px', color: 'text.secondary' }} />
            <Typography variant="body2" sx={{ color: 'text.secondary', fontSize: '13px' }}>
              {rfp.client_name || 'Unknown Client'}
            </Typography>
          </Box>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.75 }}>
            <FingerprintIcon sx={{ fontSize: '16px', color: 'text.secondary' }} />
            <Typography variant="body2" sx={{ color: 'text.secondary', fontSize: '12px', fontFamily: 'monospace' }}>
              ID: {rfp.id}
            </Typography>
          </Box>
        </Box>

        {/* Assigned Team */}
        {rfp.assigned_team && rfp.assigned_team.length > 0 && (
          <Box sx={{ 
            mt: 1.5, 
            pt: 1.5, 
            borderTop: '1px solid', 
            borderColor: 'divider',
            display: 'flex',
            alignItems: 'center',
            gap: 1
          }}>
            <PeopleIcon sx={{ fontSize: 16, color: 'text.secondary' }} />
            <AvatarGroup max={3} sx={{ 
              '& .MuiAvatar-root': { 
                width: 24, 
                height: 24, 
                fontSize: '12px',
                borderColor: 'white'
              }
            }}>
              {rfp.assigned_team.map((user, index) => (
                <Tooltip key={index} title={user.full_name || user.username}>
                  <Avatar 
                    alt={user.full_name}
                    sx={{ 
                      bgcolor: '#310E5F',
                      fontSize: '10px',
                      fontWeight: 600
                    }}
                  >
                    {user.full_name ? user.full_name.split(' ').map(n => n[0]).join('').toUpperCase() : user.username?.charAt(0).toUpperCase()}
                  </Avatar>
                </Tooltip>
              ))}
            </AvatarGroup>
          </Box>
        )}

        {/* File attachment */}
        {rfp.file_path && (
          <Box sx={{ mt: 1.5, pt: 1.5, borderTop: '1px solid', borderColor: 'divider' }}>
            <Typography variant="caption" sx={{ 
              color: 'text.disabled', 
              fontSize: '11px', 
              display: 'block', 
              overflow: 'hidden', 
              textOverflow: 'ellipsis', 
              whiteSpace: 'nowrap' 
            }}>
              📄 {rfp.file_path.split(/[\\/]/).pop() || 'Document attached'}
            </Typography>
          </Box>
        )}
      </CardContent>
    </Card>
  );
}

export default RFPCard;
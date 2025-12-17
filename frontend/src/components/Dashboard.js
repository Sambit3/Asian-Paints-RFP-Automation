// src/components/Dashboard.js
import React, { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  Button,
  Grid,
  Paper,
  CircularProgress,
  Alert,
  TextField,
  InputAdornment,
  IconButton,
  Menu,
  MenuItem,
  Badge,
  Snackbar,
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  ListItemButton,
  Divider,
  Avatar,
  Breadcrumbs,
  Link,
  LinearProgress,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import RefreshIcon from '@mui/icons-material/Refresh';
import HistoryIcon from '@mui/icons-material/History';
import BarChartIcon from '@mui/icons-material/BarChart';
import DeleteIcon from '@mui/icons-material/Delete';
import TravelExploreIcon from '@mui/icons-material/TravelExplore';
import AttachMoneyIcon from '@mui/icons-material/AttachMoney';
import SearchIcon from '@mui/icons-material/Search';
import FileDownloadIcon from '@mui/icons-material/FileDownload';
import NotificationsIcon from '@mui/icons-material/Notifications';
import ClearIcon from '@mui/icons-material/Clear';
import DashboardIcon from '@mui/icons-material/Dashboard';
import Brightness4Icon from '@mui/icons-material/Brightness4';
import NavigateNextIcon from '@mui/icons-material/NavigateNext';
import HomeIcon from '@mui/icons-material/Home';
import ArrowBackIcon from '@mui/icons-material/ArrowBack'; // eslint-disable-line no-unused-vars

// DnD Kit imports
import {
  DndContext,
  DragOverlay,
  closestCorners,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
} from '@dnd-kit/core';
import {
  arrayMove,
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
} from '@dnd-kit/sortable';
import {
  restrictToVerticalAxis,
  restrictToWindowEdges,
} from '@dnd-kit/modifiers';

import { getAllRFPs, getCurrentUser, setAuthToken } from '../services/api';
import SortableRFPCard from './SortableRFPCard';
import RFPCard from './RFPCard';
import UploadModal from './UploadModal';
import RFPDetailModal from './RFPDetailModal';
import LoginModal from './LoginModal';
import ActivityLogView from './ActivityLogView';

const DRAWER_WIDTH = 240;

// Board columns configuration
const BOARD_COLUMNS = [
  { id: 'new', title: 'New', status: 'New', color: '#0079bf' },
  { id: 'awaiting_approval', title: 'Awaiting Sales Approval', status: 'Awaiting Sales Approval', color: '#d29034' },
  { id: 'in_analysis', title: 'In Analysis', status: 'In Analysis', color: '#519839' },
  { id: 'completed', title: 'Completed', status: 'Completed', color: '#61bd4f' },
];

function Dashboard() {
  const location = useLocation();
  const navigate = useNavigate();
  
  // RFP state
  const [rfps, setRfps] = useState([]);
  const [filteredRfps, setFilteredRfps] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Modal states
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [isDetailModalOpen, setIsDetailModalOpen] = useState(false);
  const [selectedRfpId, setSelectedRfpId] = useState(null);

  // Auth / user state
  const [user, setUser] = useState(null);
  const [isLoginOpen, setIsLoginOpen] = useState(false);

  // Activity log view state
  const [showActivityLog, setShowActivityLog] = useState(false);

  // Search & Filter state
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [clientFilter, setClientFilter] = useState('');

  // Export menu state
  const [exportAnchorEl, setExportAnchorEl] = useState(null);

  // WebSocket notifications
  const [notifications, setNotifications] = useState([]);
  const [notificationAnchorEl, setNotificationAnchorEl] = useState(null);
  const [snackbar, setSnackbar] = useState({ open: false, message: '', severity: 'info' });
  const [ws, setWs] = useState(null);

  // Dark mode state
  const [darkMode, setDarkMode] = useState(false);

  // DnD State
  const [activeRFP, setActiveRFP] = useState(null);
  const [activeColumn, setActiveColumn] = useState(null);
  const [dashboardStats, setDashboardStats] = useState(null);
  const [users, setUsers] = useState([]);

  // Configure sensors for drag-drop
  const sensors = useSensors(
    useSensor(PointerSensor, {
      activationConstraint: {
        distance: 8,
      },
    }),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  // Get current page name for breadcrumb
  const getCurrentPage = () => {
    if (showActivityLog) return 'Activity Log';
    if (location.pathname.includes('analytics')) return 'Analytics';
    if (location.pathname.includes('recycle-bin')) return 'Recycle Bin';
    if (location.pathname.includes('web-scraping')) return 'Web Scraping';
    if (location.pathname.includes('pricing')) return 'Pricing';
    return 'Dashboard';
  };

  // Fetch RFPs from backend
  const fetchRFPs = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await getAllRFPs();
      setRfps(Array.isArray(data) ? data : []);
      setFilteredRfps(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error('Error fetching RFPs:', err);
      const message =
        err?.response?.data?.detail ||
        err?.response?.data?.message ||
        err?.response?.statusText ||
        err?.message ||
        'Failed to load RFPs.';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  // Fetch users
  const fetchUsers = async () => {
    try {
      const response = await fetch('http://localhost:8000/users', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('ap_token')}`
        }
      });
      const data = await response.json();
      setUsers(data);
    } catch (error) {
      console.error('Error fetching users:', error);
    }
  };

  // Fetch dashboard stats
  const fetchDashboardStats = async () => {
    try {
      const response = await fetch('http://localhost:8000/analytics/dashboard/enhanced', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('ap_token')}`
        }
      });
      const data = await response.json();
      setDashboardStats(data);
    } catch (error) {
      console.error('Error fetching dashboard stats:', error);
    }
  };

  // WebSocket connection
  useEffect(() => {
    if (user?.id) {
      const websocket = new WebSocket(`ws://localhost:8000/ws/${user.id}`);
      
      websocket.onopen = () => {
        console.log('🔗 WebSocket connected');
      };

      websocket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('📨 WebSocket message:', data);
        
        const newNotification = {
          id: Date.now(),
          type: data.type,
          message: getNotificationMessage(data),
          timestamp: new Date(),
          data: data
        };
        
        setNotifications(prev => [newNotification, ...prev].slice(0, 10));
        
        setSnackbar({
          open: true,
          message: newNotification.message,
          severity: getNotificationSeverity(data.type)
        });
        
        fetchRFPs();
        fetchDashboardStats();
      };

      websocket.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
      };

      websocket.onclose = () => {
        console.log('🔌 WebSocket disconnected');
      };

      setWs(websocket);

      return () => {
        websocket.close();
      };
    }
  }, [user]);

  // Helper functions for notifications
  const getNotificationMessage = (data) => {
    switch (data.type) {
      case 'rfp_uploaded':
        return `📤 New RFP uploaded: ${data.title}`;
      case 'rfp_approved':
        return `✅ RFP approved: ${data.title}`;
      case 'rfp_rejected':
        return `❌ RFP rejected: ${data.title}`;
      case 'rfp_deleted':
        return `🗑️ RFP deleted: ${data.title}`;
      case 'rfp_restored':
        return `♻️ RFP restored: ${data.title}`;
      case 'rfp_status_updated':
        return `🔄 RFP status updated: ${data.title} moved to ${data.new_status}`;
      default:
        return `📢 Update: ${data.title || 'System notification'}`;
    }
  };

  const getNotificationSeverity = (type) => {
    switch (type) {
      case 'rfp_approved':
        return 'success';
      case 'rfp_rejected':
      case 'rfp_deleted':
        return 'warning';
      case 'rfp_uploaded':
      case 'rfp_restored':
      case 'rfp_status_updated':
        return 'info';
      default:
        return 'info';
    }
  };

  // Search and filter logic
  useEffect(() => {
    let filtered = [...rfps];

    if (searchQuery.trim()) {
      const query = searchQuery.toLowerCase();
      filtered = filtered.filter(rfp => 
        rfp.title?.toLowerCase().includes(query) ||
        rfp.client_name?.toLowerCase().includes(query) ||
        rfp.status?.toLowerCase().includes(query)
      );
    }

    if (statusFilter) {
      filtered = filtered.filter(rfp => rfp.status === statusFilter);
    }

    if (clientFilter.trim()) {
      filtered = filtered.filter(rfp => 
        rfp.client_name?.toLowerCase().includes(clientFilter.toLowerCase())
      );
    }

    setFilteredRfps(filtered);
  }, [searchQuery, statusFilter, clientFilter, rfps]);

  // Export handlers
  const handleExport = async (format) => {
    try {
      const params = new URLSearchParams();
      if (statusFilter) params.append('status', statusFilter);
      if (clientFilter) params.append('client', clientFilter);

      const url = `http://localhost:8000/rfps/export/${format}?${params.toString()}`;
      
      const response = await fetch(url, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('ap_token')}`
        }
      });

      if (!response.ok) throw new Error('Export failed');

      const blob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = `rfps_export_${new Date().toISOString().split('T')[0]}.${format === 'excel' ? 'xlsx' : 'pdf'}`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(downloadUrl);

      setSnackbar({
        open: true,
        message: `✅ Export completed successfully (${format.toUpperCase()})`,
        severity: 'success'
      });
    } catch (error) {
      console.error('Export error:', error);
      setSnackbar({
        open: true,
        message: '❌ Export failed',
        severity: 'error'
      });
    }
    setExportAnchorEl(null);
  };

  useEffect(() => {
    const init = async () => {
      const saved = localStorage.getItem('ap_token');
      if (saved) {
        try {
          setAuthToken(saved);
          const me = await getCurrentUser();
          setUser(me);
        } catch (e) {
          console.warn('Saved token invalid, clearing.', e);
          setAuthToken(null);
          try { localStorage.removeItem('ap_token'); } catch {}
          setUser(null);
        }
      }
      await fetchRFPs();
      await fetchUsers();
      await fetchDashboardStats();
    };
    init();
  }, []);

  const handleUploadSuccess = async (uploadedRFP) => {
    setIsUploadModalOpen(false);
    await fetchRFPs();
    await fetchDashboardStats();
  };

  const handleActionSuccess = async () => {
    setIsDetailModalOpen(false);
    setSelectedRfpId(null);
    await fetchRFPs();
    await fetchDashboardStats();
  };

  const handleRefresh = () => {
    fetchRFPs();
    fetchDashboardStats();
  };

  const handleCardClick = (rfpId) => {
    setSelectedRfpId(rfpId);
    setIsDetailModalOpen(true);
  };

  const getRFPsByStatus = (status) => {
    return filteredRfps.filter((rfp) => rfp.status === status);
  };

  const handleLogout = () => {
    setAuthToken(null);
    try { localStorage.removeItem('ap_token'); } catch {}
    setUser(null);
    if (ws) ws.close();
    fetchRFPs();
  };

  const handleLoginSuccess = async (me) => {
    setUser(me);
    setIsLoginOpen(false);
    await fetchRFPs();
    await fetchDashboardStats();
  };

  const clearFilters = () => {
    setSearchQuery('');
    setStatusFilter('');
    setClientFilter('');
  };

  // DnD Handlers
  const handleDragStart = (event) => {
    const { active } = event;
    const rfpId = active.id;
    const rfp = rfps.find(r => r.id.toString() === rfpId);
    setActiveRFP(rfp);
    
    // Find which column the dragged item is from
    const column = BOARD_COLUMNS.find(col => 
      getRFPsByStatus(col.status).some(r => r.id.toString() === rfpId)
    );
    if (column) {
      setActiveColumn(column.id);
    }
  };

  const handleDragEnd = async (event) => {
    const { active, over } = event;
    setActiveRFP(null);
    setActiveColumn(null);

    if (!over) return;

    const rfpId = active.id;
    const targetColumnId = over.id;
    
    // Find target column
    const targetColumn = BOARD_COLUMNS.find(col => 
      col.id === targetColumnId || 
      getRFPsByStatus(col.status).some(r => r.id.toString() === targetColumnId)
    );
    
    if (!targetColumn) return;

    try {
      // Update RFP status via API
      const response = await fetch(`http://localhost:8000/rfps/${rfpId}/update-status`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('ap_token')}`
        },
        body: JSON.stringify({
          new_status: targetColumn.status
        })
      });

      if (response.ok) {
        // Refresh RFPs
        await fetchRFPs();
        
        setSnackbar({
          open: true,
          message: `✅ RFP moved to ${targetColumn.title}`,
          severity: 'success'
        });
      }
    } catch (error) {
      console.error('Error updating RFP status:', error);
      setSnackbar({
        open: true,
        message: '❌ Failed to update RFP status',
        severity: 'error'
      });
    }
  };

  // Helper functions
  const getWinProbabilityLabel = (probability) => {
    if (probability >= 70) return 'High';
    if (probability >= 40) return 'Medium';
    return 'Low';
  };

  const getDaysRemainingCount = (rfps) => {
    const now = new Date();
    return rfps.filter(rfp => {
      if (!rfp.submission_deadline) return false;
      const deadline = new Date(rfp.submission_deadline);
      const diffDays = Math.ceil((deadline - now) / (1000 * 60 * 60 * 24));
      return diffDays <= 7 && diffDays > 0;
    }).length;
  };

  // If showing activity log, render that view instead
  if (showActivityLog) {
    return (
      <Box sx={{ display: 'flex', height: '100vh' }}>
        {/* Sidebar */}
        <Drawer
          variant="permanent"
          sx={{
            width: DRAWER_WIDTH,
            flexShrink: 0,
            '& .MuiDrawer-paper': {
              width: DRAWER_WIDTH,
              boxSizing: 'border-box',
              backgroundColor: '#310E5F',
              color: 'white',
            },
          }}
        >
          <Box sx={{ p: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
            <Box sx={{ 
              width: 40, 
              height: 40, 
              backgroundColor: '#FDBA3D', 
              borderRadius: '8px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              overflow: 'hidden'
            }}>
              <img 
                src="/asian-paints-logo.png" 
                alt="Asian Connect" 
                style={{ width: '100%', height: '100%', objectFit: 'contain' }}
                onError={(e) => {
                  e.target.style.display = 'none';
                  e.target.parentElement.innerHTML = '<span style="font-weight: bold; color: #310E5F; font-size: 18px;">AP</span>';
                }}
              />
            </Box>
            <Box>
              <Typography variant="subtitle1" sx={{ fontWeight: 700, lineHeight: 1.2 }}>
                Asian Connect
              </Typography>
              <Typography variant="caption" sx={{ opacity: 0.8 }}>
                RFP Center
              </Typography>
            </Box>
          </Box>
          <Divider sx={{ borderColor: 'rgba(255,255,255,0.1)' }} />
          
          <List sx={{ flexGrow: 1, pt: 2 }}>
            <ListItem disablePadding>
              <ListItemButton onClick={() => setShowActivityLog(false)}>
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  <DashboardIcon />
                </ListItemIcon>
                <ListItemText primary="Dashboard" />
              </ListItemButton>
            </ListItem>

            <ListItem disablePadding>
              <ListItemButton selected>
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  <HistoryIcon />
                </ListItemIcon>
                <ListItemText primary="Activity Log" />
              </ListItemButton>
            </ListItem>

            <ListItem disablePadding>
              <ListItemButton onClick={() => navigate('/analytics')}>
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  <BarChartIcon />
                </ListItemIcon>
                <ListItemText primary="Analytics" />
              </ListItemButton>
            </ListItem>

            <ListItem disablePadding>
              <ListItemButton onClick={() => navigate('/recycle-bin')}>
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  <DeleteIcon />
                </ListItemIcon>
                <ListItemText primary="Recycle Bin" />
              </ListItemButton>
            </ListItem>

            <ListItem disablePadding>
              <ListItemButton onClick={() => navigate('/web-scraping')}>
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  <TravelExploreIcon />
                </ListItemIcon>
                <ListItemText primary="Web Scraping" />
              </ListItemButton>
            </ListItem>

            <ListItem disablePadding>
              <ListItemButton onClick={() => navigate('/pricing')}>
                <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                  <AttachMoneyIcon />
                </ListItemIcon>
                <ListItemText primary="Pricing" />
              </ListItemButton>
            </ListItem>
          </List>
        </Drawer>

        {/* Main Content */}
        <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
          <AppBar position="static" color="default" elevation={0} sx={{ backgroundColor: 'white', borderBottom: '1px solid #e0e0e0' }}>
            <Toolbar>
              <Breadcrumbs separator={<NavigateNextIcon fontSize="small" />} sx={{ flexGrow: 1 }}>
                <Link underline="hover" color="inherit" href="/" sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                  <HomeIcon fontSize="small" />
                  Home
                </Link>
                <Typography color="text.primary">Activity Log</Typography>
              </Breadcrumbs>
            </Toolbar>
          </AppBar>
          <Box sx={{ flexGrow: 1, overflowY: 'auto' }}>
            <ActivityLogView />
          </Box>
        </Box>
      </Box>
    );
  }

  // Main dashboard with sidebar
  return (
    <Box sx={{ display: 'flex', height: '100vh' }}>
      {/* Sidebar */}
      <Drawer
        variant="permanent"
        sx={{
          width: DRAWER_WIDTH,
          flexShrink: 0,
          '& .MuiDrawer-paper': {
            width: DRAWER_WIDTH,
            boxSizing: 'border-box',
            backgroundColor: '#310E5F',
            color: 'white',
          },
        }}
      >
        <Box sx={{ p: 2, display: 'flex', alignItems: 'center', gap: 1 }}>
          <Box sx={{ 
            width: 40, 
            height: 40, 
            backgroundColor: '#FDBA3D', 
            borderRadius: '8px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            overflow: 'hidden'
          }}>
            <img 
              src="/asian-paints-logo.png" 
              alt="Asian Connect" 
              style={{ width: '100%', height: '100%', objectFit: 'contain' }}
              onError={(e) => {
                e.target.style.display = 'none';
                e.target.parentElement.innerHTML = '<span style="font-weight: bold; color: #310E5F; font-size: 18px;">AP</span>';
              }}
            />
          </Box>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 700, lineHeight: 1.2 }}>
              Asian Connect
            </Typography>
            <Typography variant="caption" sx={{ opacity: 0.8 }}>
              RFP Center
            </Typography>
          </Box>
        </Box>
        <Divider sx={{ borderColor: 'rgba(255,255,255,0.1)' }} />
        
        <List sx={{ flexGrow: 1, pt: 2 }}>
          <ListItem disablePadding>
            <ListItemButton selected sx={{ 
              '&.Mui-selected': { 
                backgroundColor: 'rgba(253, 186, 61, 0.2)',
                borderLeft: '4px solid #FDBA3D'
              }
            }}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <DashboardIcon />
              </ListItemIcon>
              <ListItemText primary="Dashboard" />
            </ListItemButton>
          </ListItem>

          <ListItem disablePadding>
            <ListItemButton onClick={handleRefresh}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <RefreshIcon />
              </ListItemIcon>
              <ListItemText primary="Refresh" />
            </ListItemButton>
          </ListItem>

          <ListItem disablePadding>
            <ListItemButton onClick={() => setShowActivityLog(true)}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <HistoryIcon />
              </ListItemIcon>
              <ListItemText primary="Activity Log" />
            </ListItemButton>
          </ListItem>

          <ListItem disablePadding>
            <ListItemButton onClick={() => navigate('/analytics')}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <BarChartIcon />
              </ListItemIcon>
              <ListItemText primary="Analytics" />
            </ListItemButton>
          </ListItem>

          <ListItem disablePadding>
            <ListItemButton onClick={() => navigate('/recycle-bin')}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <DeleteIcon />
              </ListItemIcon>
              <ListItemText primary="Recycle Bin" />
            </ListItemButton>
          </ListItem>

          <ListItem disablePadding>
            <ListItemButton onClick={() => navigate('/web-scraping')}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <TravelExploreIcon />
              </ListItemIcon>
              <ListItemText primary="Web Scraping" />
            </ListItemButton>
          </ListItem>

          <ListItem disablePadding>
            <ListItemButton onClick={() => navigate('/pricing')}>
              <ListItemIcon sx={{ color: 'white', minWidth: 40 }}>
                <AttachMoneyIcon />
              </ListItemIcon>
              <ListItemText primary="Pricing" />
            </ListItemButton>
          </ListItem>
        </List>
      </Drawer>

      {/* Notifications Menu */}
      <Menu
        anchorEl={notificationAnchorEl}
        open={Boolean(notificationAnchorEl)}
        onClose={() => setNotificationAnchorEl(null)}
        PaperProps={{
          sx: { maxWidth: 350, maxHeight: 400 }
        }}
      >
        {notifications.length === 0 ? (
          <MenuItem disabled>No new notifications</MenuItem>
        ) : (
          notifications.map(notif => (
            <MenuItem 
              key={notif.id}
              onClick={() => setNotificationAnchorEl(null)}
              sx={{ whiteSpace: 'normal', py: 1.5 }}
            >
              <Box>
                <Typography variant="body2">{notif.message}</Typography>
                <Typography variant="caption" color="text.secondary">
                  {notif.timestamp.toLocaleTimeString()}
                </Typography>
              </Box>
            </MenuItem>
          ))
        )}
      </Menu>

      {/* Main Content */}
      <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Top Bar */}
        <AppBar position="static" color="default" elevation={0} sx={{ backgroundColor: 'white', borderBottom: '1px solid #e0e0e0' }}>
          <Toolbar>
            {/* Breadcrumb */}
            <Breadcrumbs separator={<NavigateNextIcon fontSize="small" />} sx={{ flexGrow: 1 }}>
              <Link underline="hover" color="inherit" href="/" sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                <HomeIcon fontSize="small" />
                Home
              </Link>
              <Typography color="text.primary" fontWeight={600}>
                {getCurrentPage()}
              </Typography>
            </Breadcrumbs>

            {/* Right Side Actions */}
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
              {/* New RFP Button */}
              <Button
                variant="contained"
                startIcon={<AddIcon />}
                onClick={() => setIsUploadModalOpen(true)}
                sx={{ 
                  backgroundColor: '#0066CC', 
                  color: 'white',
                  fontWeight: 600,
                  textTransform: 'none',
                  '&:hover': { backgroundColor: '#0052A3' }
                }}
              >
                New RFP
              </Button>

              {/* Notifications */}
              <IconButton 
                color="default"
                onClick={(e) => setNotificationAnchorEl(e.currentTarget)}
              >
                <Badge badgeContent={notifications.length} color="error">
                  <NotificationsIcon />
                </Badge>
              </IconButton>

              {/* Dark Mode Toggle */}
              <IconButton 
                color="default"
                onClick={() => setDarkMode(!darkMode)}
              >
                <Brightness4Icon />
              </IconButton>

              {/* User Avatar */}
              {user ? (
                <Avatar 
                  sx={{ 
                    bgcolor: '#0066CC', 
                    width: 36, 
                    height: 36,
                    fontWeight: 600,
                    fontSize: '14px',
                    cursor: 'pointer'
                  }}
                  onClick={handleLogout}
                >
                  {user.full_name ? user.full_name.split(' ').map(n => n[0]).join('').toUpperCase() : 'AC'}
                </Avatar>
              ) : (
                <Avatar 
                  sx={{ 
                    bgcolor: '#666', 
                    width: 36, 
                    height: 36,
                    cursor: 'pointer'
                  }}
                  onClick={() => setIsLoginOpen(true)}
                >
                  ?
                </Avatar>
              )}
            </Box>
          </Toolbar>
        </AppBar>

        {/* Search and Filter Bar */}
        <Box sx={{ backgroundColor: '#f5f5f5', padding: 2, borderBottom: '1px solid #e0e0e0' }}>
          <Grid container spacing={2} alignItems="center">
            <Grid item xs={12} md={5}>
              <TextField
                fullWidth
                size="small"
                placeholder="Search RFPs by title, client, or status..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                InputProps={{
                  startAdornment: (
                    <InputAdornment position="start">
                      <SearchIcon />
                    </InputAdornment>
                  ),
                  endAdornment: searchQuery && (
                    <InputAdornment position="end">
                      <IconButton size="small" onClick={() => setSearchQuery('')}>
                        <ClearIcon fontSize="small" />
                      </IconButton>
                    </InputAdornment>
                  )
                }}
                sx={{ backgroundColor: 'white' }}
              />
            </Grid>
            
            <Grid item xs={12} md={2.5}>
              <TextField
                fullWidth
                size="small"
                select
                label="Filter by Status"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                sx={{ backgroundColor: 'white' }}
                SelectProps={{
                  displayEmpty: true,
                }}
              >
                <MenuItem value="">All Statuses</MenuItem>
                {BOARD_COLUMNS.map(col => (
                  <MenuItem key={col.id} value={col.status}>{col.title}</MenuItem>
                ))}
              </TextField>
            </Grid>

            <Grid item xs={12} md={2.5}>
              <TextField
                fullWidth
                size="small"
                placeholder="Filter by Client"
                value={clientFilter}
                onChange={(e) => setClientFilter(e.target.value)}
                sx={{ backgroundColor: 'white' }}
              />
            </Grid>

            <Grid item xs={12} md={2}>
              <Box sx={{ display: 'flex', gap: 1, width: '100%' }}>
                <Button
                  fullWidth
                  variant="outlined"
                  startIcon={<FileDownloadIcon />}
                  onClick={(e) => setExportAnchorEl(e.currentTarget)}
                  sx={{ whiteSpace: 'nowrap', minWidth: '120px' }}
                >
                  Export
                </Button>
                {(searchQuery || statusFilter || clientFilter) && (
                  <IconButton
                    color="secondary"
                    onClick={clearFilters}
                    sx={{ border: '1px solid', borderColor: 'secondary.main', flexShrink: 0 }}
                  >
                    <ClearIcon />
                  </IconButton>
                )}
              </Box>
            </Grid>
          </Grid>

          {/* Export Menu */}
          <Menu
            anchorEl={exportAnchorEl}
            open={Boolean(exportAnchorEl)}
            onClose={() => setExportAnchorEl(null)}
          >
            <MenuItem onClick={() => handleExport('excel')}>
              📊 Export to Excel
            </MenuItem>
            <MenuItem onClick={() => handleExport('pdf')}>
              📄 Export to PDF
            </MenuItem>
          </Menu>
        </Box>

        {/* Enhanced Kanban Board with Drag-Drop */}
        <Box sx={{ padding: 3, flexGrow: 1, overflowY: 'auto', backgroundColor: '#fafafa' }}>
          {loading ? (
            <Box sx={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
              <CircularProgress size={60} />
            </Box>
          ) : error ? (
            <Alert severity="error" onClose={() => setError(null)} sx={{ mb: 2 }}>
              {error}
            </Alert>
          ) : (
            <>
              {/* Dashboard KPIs */}
              <Grid container spacing={2} sx={{ mb: 3 }}>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, backgroundColor: 'white' }}>
                    <Typography variant="subtitle2" sx={{ color: 'text.secondary', mb: 1 }}>
                      Total Pipeline Value
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: '#310E5F' }}>
                      ₹{dashboardStats?.kpis?.estimated_pipeline_value || '0'}L
                    </Typography>
                    <Typography variant="caption" sx={{ color: 'success.main' }}>
                      ↑ {dashboardStats?.kpis?.pipeline_growth || '0'}%
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, backgroundColor: 'white' }}>
                    <Typography variant="subtitle2" sx={{ color: 'text.secondary', mb: 1 }}>
                      Avg. Win Probability
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: '#310E5F' }}>
                      {dashboardStats?.kpis?.avg_win_probability || '0'}%
                    </Typography>
                    <Box sx={{ display: 'flex', alignItems: 'center' }}>
                      <LinearProgress 
                        variant="determinate" 
                        value={dashboardStats?.kpis?.avg_win_probability || 0} 
                        sx={{ flex: 1, mr: 1, height: 6 }}
                      />
                      <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                        {getWinProbabilityLabel(dashboardStats?.kpis?.avg_win_probability || 0)}
                      </Typography>
                    </Box>
                  </Paper>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, backgroundColor: 'white' }}>
                    <Typography variant="subtitle2" sx={{ color: 'text.secondary', mb: 1 }}>
                      High Priority RFPs
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: '#310E5F' }}>
                      {dashboardStats?.kpis?.high_priority_count || 0}
                    </Typography>
                    <Typography variant="caption" sx={{ color: 'error.main' }}>
                      {getDaysRemainingCount(rfps)} due this week
                    </Typography>
                  </Paper>
                </Grid>
                <Grid item xs={12} md={3}>
                  <Paper sx={{ p: 2, backgroundColor: 'white' }}>
                    <Typography variant="subtitle2" sx={{ color: 'text.secondary', mb: 1 }}>
                      Team Utilization
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 700, color: '#310E5F' }}>
                      {dashboardStats?.kpis?.team_utilization || '0'}%
                    </Typography>
                    <LinearProgress 
                      variant="determinate" 
                      value={dashboardStats?.kpis?.team_utilization || 0} 
                      sx={{ mt: 1 }}
                    />
                  </Paper>
                </Grid>
              </Grid>

              {(searchQuery || statusFilter || clientFilter) && (
                <Alert severity="info" sx={{ mb: 2 }}>
                  Found {filteredRfps.length} RFP{filteredRfps.length !== 1 ? 's' : ''} matching your filters
                </Alert>
              )}

              {/* Drag-Drop Kanban Board */}
              <DndContext
                sensors={sensors}
                collisionDetection={closestCorners}
                onDragStart={handleDragStart}
                onDragEnd={handleDragEnd}
                modifiers={[restrictToVerticalAxis, restrictToWindowEdges]}
              >
                <Grid container spacing={2}>
                  {BOARD_COLUMNS.map((column) => {
                    const columnRFPs = getRFPsByStatus(column.status);
                    const columnRfpIds = columnRFPs.map(rfp => rfp.id.toString());
                    
                    return (
                      <Grid item xs={12} sm={6} md={3} key={column.id}>
                        <Paper 
                          elevation={1} 
                          sx={{ 
                            backgroundColor: '#f4f5f7', 
                            padding: 2, 
                            minHeight: '500px',
                            border: activeColumn === column.id ? '2px solid #310E5F' : 'none'
                          }}
                        >
                          <Box sx={{ 
                            display: 'flex', 
                            alignItems: 'center', 
                            mb: 2, 
                            pb: 1, 
                            borderBottom: `3px solid ${column.color}` 
                          }}>
                            <Typography variant="h6" sx={{ 
                              fontWeight: 700, 
                              fontSize: '14px', 
                              textTransform: 'uppercase', 
                              color: 'text.secondary' 
                            }}>
                              {column.title}
                            </Typography>
                            <Box sx={{ 
                              ml: 'auto', 
                              backgroundColor: column.color, 
                              color: 'white', 
                              borderRadius: '12px', 
                              px: 1, 
                              fontSize: '12px', 
                              fontWeight: 700 
                            }}>
                              {columnRFPs.length}
                            </Box>
                          </Box>

                          <SortableContext 
                            items={columnRfpIds}
                            strategy={verticalListSortingStrategy}
                          >
                            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                              {columnRFPs.length === 0 ? (
                                <Typography variant="body2" sx={{ 
                                  color: 'text.secondary', 
                                  textAlign: 'center', 
                                  p: 3, 
                                  fontStyle: 'italic' 
                                }}>
                                  No RFPs in this stage
                                </Typography>
                              ) : (
                                columnRFPs.map((rfp) => (
                                  <SortableRFPCard 
                                    key={rfp.id} 
                                    rfp={rfp} 
                                    onClick={() => handleCardClick(rfp.id)}
                                  />
                                ))
                              )}
                            </Box>
                          </SortableContext>
                        </Paper>
                      </Grid>
                    );
                  })}
                </Grid>

                <DragOverlay>
                  {activeRFP ? (
                    <RFPCard 
                      rfp={activeRFP} 
                      onClick={() => {}}
                      isDragging={true}
                    />
                  ) : null}
                </DragOverlay>
              </DndContext>
            </>
          )}
        </Box>
      </Box>

      {/* Modals */}
      <UploadModal
        open={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        onUploadSuccess={handleUploadSuccess}
      />

      <RFPDetailModal
        open={isDetailModalOpen}
        onClose={() => {
          setIsDetailModalOpen(false);
          setSelectedRfpId(null);
        }}
        rfpId={selectedRfpId}
        onActionSuccess={handleActionSuccess}
      />

      <LoginModal
        open={isLoginOpen}
        onClose={() => setIsLoginOpen(false)}
        onSuccess={handleLoginSuccess}
      />

      {/* Snackbar */}
      <Snackbar
        open={snackbar.open}
        autoHideDuration={4000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert 
          onClose={() => setSnackbar({ ...snackbar, open: false })} 
          severity={snackbar.severity}
          sx={{ width: '100%' }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}

export default Dashboard;
import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  TextField,
  Button,
  Paper,
  List,
  ListItem,
  ListItemButton,
  Collapse,
  Grid,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
  CircularProgress,
  Card,
  CardContent,
  Typography,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import ExpandLessIcon from '@mui/icons-material/ExpandLess';
import api from '../services/api';

export default function AdvancedSearch({ onSearchResults }) {
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [expandFilters, setExpandFilters] = useState(false);
  const [loading, setLoading] = useState(false);
  const [filters, setFilters] = useState({
    status: '',
    client: '',
    owner_id: '',
    date_from: '',
    date_to: ''
  });
  const [filterOptions, setFilterOptions] = useState(null);
  const debounceTimer = useRef(null);
  const searchRef = useRef(null);

  // Fetch filter options
  useEffect(() => {
    const fetchFilters = async () => {
      try {
        const options = await api.get('/search/filters');
        setFilterOptions(options.data);
      } catch (err) {
        console.error('Error fetching filters:', err);
      }
    };
    fetchFilters();
  }, []);

  // Debounced suggestion fetch
  const fetchSuggestions = async (searchTerm) => {
    if (searchTerm.length < 2) {
      setSuggestions([]);
      return;
    }

    try {
      const response = await api.get('/search/suggestions', {
        params: { q: searchTerm }
      });
      setSuggestions(response.data.suggestions || []);
    } catch (err) {
      console.error('Error fetching suggestions:', err);
    }
  };

  const handleQueryChange = (e) => {
    const value = e.target.value;
    setQuery(value);
    setShowSuggestions(true);

    clearTimeout(debounceTimer.current);
    debounceTimer.current = setTimeout(() => {
      fetchSuggestions(value);
    }, 300);
  };

  const handleSearch = async (searchTerm = query) => {
    setLoading(true);
    try {
      const response = await api.get('/search', {
        params: {
          q: searchTerm,
          ...filters
        }
      });
      onSearchResults(response.data.results);
      setShowSuggestions(false);
    } catch (err) {
      console.error('Search error:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSuggestionClick = (suggestion) => {
    setQuery(suggestion);
    setShowSuggestions(false);
    handleSearch(suggestion);
  };

  const handleClearFilters = () => {
    setFilters({
      status: '',
      client: '',
      owner_id: '',
      date_from: '',
      date_to: ''
    });
    setQuery('');
  };

  useEffect(() => {
    const handleClickOutside = (event) => {
      if (searchRef.current && !searchRef.current.contains(event.target)) {
        setShowSuggestions(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <Box ref={searchRef} sx={{ mb: 3 }}>
      {/* Search Bar */}
      <Paper elevation={2} sx={{ p: 2, mb: 2 }}>
        <Box sx={{ display: 'flex', gap: 2, alignItems: 'flex-start' }}>
          <TextField
            fullWidth
            placeholder="Search RFPs by title, client, or content..."
            value={query}
            onChange={handleQueryChange}
            onFocus={() => suggestions.length > 0 && setShowSuggestions(true)}
            variant="outlined"
            size="small"
            InputProps={{
              startAdornment: <SearchIcon sx={{ mr: 1, color: 'text.secondary' }} />
            }}
          />
          <Button
            variant="contained"
            onClick={() => handleSearch()}
            disabled={loading}
            sx={{ mt: 0.5 }}
          >
            {loading ? <CircularProgress size={20} /> : 'Search'}
          </Button>
          <Button
            variant="outlined"
            onClick={() => setExpandFilters(!expandFilters)}
            endIcon={expandFilters ? <ExpandLessIcon /> : <ExpandMoreIcon />}
            sx={{ mt: 0.5 }}
          >
            Filters
          </Button>
        </Box>

        {/* Suggestions Dropdown */}
        {showSuggestions && suggestions.length > 0 && (
          <List sx={{ mt: 1, border: '1px solid #ddd', borderRadius: 1 }}>
            {suggestions.map((suggestion, idx) => (
              <ListItem key={idx} disablePadding>
                <ListItemButton
                  onClick={() => handleSuggestionClick(suggestion)}
                  sx={{ py: 1 }}
                >
                  <SearchIcon sx={{ mr: 1, fontSize: 18, color: 'text.secondary' }} />
                  {suggestion}
                </ListItemButton>
              </ListItem>
            ))}
          </List>
        )}
      </Paper>

      {/* Filters Collapse */}
      <Collapse in={expandFilters}>
        <Card sx={{ mb: 2 }}>
          <CardContent>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={6} md={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>Status</InputLabel>
                  <Select
                    value={filters.status}
                    label="Status"
                    onChange={(e) => setFilters({ ...filters, status: e.target.value })}
                  >
                    <MenuItem value="">All</MenuItem>
                    {filterOptions?.statuses.map((status) => (
                      <MenuItem key={status} value={status}>
                        {status}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} sm={6} md={2}>
                <TextField
                  fullWidth
                  label="Client"
                  size="small"
                  value={filters.client}
                  onChange={(e) => setFilters({ ...filters, client: e.target.value })}
                />
              </Grid>

              <Grid item xs={12} sm={6} md={2}>
                <FormControl fullWidth size="small">
                  <InputLabel>Owner</InputLabel>
                  <Select
                    value={filters.owner_id}
                    label="Owner"
                    onChange={(e) => setFilters({ ...filters, owner_id: e.target.value })}
                  >
                    <MenuItem value="">All</MenuItem>
                    {filterOptions?.users.map((user) => (
                      <MenuItem key={user.id} value={user.id}>
                        {user.name}
                      </MenuItem>
                    ))}
                  </Select>
                </FormControl>
              </Grid>

              <Grid item xs={12} sm={6} md={2}>
                <TextField
                  fullWidth
                  label="From Date"
                  type="date"
                  size="small"
                  InputLabelProps={{ shrink: true }}
                  value={filters.date_from}
                  onChange={(e) => setFilters({ ...filters, date_from: e.target.value })}
                />
              </Grid>

              <Grid item xs={12} sm={6} md={2}>
                <TextField
                  fullWidth
                  label="To Date"
                  type="date"
                  size="small"
                  InputLabelProps={{ shrink: true }}
                  value={filters.date_to}
                  onChange={(e) => setFilters({ ...filters, date_to: e.target.value })}
                />
              </Grid>

              <Grid item xs={12} sm={6} md={2}>
                <Button
                  fullWidth
                  variant="outlined"
                  onClick={handleClearFilters}
                  size="small"
                >
                  Clear All
                </Button>
              </Grid>
            </Grid>

            {/* Active Filters Display */}
            {(filters.status || filters.client || filters.owner_id) && (
              <Box sx={{ mt: 2, pt: 2, borderTop: '1px solid #eee' }}>
                <Typography variant="caption" sx={{ fontWeight: 600, mr: 1 }}>
                  Active:
                </Typography>
                {filters.status && (
                  <Chip
                    label={`Status: ${filters.status}`}
                    onDelete={() => setFilters({ ...filters, status: '' })}
                    size="small"
                    sx={{ mr: 1 }}
                  />
                )}
                {filters.client && (
                  <Chip
                    label={`Client: ${filters.client}`}
                    onDelete={() => setFilters({ ...filters, client: '' })}
                    size="small"
                    sx={{ mr: 1 }}
                  />
                )}
                {filters.owner_id && (
                  <Chip
                    label={`Owner: ${filterOptions?.users.find(u => u.id == filters.owner_id)?.name}`}
                    onDelete={() => setFilters({ ...filters, owner_id: '' })}
                    size="small"
                    sx={{ mr: 1 }}
                  />
                )}
              </Box>
            )}
          </CardContent>
        </Card>
      </Collapse>
    </Box>
  );
}
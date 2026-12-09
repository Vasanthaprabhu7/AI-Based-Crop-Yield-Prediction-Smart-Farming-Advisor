import React, { useEffect, useState } from 'react';
import {
  Alert,
  Card,
  CardContent,
  Container,
  Grid,
  MenuItem,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from '@mui/material';
import api from '../services/api';
import MetricCard from '../components/MetricCard';
import DistrictLeafletMap from '../components/DistrictLeafletMap';
import { YearlyTrendChart } from '../components/Charts';

export default function OfficerDashboard() {
  const [data, setData] = useState(null);
  const [stateFilter, setStateFilter] = useState('');
  const [cropFilter, setCropFilter] = useState('');
  const [error, setError] = useState('');

  const loadAnalytics = async (st = stateFilter, cr = cropFilter) => {
    try {
      const params = {};
      if (st) params.state = st;
      if (cr) params.crop = cr;
      const res = await api.get('/predictions/officer-analytics', { params });
      setData(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Officer analytics unavailable.');
    }
  };

  useEffect(() => {
    loadAnalytics('', '');
  }, []);

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" fontWeight={700} color="#14452f" gutterBottom>
        Agricultural Officer District Analytics & Yield Map
      </Typography>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Grid container spacing={2} mb={3}>
        <Grid item xs={12} sm={4}>
          <TextField
            select
            fullWidth
            size="small"
            label="Filter by State"
            value={stateFilter}
            onChange={(e) => {
              setStateFilter(e.target.value);
              loadAnalytics(e.target.value, cropFilter);
            }}
          >
            <MenuItem value="">All States</MenuItem>
            {['Tamil Nadu', 'Punjab', 'Maharashtra', 'Karnataka', 'Andhra Pradesh', 'Uttar Pradesh'].map((s) => (
              <MenuItem key={s} value={s}>{s}</MenuItem>
            ))}
          </TextField>
        </Grid>
        <Grid item xs={12} sm={4}>
          <TextField
            select
            fullWidth
            size="small"
            label="Filter by Crop"
            value={cropFilter}
            onChange={(e) => {
              setCropFilter(e.target.value);
              loadAnalytics(stateFilter, e.target.value);
            }}
          >
            <MenuItem value="">All Crops</MenuItem>
            {['Rice', 'Wheat', 'Maize', 'Sugarcane', 'Cotton', 'Groundnut', 'Soybean', 'Millet'].map((c) => (
              <MenuItem key={c} value={c}>{c}</MenuItem>
            ))}
          </TextField>
        </Grid>
      </Grid>

      {data && (
        <>
          <Grid container spacing={2} mb={3}>
            <Grid item xs={12} sm={3}><MetricCard label="Dataset Records" value={data.total_dataset_rows} subtext={data.is_synthetic_dataset ? 'Synthetic Demo' : 'Uploaded CSV'} /></Grid>
            <Grid item xs={12} sm={3}><MetricCard label="Districts Tracked" value={data.district_map_points.length} /></Grid>
            <Grid item xs={12} sm={3}><MetricCard label="Registered Farmers" value={data.registered_farmers} /></Grid>
            <Grid item xs={12} sm={3}><MetricCard label="Predictions Logged" value={data.total_predictions_logged} /></Grid>
          </Grid>

          <Grid container spacing={3} mb={3}>
            <Grid item xs={12} md={7}>
              <Card sx={{ borderRadius: 3 }}>
                <CardContent>
                  <Typography variant="h6" fontWeight={700} mb={1.5}>Geographical District Yield Map (Leaflet)</Typography>
                  <DistrictLeafletMap points={data.district_map_points} />
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={5}>
              <Card sx={{ borderRadius: 3, height: '100%' }}>
                <CardContent>
                  <YearlyTrendChart trend={data.yearly_trend} />
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          <Card sx={{ borderRadius: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={700} mb={1.5}>District Yield Summary</Typography>
              <Table size="small">
                <TableHead>
                  <TableRow>
                    <TableCell>State</TableCell>
                    <TableCell>District</TableCell>
                    <TableCell>Top Crop</TableCell>
                    <TableCell>Avg Yield (t/ha)</TableCell>
                    <TableCell>Avg Rainfall (mm)</TableCell>
                    <TableCell>Est. Total Production (t)</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {data.district_map_points.map((d) => (
                    <TableRow key={`${d.state}-${d.district}`}>
                      <TableCell>{d.state}</TableCell>
                      <TableCell>{d.district}</TableCell>
                      <TableCell>{d.top_crop}</TableCell>
                      <TableCell>{d.avg_yield_t_ha}</TableCell>
                      <TableCell>{d.avg_rainfall_mm}</TableCell>
                      <TableCell>{d.total_estimated_tonnes}</TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </>
      )}
    </Container>
  );
}

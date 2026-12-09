import React, { useEffect, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Container,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';
import api from '../services/api';
import MetricCard from '../components/MetricCard';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../contexts/LanguageContext';

export default function FarmerDashboard() {
  const { user } = useAuth();
  const { t } = useLanguage();
  const [farms, setFarms] = useState([]);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    api.get('/farms/').then((r) => setFarms(r.data)).catch(() => {});
    api.get('/predictions/history?limit=10').then((r) => setHistory(r.data)).catch(() => {});
  }, []);

  const totalFields = farms.reduce((acc, f) => acc + (f.fields?.length || 0), 0);
  const totalArea = farms.reduce(
    (acc, f) => acc + (f.fields || []).reduce((s, fld) => s + fld.land_area_hectares, 0),
    0
  );
  const latest = history[0];

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Box
        sx={{
          background: 'linear-gradient(135deg, #1b5e20 0%, #2e7d32 65%, #43a047 100%)',
          color: '#fff',
          p: 3,
          borderRadius: 3,
          mb: 3,
        }}
      >
        <Typography variant="h4" fontWeight={700}>
          {t('welcome')}, {user?.full_name}
        </Typography>
        <Typography variant="body1" sx={{ opacity: 0.92, mt: 0.5 }}>
          {t('subtitle')}
        </Typography>
        <Box sx={{ mt: 2, display: 'flex', gap: 1.5, flexWrap: 'wrap' }}>
          <Button component={RouterLink} to="/predict" variant="contained" sx={{ bgcolor: '#fff', color: '#1b5e20', fontWeight: 700, '&:hover': { bgcolor: '#e8f5e9' } }}>
            {t('predictYield')}
          </Button>
          <Button component={RouterLink} to="/advisor" variant="outlined" sx={{ color: '#fff', borderColor: '#fff' }}>
            {t('smartAdvisor')}
          </Button>
          <Button component={RouterLink} to="/farms" variant="outlined" sx={{ color: '#fff', borderColor: '#fff' }}>
            {t('myFarms')}
          </Button>
        </Box>
      </Box>

      <Alert severity="info" sx={{ mb: 3 }}>{t('syntheticBanner')}</Alert>

      <Grid container spacing={2} mb={3}>
        <Grid item xs={12} sm={3}><MetricCard label="Farm Profiles" value={farms.length} subtext={`${totalArea.toFixed(1)} ha total`} /></Grid>
        <Grid item xs={12} sm={3}><MetricCard label={t('registeredFields')} value={totalFields} /></Grid>
        <Grid item xs={12} sm={3}><MetricCard label="Latest Predicted Yield" value={latest ? `${latest.predicted_yield_t_ha} t/ha` : '—'} subtext={latest?.crop || 'Run prediction'} /></Grid>
        <Grid item xs={12} sm={3}><MetricCard label="Latest Production" value={latest ? `${latest.total_production_tonnes} t` : '—'} subtext={latest?.district || ''} /></Grid>
      </Grid>

      <Card sx={{ borderRadius: 3 }}>
        <CardContent>
          <Typography variant="h6" fontWeight={700} color="#14452f" mb={2}>
            {t('predictionHistory')}
          </Typography>
          {history.length === 0 ? (
            <Typography variant="body2" color="text.secondary">No predictions recorded yet. Open Yield Prediction to run your first estimate.</Typography>
          ) : (
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell>Crop</TableCell>
                  <TableCell>District</TableCell>
                  <TableCell>Area (ha)</TableCell>
                  <TableCell>Yield (t/ha)</TableCell>
                  <TableCell>90% Interval</TableCell>
                  <TableCell>Production (t)</TableCell>
                  <TableCell>Model</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {history.map((row) => (
                  <TableRow key={row.id}>
                    <TableCell>{row.crop}</TableCell>
                    <TableCell>{row.district}</TableCell>
                    <TableCell>{row.area_hectares}</TableCell>
                    <TableCell>{row.predicted_yield_t_ha}</TableCell>
                    <TableCell>{row.interval_low_t_ha} - {row.interval_high_t_ha}</TableCell>
                    <TableCell>{row.total_production_tonnes}</TableCell>
                    <TableCell>{row.model_used}</TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </Container>
  );
}

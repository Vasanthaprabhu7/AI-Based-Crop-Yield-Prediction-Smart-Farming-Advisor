import React, { useEffect, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Container,
  Grid,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';
import api from '../services/api';
import MetricCard from '../components/MetricCard';
import { ModelComparisonChart } from '../components/Charts';

export default function AdminDashboard() {
  const [overview, setOverview] = useState(null);
  const [integrations, setIntegrations] = useState(null);
  const [statusMsg, setStatusMsg] = useState('');
  const [busy, setBusy] = useState(false);

  const loadData = async () => {
    const [ov, integ] = await Promise.all([api.get('/admin/overview'), api.get('/integrations/status')]);
    setOverview(ov.data);
    setIntegrations(integ.data);
  };

  useEffect(() => {
    loadData().catch(() => {});
  }, []);

  const handleRetrain = async () => {
    setBusy(true);
    setStatusMsg('');
    try {
      const res = await api.post('/admin/retrain', { run_optuna: false, n_trials: 6, train_lstm: true });
      setStatusMsg(`Retrained version ${res.data.version_tag} (Best: ${res.data.best_model_name})`);
      await loadData();
    } finally {
      setBusy(false);
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBusy(true);
    setStatusMsg('');
    try {
      const formData = new FormData();
      formData.append('file', file);
      const res = await api.post('/admin/upload-dataset?retrain=true', formData);
      setStatusMsg(`Uploaded ${file.name} (${res.data.cleaning_report.final_rows} clean rows) & retrained.`);
      await loadData();
    } catch (err) {
      setStatusMsg(err.response?.data?.detail || 'CSV upload failed.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" fontWeight={700} color="#14452f" gutterBottom>
        Admin Control Panel — Datasets, Models & System Activity
      </Typography>
      {statusMsg && <Alert severity="info" sx={{ mb: 2 }}>{statusMsg}</Alert>}

      {overview && (
        <>
          <Grid container spacing={2} mb={3}>
            <Grid item xs={6} sm={3}><MetricCard label="Total Users" value={overview.counts.total_users} subtext={`${overview.counts.farmers} Farmers / ${overview.counts.officers} Officers`} /></Grid>
            <Grid item xs={6} sm={3}><MetricCard label="Total Predictions" value={overview.counts.total_predictions} /></Grid>
            <Grid item xs={6} sm={3}><MetricCard label="Active Model" value={overview.active_model.best_model_name} subtext={overview.active_model.version_tag} /></Grid>
            <Grid item xs={6} sm={3}><MetricCard label="Best Test R²" value={overview.active_model.best_metrics?.R2} subtext={`RMSE ${overview.active_model.best_metrics?.RMSE}`} /></Grid>
          </Grid>

          <Card sx={{ borderRadius: 3, mb: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={700} mb={2}>Dataset Upload & Model Retraining</Typography>
              <Box sx={{ display: 'flex', gap: 2, flexWrap: 'wrap', alignItems: 'center' }}>
                <Button variant="contained" component="label" disabled={busy} sx={{ bgcolor: '#00695c' }}>
                  Upload Agricultural CSV & Retrain
                  <input type="file" hidden accept=".csv" onChange={handleFileUpload} />
                </Button>
                <Button variant="contained" onClick={handleRetrain} disabled={busy} sx={{ bgcolor: '#1b5e20' }}>
                  {busy ? 'Training Models...' : 'Retrain All ML + LSTM Models'}
                </Button>
              </Box>
              <Typography variant="caption" display="block" color="text.secondary" mt={1.5}>
                Cross-Validation — By Year Mean R²: {overview.active_model.cross_validation?.by_year?.mean_r2} | By District Mean R²: {overview.active_model.cross_validation?.by_district?.mean_r2}
              </Typography>
            </CardContent>
          </Card>

          <Grid container spacing={3} mb={3}>
            <Grid item xs={12} md={6}>
              <Card sx={{ borderRadius: 3, height: '100%' }}>
                <CardContent>
                  <Typography variant="h6" fontWeight={700} mb={1}>Model Comparison Table</Typography>
                  <Table size="small">
                    <TableHead>
                      <TableRow>
                        <TableCell>Model</TableCell>
                        <TableCell>MAE</TableCell>
                        <TableCell>RMSE</TableCell>
                        <TableCell>R²</TableCell>
                      </TableRow>
                    </TableHead>
                    <TableBody>
                      {overview.active_model.metrics.map((m) => (
                        <TableRow key={m.Model}>
                          <TableCell>{m.Model}</TableCell>
                          <TableCell>{m.MAE}</TableCell>
                          <TableCell>{m.RMSE}</TableCell>
                          <TableCell>{m.R2}</TableCell>
                        </TableRow>
                      ))}
                    </TableBody>
                  </Table>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} md={6}>
              <Card sx={{ borderRadius: 3, height: '100%' }}>
                <CardContent>
                  <ModelComparisonChart metrics={overview.active_model.metrics} />
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {integrations && (
            <Card sx={{ borderRadius: 3 }}>
              <CardContent>
                <Typography variant="h6" fontWeight={700} mb={1.5}>External Agricultural API Configuration Status</Typography>
                <Grid container spacing={1.5}>
                  {Object.entries(integrations).map(([key, info]) => (
                    <Grid item xs={12} sm={6} key={key}>
                      <Box sx={{ p: 1.5, bgcolor: '#f8fbf9', borderRadius: 2, border: '1px solid #d5e8d8' }}>
                        <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                          <Typography fontWeight={700}>{key}</Typography>
                          <Chip label={info.status} size="small" color={info.configured ? 'success' : 'warning'} />
                        </Box>
                        <Typography variant="caption" color="text.secondary">{info.note}</Typography>
                      </Box>
                    </Grid>
                  ))}
                </Grid>
              </CardContent>
            </Card>
          )}
        </>
      )}
    </Container>
  );
}

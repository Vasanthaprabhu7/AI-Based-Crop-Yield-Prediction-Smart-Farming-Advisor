import React, { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Container,
  Grid,
  MenuItem,
  Slider,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import api from '../services/api';
import MetricCard from '../components/MetricCard';
import { useLanguage } from '../contexts/LanguageContext';

export default function AdvisorPage() {
  const { t } = useLanguage();
  const [base, setBase] = useState({
    state: 'Tamil Nadu',
    district: 'Thanjavur',
    crop: 'Rice',
    crop_variety: 'IR-64',
    season: 'Kharif',
    soil_type: 'Alluvial',
    soil_ph: 6.4,
    nitrogen: 75,
    phosphorus: 35,
    potassium: 35,
    rainfall_mm: 850,
    temperature_c: 28,
    humidity: 74,
    area_hectares: 2.5,
    irrigation: 'Rainfed',
    fertilizer_used: 'Minimal',
    sowing_month: 'June',
  });
  const [advisory, setAdvisory] = useState(null);
  const [whatIf, setWhatIf] = useState(null);
  const [sim, setSim] = useState({ rainfall_mm: 1300, nitrogen: 110, phosphorus: 50, potassium: 50, irrigation: 'Drip', fertilizer_used: 'NPK Balanced', sowing_month: 'June' });
  const [costCfg, setCostCfg] = useState({ crop_price_per_tonne: 22000, fertilizer_cost_per_ha: 6500, irrigation_cost_per_ha: 4000, other_input_cost_per_ha: 12000 });
  const [costResult, setCostResult] = useState(null);

  const runAdvisory = async () => {
    const res = await api.post('/advisor/full-advisory', { prediction_input: base });
    setAdvisory(res.data);
  };

  const runWhatIf = async () => {
    const res = await api.post('/advisor/what-if', { baseline: base, ...sim });
    setWhatIf(res.data);
  };

  const runCostBenefit = async () => {
    const predYield = advisory?.prediction?.predicted_yield_t_ha || 4.0;
    const res = await api.post('/advisor/cost-benefit', {
      crop: base.crop,
      predicted_yield_t_ha: predYield,
      area_hectares: base.area_hectares,
      ...costCfg,
    });
    setCostResult(res.data);
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" fontWeight={700} color="#14452f" gutterBottom>
        {t('smartAdvisor')}
      </Typography>
      <Alert severity="warning" sx={{ mb: 3 }}>
        Advisory decision-support only. Always verify fertilizer, irrigation, and crop recommendations with local agricultural extension guidelines.
      </Alert>

      <Card sx={{ borderRadius: 3, mb: 3 }}>
        <CardContent>
          <Grid container spacing={2} mb={2}>
            <Grid item xs={6} sm={3}>
              <TextField select fullWidth label="Crop" value={base.crop} onChange={(e) => setBase({ ...base, crop: e.target.value })}>
                {['Rice', 'Wheat', 'Maize', 'Sugarcane', 'Cotton', 'Groundnut', 'Soybean', 'Millet'].map((c) => <MenuItem key={c} value={c}>{c}</MenuItem>)}
              </TextField>
            </Grid>
            <Grid item xs={6} sm={3}>
              <TextField select fullWidth label="Soil Type" value={base.soil_type} onChange={(e) => setBase({ ...base, soil_type: e.target.value })}>
                {['Alluvial', 'Black', 'Red', 'Loamy', 'Sandy', 'Clay'].map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
              </TextField>
            </Grid>
            <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Rainfall (mm)" value={base.rainfall_mm} onChange={(e) => setBase({ ...base, rainfall_mm: Number(e.target.value) })} /></Grid>
            <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Nitrogen (kg/ha)" value={base.nitrogen} onChange={(e) => setBase({ ...base, nitrogen: Number(e.target.value) })} /></Grid>
          </Grid>
          <Button variant="contained" onClick={runAdvisory} sx={{ bgcolor: '#1b5e20', fontWeight: 700 }}>
            Generate Advisory & Crop Recommendations
          </Button>
        </CardContent>
      </Card>

      {advisory && (
        <Grid container spacing={2} mb={3}>
          <Grid item xs={12} md={6}>
            <Card sx={{ borderRadius: 3, height: '100%' }}>
              <CardContent>
                <Typography variant="h6" fontWeight={700} mb={1}>Fertilizer, Irrigation & Sowing</Typography>
                {advisory.fertilizer_guidance.guidance.map((g, i) => <Typography key={i} variant="body2" mb={0.6}>• {g}</Typography>)}
                <Typography variant="body2" mt={1}><strong>Irrigation ({advisory.irrigation_guidance.status}):</strong> {advisory.irrigation_guidance.suggestions.join(' ')}</Typography>
                <Typography variant="body2" mt={1}><strong>Sowing ({advisory.sowing_guidance.status}):</strong> {advisory.sowing_guidance.message}</Typography>
              </CardContent>
            </Card>
          </Grid>
          <Grid item xs={12} md={6}>
            <Card sx={{ borderRadius: 3, height: '100%' }}>
              <CardContent>
                <Typography variant="h6" fontWeight={700} mb={1}>Weather Alerts & Top Crop Matches</Typography>
                <Stack spacing={1} mb={2}>
                  {advisory.weather_alerts.map((al, i) => (
                    <Alert key={i} severity={al.severity === 'High' ? 'error' : al.severity === 'Medium' ? 'warning' : 'success'}>
                      <strong>[{al.category}] {al.title}:</strong> {al.detail}
                    </Alert>
                  ))}
                </Stack>
                {advisory.crop_recommendations.slice(0, 3).map((rec, i) => (
                  <Box key={i} sx={{ mb: 1 }}>
                    <Chip label={`${rec.crop}: ${rec.suitability_score}/100`} color="success" size="small" sx={{ mr: 1 }} />
                    <Typography variant="caption">{rec.reason}</Typography>
                  </Box>
                ))}
              </CardContent>
            </Card>
          </Grid>
        </Grid>
      )}

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card sx={{ borderRadius: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={700} mb={2}>{t('whatIfTitle')}</Typography>
              <Typography variant="body2">Simulated Rainfall: {sim.rainfall_mm} mm</Typography>
              <Slider min={200} max={2400} step={25} value={sim.rainfall_mm} onChange={(_, v) => setSim({ ...sim, rainfall_mm: v })} />
              <Typography variant="body2">Simulated Nitrogen: {sim.nitrogen} kg/ha</Typography>
              <Slider min={15} max={240} step={5} value={sim.nitrogen} onChange={(_, v) => setSim({ ...sim, nitrogen: v })} />
              <Grid container spacing={1.5} my={1}>
                <Grid item xs={6}>
                  <TextField select fullWidth size="small" label="Irrigation" value={sim.irrigation} onChange={(e) => setSim({ ...sim, irrigation: e.target.value })}>
                    {['Drip', 'Sprinkler', 'Canal', 'Tube Well', 'Rainfed'].map((i) => <MenuItem key={i} value={i}>{i}</MenuItem>)}
                  </TextField>
                </Grid>
                <Grid item xs={6}>
                  <TextField select fullWidth size="small" label="Fertilizer" value={sim.fertilizer_used} onChange={(e) => setSim({ ...sim, fertilizer_used: e.target.value })}>
                    {['NPK Balanced', 'DAP + Potash', 'Urea Rich', 'Organic', 'Minimal'].map((f) => <MenuItem key={f} value={f}>{f}</MenuItem>)}
                  </TextField>
                </Grid>
              </Grid>
              <Button variant="contained" onClick={runWhatIf} sx={{ bgcolor: '#00695c', mt: 1 }}>Run What-If Simulation</Button>
              {whatIf && (
                <Grid container spacing={1.5} mt={1.5}>
                  <Grid item xs={4}><MetricCard label="Baseline" value={`${whatIf.baseline.predicted_yield_t_ha} t/ha`} /></Grid>
                  <Grid item xs={4}><MetricCard label="Simulated" value={`${whatIf.modified.predicted_yield_t_ha} t/ha`} /></Grid>
                  <Grid item xs={4}><MetricCard label="Delta" value={`${whatIf.yield_difference_t_ha >= 0 ? '+' : ''}${whatIf.yield_difference_t_ha}`} subtext={`${whatIf.percent_change}%`} /></Grid>
                </Grid>
              )}
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card sx={{ borderRadius: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={700} mb={2}>{t('costBenefitTitle')}</Typography>
              <Grid container spacing={1.5}>
                <Grid item xs={6}><TextField fullWidth size="small" type="number" label="Crop Price (₹/tonne)" value={costCfg.crop_price_per_tonne} onChange={(e) => setCostCfg({ ...costCfg, crop_price_per_tonne: Number(e.target.value) })} /></Grid>
                <Grid item xs={6}><TextField fullWidth size="small" type="number" label="Fertilizer Cost (₹/ha)" value={costCfg.fertilizer_cost_per_ha} onChange={(e) => setCostCfg({ ...costCfg, fertilizer_cost_per_ha: Number(e.target.value) })} /></Grid>
                <Grid item xs={6}><TextField fullWidth size="small" type="number" label="Irrigation Cost (₹/ha)" value={costCfg.irrigation_cost_per_ha} onChange={(e) => setCostCfg({ ...costCfg, irrigation_cost_per_ha: Number(e.target.value) })} /></Grid>
                <Grid item xs={6}><TextField fullWidth size="small" type="number" label="Other Input Cost (₹/ha)" value={costCfg.other_input_cost_per_ha} onChange={(e) => setCostCfg({ ...costCfg, other_input_cost_per_ha: Number(e.target.value) })} /></Grid>
              </Grid>
              <Button variant="contained" onClick={runCostBenefit} sx={{ bgcolor: '#1b5e20', mt: 2 }}>Estimate Net Benefit</Button>
              {costResult && (
                <Grid container spacing={1.5} mt={1.5}>
                  <Grid item xs={4}><MetricCard label="Gross Revenue" value={`₹${costResult.gross_revenue.toLocaleString()}`} /></Grid>
                  <Grid item xs={4}><MetricCard label="Total Cost" value={`₹${costResult.total_input_cost.toLocaleString()}`} /></Grid>
                  <Grid item xs={4}><MetricCard label="Net Benefit" value={`₹${costResult.estimated_net_benefit.toLocaleString()}`} subtext={`ROI ${costResult.estimated_roi_percent}%`} /></Grid>
                </Grid>
              )}
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Container>
  );
}

import React, { useEffect, useState } from 'react';
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  Card,
  CardContent,
  Container,
  Grid,
  MenuItem,
  TextField,
  Typography,
} from '@mui/material';
import api from '../services/api';
import MetricCard from '../components/MetricCard';
import { ShapBarChart } from '../components/Charts';
import { useLanguage } from '../contexts/LanguageContext';

export default function PredictionPage() {
  const { t } = useLanguage();
  const [meta, setMeta] = useState(null);
  const [form, setForm] = useState({
    state: 'Tamil Nadu',
    district: 'Thanjavur',
    crop: 'Rice',
    crop_variety: 'IR-64',
    season: 'Kharif',
    soil_type: 'Alluvial',
    soil_ph: 6.4,
    organic_carbon: 0.72,
    nitrogen: 95,
    phosphorus: 45,
    potassium: 45,
    rainfall_mm: 1300,
    temperature_c: 27,
    humidity: 76,
    solar_radiation: 18.5,
    ndvi: 0.62,
    area_hectares: 3.0,
    irrigation: 'Canal',
    fertilizer_used: 'NPK Balanced',
    sowing_month: 'June',
    year: 2026,
    model_override: '',
  });
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    api.get('/predictions/metadata').then((res) => setMeta(res.data)).catch(() => {});
  }, []);

  const handlePredict = async (e) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      const payload = { ...form, model_override: form.model_override || null };
      const res = await api.post('/predictions/yield', payload);
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Prediction failed.');
    } finally {
      setBusy(false);
    }
  };

  const downloadPdf = async () => {
    const res = await api.post(
      '/advisor/report-pdf',
      { prediction_input: { ...form, model_override: form.model_override || null } },
      { responseType: 'blob' }
    );
    const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
    const a = document.createElement('a');
    a.href = url;
    a.download = `smart_farm_report_${form.crop.toLowerCase()}.pdf`;
    a.click();
  };

  const states = meta ? Object.keys(meta.state_district_map || {}) : ['Tamil Nadu', 'Punjab', 'Maharashtra', 'Karnataka'];
  const districts = (meta?.state_district_map?.[form.state]) || [form.district];

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" fontWeight={700} color="#14452f" gutterBottom>
        {t('predictYield')}
      </Typography>
      <Alert severity="info" sx={{ mb: 3 }}>{t('syntheticBanner')}</Alert>
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Card sx={{ borderRadius: 3, mb: 3 }}>
        <CardContent>
          <Box component="form" onSubmit={handlePredict}>
            <Grid container spacing={2}>
              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="State" value={form.state} onChange={(e) => setForm({ ...form, state: e.target.value, district: (meta?.state_district_map?.[e.target.value]?.[0]) || form.district })}>
                  {states.map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={3}>
                <Autocomplete
                  freeSolo
                  options={districts}
                  value={form.district}
                  onChange={(_, val) => setForm({ ...form, district: val || '' })}
                  onInputChange={(_, val) => setForm({ ...form, district: val })}
                  renderInput={(params) => <TextField {...params} label="District" required fullWidth />}
                />
              </Grid>
              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="Crop" value={form.crop} onChange={(e) => setForm({ ...form, crop: e.target.value })}>
                  {(meta?.category_options?.Crop || ['Rice', 'Wheat', 'Maize', 'Sugarcane', 'Cotton', 'Groundnut', 'Soybean', 'Millet']).map((c) => <MenuItem key={c} value={c}>{c}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="Season" value={form.season} onChange={(e) => setForm({ ...form, season: e.target.value })}>
                  {['Kharif', 'Rabi', 'Zaid', 'Whole Year'].map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
                </TextField>
              </Grid>

              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="Soil Type" value={form.soil_type} onChange={(e) => setForm({ ...form, soil_type: e.target.value })}>
                  {['Alluvial', 'Black', 'Red', 'Loamy', 'Sandy', 'Clay'].map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="Irrigation" value={form.irrigation} onChange={(e) => setForm({ ...form, irrigation: e.target.value })}>
                  {['Drip', 'Sprinkler', 'Canal', 'Tube Well', 'Rainfed'].map((i) => <MenuItem key={i} value={i}>{i}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="Fertilizer" value={form.fertilizer_used} onChange={(e) => setForm({ ...form, fertilizer_used: e.target.value })}>
                  {['NPK Balanced', 'DAP + Potash', 'Urea Rich', 'Organic', 'Minimal'].map((f) => <MenuItem key={f} value={f}>{f}</MenuItem>)}
                </TextField>
              </Grid>
              <Grid item xs={12} sm={3}>
                <TextField select fullWidth label="Sowing Month" value={form.sowing_month} onChange={(e) => setForm({ ...form, sowing_month: e.target.value })}>
                  {['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'].map((m) => <MenuItem key={m} value={m}>{m}</MenuItem>)}
                </TextField>
              </Grid>

              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Soil pH" inputProps={{ step: 0.1 }} value={form.soil_ph} onChange={(e) => setForm({ ...form, soil_ph: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Nitrogen (kg/ha)" value={form.nitrogen} onChange={(e) => setForm({ ...form, nitrogen: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Phosphorus (kg/ha)" value={form.phosphorus} onChange={(e) => setForm({ ...form, phosphorus: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Potassium (kg/ha)" value={form.potassium} onChange={(e) => setForm({ ...form, potassium: Number(e.target.value) })} /></Grid>

              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Rainfall (mm)" value={form.rainfall_mm} onChange={(e) => setForm({ ...form, rainfall_mm: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Temperature (°C)" inputProps={{ step: 0.5 }} value={form.temperature_c} onChange={(e) => setForm({ ...form, temperature_c: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Humidity (%)" value={form.humidity} onChange={(e) => setForm({ ...form, humidity: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={3}><TextField fullWidth type="number" label="Area (hectares)" inputProps={{ step: 0.5 }} value={form.area_hectares} onChange={(e) => setForm({ ...form, area_hectares: Number(e.target.value) })} /></Grid>

              <Grid item xs={6} sm={4}><TextField fullWidth type="number" label="Solar Radiation (MJ/m²)" inputProps={{ step: 0.5 }} value={form.solar_radiation} onChange={(e) => setForm({ ...form, solar_radiation: Number(e.target.value) })} /></Grid>
              <Grid item xs={6} sm={4}><TextField fullWidth type="number" label="NDVI (Optional Satellite)" inputProps={{ step: 0.02 }} value={form.ndvi} onChange={(e) => setForm({ ...form, ndvi: Number(e.target.value) })} /></Grid>
              <Grid item xs={12} sm={4}>
                <TextField select fullWidth label="Model Selection" value={form.model_override} onChange={(e) => setForm({ ...form, model_override: e.target.value })}>
                  <MenuItem value="">Auto (Best Performing)</MenuItem>
                  {(meta?.available_models || []).map((m) => <MenuItem key={m} value={m}>{m}</MenuItem>)}
                </TextField>
              </Grid>

              <Grid item xs={12}>
                <Button type="submit" fullWidth variant="contained" size="large" disabled={busy} sx={{ bgcolor: '#1b5e20', py: 1.4, fontWeight: 700 }}>
                  {t('predictButton')}
                </Button>
              </Grid>
            </Grid>
          </Box>
        </CardContent>
      </Card>

      {result && (
        <Box>
          <Grid container spacing={2} mb={3}>
            <Grid item xs={12} sm={3}><MetricCard label={t('predictedYield')} value={`${result.predicted_yield_t_ha} t/ha`} subtext={result.model_used} /></Grid>
            <Grid item xs={12} sm={3}><MetricCard label={t('totalProduction')} value={`${result.total_production_tonnes} t`} subtext={`Area: ${result.area_hectares} ha`} /></Grid>
            <Grid item xs={12} sm={3}><MetricCard label={t('calibratedInterval')} value={`${result.prediction_interval_90.low_t_ha} - ${result.prediction_interval_90.high_t_ha}`} subtext="90% Conformal Interval" /></Grid>
            <Grid item xs={12} sm={3}><MetricCard label="Location / Crop" value={result.crop} subtext={`${result.district}, ${result.state}`} /></Grid>
          </Grid>

          <Card sx={{ borderRadius: 3, mb: 2 }}>
            <CardContent>
              <ShapBarChart drivers={result.shap_drivers} />
              <Button variant="contained" onClick={downloadPdf} sx={{ mt: 2.5, bgcolor: '#00695c' }}>
                {t('downloadPdf')}
              </Button>
            </CardContent>
          </Card>
        </Box>
      )}
    </Container>
  );
}

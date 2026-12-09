import React, { useEffect, useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Container,
  Grid,
  IconButton,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import DeleteIcon from '@mui/icons-material/Delete';
import api from '../services/api';

export default function FarmsPage() {
  const [farms, setFarms] = useState([]);
  const [farmForm, setFarmForm] = useState({ farm_name: '', state: 'Tamil Nadu', district: 'Thanjavur' });
  const [fieldForm, setFieldForm] = useState({
    farm_id: '',
    field_name: '',
    location_label: '',
    state: 'Tamil Nadu',
    district: 'Thanjavur',
    land_area_hectares: 2.5,
    soil_type: 'Alluvial',
    soil_ph: 6.5,
    nitrogen: 90,
    phosphorus: 45,
    potassium: 45,
    irrigation_type: 'Canal',
    crop_history: 'Rice (Kharif)',
  });
  const [msg, setMsg] = useState('');

  const loadFarms = async () => {
    const res = await api.get('/farms/');
    setFarms(res.data);
    if (res.data.length > 0 && !fieldForm.farm_id) {
      setFieldForm((prev) => ({ ...prev, farm_id: res.data[0].id }));
    }
  };

  useEffect(() => {
    loadFarms();
  }, []);

  const createFarm = async (e) => {
    e.preventDefault();
    await api.post('/farms/', farmForm);
    setFarmForm({ farm_name: '', state: 'Tamil Nadu', district: 'Thanjavur' });
    setMsg('Farm profile created.');
    loadFarms();
  };

  const createField = async (e) => {
    e.preventDefault();
    if (!fieldForm.farm_id) return;
    await api.post(`/farms/${fieldForm.farm_id}/fields`, fieldForm);
    setFieldForm((prev) => ({ ...prev, field_name: '', location_label: '' }));
    setMsg('Field added to farm profile.');
    loadFarms();
  };

  const deleteField = async (fieldId) => {
    await api.delete(`/farms/fields/${fieldId}`);
    loadFarms();
  };

  return (
    <Container maxWidth="lg" sx={{ py: 4 }}>
      <Typography variant="h4" fontWeight={700} color="#14452f" mb={2}>
        Farm Profiles & Registered Fields
      </Typography>
      {msg && <Alert severity="success" sx={{ mb: 2 }}>{msg}</Alert>}

      <Grid container spacing={3}>
        <Grid item xs={12} md={5}>
          <Card sx={{ borderRadius: 3, mb: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={700} mb={2}>Create Farm Profile</Typography>
              <Box component="form" onSubmit={createFarm}>
                <Stack spacing={1.8}>
                  <TextField label="Farm Name" value={farmForm.farm_name} onChange={(e) => setFarmForm({ ...farmForm, farm_name: e.target.value })} required />
                  <TextField label="State" value={farmForm.state} onChange={(e) => setFarmForm({ ...farmForm, state: e.target.value })} required />
                  <TextField label="District" value={farmForm.district} onChange={(e) => setFarmForm({ ...farmForm, district: e.target.value })} required />
                  <Button type="submit" variant="contained" sx={{ bgcolor: '#1b5e20' }}>Add Farm</Button>
                </Stack>
              </Box>
            </CardContent>
          </Card>

          <Card sx={{ borderRadius: 3 }}>
            <CardContent>
              <Typography variant="h6" fontWeight={700} mb={2}>Add Field to Farm</Typography>
              <Box component="form" onSubmit={createField}>
                <Stack spacing={1.6}>
                  <TextField select label="Farm" value={fieldForm.farm_id} onChange={(e) => setFieldForm({ ...fieldForm, farm_id: e.target.value })} required>
                    {farms.map((f) => (
                      <MenuItem key={f.id} value={f.id}>{f.farm_name}</MenuItem>
                    ))}
                  </TextField>
                  <TextField label="Field Name" value={fieldForm.field_name} onChange={(e) => setFieldForm({ ...fieldForm, field_name: e.target.value })} required />
                  <TextField label="Location / Village" value={fieldForm.location_label} onChange={(e) => setFieldForm({ ...fieldForm, location_label: e.target.value })} required />
                  <Grid container spacing={1}>
                    <Grid item xs={6}><TextField label="Area (ha)" type="number" fullWidth value={fieldForm.land_area_hectares} onChange={(e) => setFieldForm({ ...fieldForm, land_area_hectares: Number(e.target.value) })} /></Grid>
                    <Grid item xs={6}><TextField label="Soil pH" type="number" fullWidth value={fieldForm.soil_ph} onChange={(e) => setFieldForm({ ...fieldForm, soil_ph: Number(e.target.value) })} /></Grid>
                  </Grid>
                  <TextField select label="Soil Type" value={fieldForm.soil_type} onChange={(e) => setFieldForm({ ...fieldForm, soil_type: e.target.value })}>
                    {['Alluvial', 'Black', 'Red', 'Loamy', 'Sandy', 'Clay'].map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}
                  </TextField>
                  <TextField select label="Irrigation Type" value={fieldForm.irrigation_type} onChange={(e) => setFieldForm({ ...fieldForm, irrigation_type: e.target.value })}>
                    {['Drip', 'Sprinkler', 'Canal', 'Tube Well', 'Rainfed'].map((i) => <MenuItem key={i} value={i}>{i}</MenuItem>)}
                  </TextField>
                  <TextField label="Crop History" value={fieldForm.crop_history} onChange={(e) => setFieldForm({ ...fieldForm, crop_history: e.target.value })} />
                  <Button type="submit" variant="contained" sx={{ bgcolor: '#1b5e20' }}>Add Field</Button>
                </Stack>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={7}>
          <Stack spacing={2}>
            {farms.map((farm) => (
              <Card key={farm.id} sx={{ borderRadius: 3, border: '1px solid #d5e8d8' }}>
                <CardContent>
                  <Typography variant="h6" fontWeight={700} color="#14452f">
                    {farm.farm_name} ({farm.district}, {farm.state})
                  </Typography>
                  {farm.fields.length === 0 ? (
                    <Typography variant="body2" color="text.secondary" mt={1}>No fields added yet.</Typography>
                  ) : (
                    farm.fields.map((fld) => (
                      <Box key={fld.id} sx={{ mt: 1.5, p: 1.5, bgcolor: '#f8fbf9', borderRadius: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <Box>
                          <Typography fontWeight={700}>{fld.field_name} — {fld.land_area_hectares} ha</Typography>
                          <Typography variant="body2" color="text.secondary">
                            {fld.location_label} | Soil: {fld.soil_type} (pH {fld.soil_ph}) | {fld.irrigation_type}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">History: {fld.crop_history || 'N/A'}</Typography>
                        </Box>
                        <IconButton color="error" onClick={() => deleteField(fld.id)}><DeleteIcon /></IconButton>
                      </Box>
                    ))
                  )}
                </CardContent>
              </Card>
            ))}
          </Stack>
        </Grid>
      </Grid>
    </Container>
  );
}

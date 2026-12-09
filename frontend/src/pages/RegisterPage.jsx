import React, { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Checkbox,
  Container,
  FormControlLabel,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../contexts/LanguageContext';

export default function RegisterPage() {
  const { register, loading } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    password: '',
    role: 'farmer',
    preferred_language: 'en',
    consent_given: true,
  });
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      await register(form);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Registration failed.');
    }
  };

  return (
    <Container maxWidth="sm" sx={{ py: 5 }}>
      <Card sx={{ borderRadius: 4, border: '1px solid #cce3d0' }}>
        <CardContent sx={{ p: 4 }}>
          <Typography variant="h5" fontWeight={700} color="#14452f" mb={2}>
            {t('register')} — {t('appName')}
          </Typography>
          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

          <Box component="form" onSubmit={handleSubmit}>
            <Stack spacing={2}>
              <TextField label="Full Name" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} required />
              <TextField label="Email" type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
              <TextField label="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
              <TextField label="Password (min 8 chars)" type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
              <TextField select label="Role" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                <MenuItem value="farmer">Farmer</MenuItem>
                <MenuItem value="officer">Agricultural Officer</MenuItem>
              </TextField>
              <TextField select label="Preferred Language" value={form.preferred_language} onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}>
                <MenuItem value="en">English</MenuItem>
                <MenuItem value="ta">தமிழ் (Tamil)</MenuItem>
                <MenuItem value="hi">हिन्दी (Hindi)</MenuItem>
              </TextField>
              <FormControlLabel
                control={<Checkbox checked={form.consent_given} onChange={(e) => setForm({ ...form, consent_given: e.target.checked })} />}
                label="I consent to storing my farm and field data per GDPR-aligned privacy controls."
              />
              <Button type="submit" variant="contained" disabled={loading} sx={{ bgcolor: '#1b5e20' }}>
                {t('register')}
              </Button>
            </Stack>
          </Box>
          <Typography variant="body2" mt={2} textAlign="center">
            Already registered? <RouterLink to="/login">{t('login')}</RouterLink>
          </Typography>
        </CardContent>
      </Card>
    </Container>
  );
}

import React, { useState } from 'react';
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Container,
  Divider,
  Stack,
  TextField,
  Typography,
} from '@mui/material';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../contexts/LanguageContext';

export default function LoginPage() {
  const { login, loading } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [email, setEmail] = useState('farmer@smartfarm.ai');
  const [password, setPassword] = useState('Farmer@123');
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const user = await login(email, password);
      if (user.role === 'admin') navigate('/admin');
      else if (user.role === 'officer') navigate('/officer');
      else navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check credentials.');
    }
  };

  const quickFill = (em, pw) => {
    setEmail(em);
    setPassword(pw);
  };

  return (
    <Container maxWidth="sm" sx={{ py: 6 }}>
      <Card sx={{ borderRadius: 4, border: '1px solid #cce3d0', boxShadow: '0 8px 28px rgba(20,69,47,0.1)' }}>
        <CardContent sx={{ p: 4 }}>
          <Typography variant="h4" fontWeight={700} color="#14452f" gutterBottom>
            {t('appName')}
          </Typography>
          <Typography variant="body2" color="text.secondary" mb={3}>
            {t('tagline')}
          </Typography>

          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

          <Box component="form" onSubmit={handleSubmit}>
            <Stack spacing={2.2}>
              <TextField label="Email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required fullWidth />
              <TextField label="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required fullWidth />
              <Button
                type="submit"
                variant="contained"
                size="large"
                disabled={loading}
                sx={{ bgcolor: '#1b5e20', '&:hover': { bgcolor: '#2e7d32' }, py: 1.3, fontWeight: 700 }}
              >
                {t('login')}
              </Button>
            </Stack>
          </Box>

          <Divider sx={{ my: 3 }}>Demo Role Credentials</Divider>
          <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
            <Button size="small" variant="outlined" onClick={() => quickFill('farmer@smartfarm.ai', 'Farmer@123')}>
              Farmer Demo
            </Button>
            <Button size="small" variant="outlined" onClick={() => quickFill('officer@smartfarm.ai', 'Officer@123')}>
              Agri Officer Demo
            </Button>
            <Button size="small" variant="outlined" onClick={() => quickFill('admin@smartfarm.ai', 'Admin@123')}>
              Admin Demo
            </Button>
          </Stack>

          <Typography variant="body2" sx={{ mt: 3 }} textAlign="center">
            New farmer? <RouterLink to="/register">{t('register')}</RouterLink>
          </Typography>
        </CardContent>
      </Card>
    </Container>
  );
}

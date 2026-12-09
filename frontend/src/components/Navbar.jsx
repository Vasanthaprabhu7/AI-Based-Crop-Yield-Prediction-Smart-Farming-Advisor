import React from 'react';
import {
  AppBar,
  Box,
  Button,
  Chip,
  FormControl,
  MenuItem,
  Select,
  Toolbar,
  Typography,
} from '@mui/material';
import AgricultureIcon from '@mui/icons-material/Agriculture';
import LogoutIcon from '@mui/icons-material/Logout';
import { Link as RouterLink, useLocation } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import { useLanguage } from '../contexts/LanguageContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const location = useLocation();

  const navItems = [
    { to: '/', label: t('dashboard'), roles: ['farmer', 'officer', 'admin'] },
    { to: '/predict', label: t('predictYield'), roles: ['farmer', 'officer', 'admin'] },
    { to: '/advisor', label: t('smartAdvisor'), roles: ['farmer', 'officer', 'admin'] },
    { to: '/farms', label: t('myFarms'), roles: ['farmer', 'officer', 'admin'] },
    { to: '/officer', label: t('officerPortal'), roles: ['officer', 'admin'] },
    { to: '/admin', label: t('adminPanel'), roles: ['admin'] },
  ].filter((item) => !user || item.roles.includes(user.role));

  return (
    <AppBar position="sticky" sx={{ bgcolor: '#14452f', boxShadow: '0 4px 14px rgba(20,69,47,0.18)' }}>
      <Toolbar sx={{ gap: 1.5, flexWrap: 'wrap', py: 0.5 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mr: 2 }}>
          <AgricultureIcon sx={{ color: '#a5d6a7' }} />
          <Typography variant="h6" fontWeight={700} color="#ffffff" noWrap>
            {t('appName')}
          </Typography>
        </Box>

        {user && (
          <Box sx={{ display: 'flex', gap: 0.75, flexGrow: 1, flexWrap: 'wrap' }}>
            {navItems.map((item) => {
              const active = location.pathname === item.to;
              return (
                <Button
                  key={item.to}
                  component={RouterLink}
                  to={item.to}
                  size="small"
                  sx={{
                    color: '#ffffff',
                    bgcolor: active ? 'rgba(255,255,255,0.2)' : 'transparent',
                    fontWeight: active ? 700 : 500,
                    textTransform: 'none',
                    '&:hover': { bgcolor: 'rgba(255,255,255,0.14)' },
                  }}
                >
                  {item.label}
                </Button>
              );
            })}
          </Box>
        )}

        <FormControl size="small" sx={{ minWidth: 110 }}>
          <Select
            value={lang}
            onChange={(e) => setLang(e.target.value)}
            sx={{
              color: '#fff',
              bgcolor: 'rgba(255,255,255,0.12)',
              '.MuiOutlinedInput-notchedOutline': { borderColor: 'rgba(255,255,255,0.35)' },
              '.MuiSvgIcon-root': { color: '#fff' },
            }}
          >
            <MenuItem value="en">English</MenuItem>
            <MenuItem value="ta">தமிழ்</MenuItem>
            <MenuItem value="hi">हिन्दी</MenuItem>
          </Select>
        </FormControl>

        {user && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Chip
              label={`${user.role.toUpperCase()}`}
              size="small"
              sx={{ bgcolor: '#2e7d32', color: '#fff', fontWeight: 700 }}
            />
            <Button
              variant="outlined"
              size="small"
              startIcon={<LogoutIcon />}
              onClick={logout}
              sx={{
                color: '#fff',
                borderColor: 'rgba(255,255,255,0.5)',
                textTransform: 'none',
                '&:hover': { borderColor: '#fff', bgcolor: 'rgba(255,255,255,0.12)' },
              }}
            >
              {t('logout')}
            </Button>
          </Box>
        )}
      </Toolbar>
    </AppBar>
  );
}

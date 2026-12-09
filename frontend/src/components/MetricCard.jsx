import React from 'react';
import { Card, CardContent, Typography } from '@mui/material';

export default function MetricCard({ label, value, subtext }) {
  return (
    <Card
      sx={{
        height: '100%',
        borderRadius: 3,
        border: '1px solid #d5e8d8',
        borderLeft: '5px solid #1b5e20',
        boxShadow: '0 2px 10px rgba(20, 69, 47, 0.06)',
        bgcolor: '#ffffff',
      }}
    >
      <CardContent>
        <Typography variant="caption" sx={{ color: '#4b6356', fontWeight: 700, textTransform: 'uppercase' }}>
          {label}
        </Typography>
        <Typography variant="h5" sx={{ color: '#14452f', fontWeight: 700, mt: 0.5 }}>
          {value}
        </Typography>
        {subtext && (
          <Typography variant="body2" sx={{ color: '#5c7265', mt: 0.5 }}>
            {subtext}
          </Typography>
        )}
      </CardContent>
    </Card>
  );
}

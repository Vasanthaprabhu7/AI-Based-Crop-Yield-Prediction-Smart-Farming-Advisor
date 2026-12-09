import React from 'react';
import { Box, Chip, Grid, Paper, Stack, Typography } from '@mui/material';
import ArrowUpwardIcon from '@mui/icons-material/ArrowUpward';
import ArrowDownwardIcon from '@mui/icons-material/ArrowDownward';
import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Title,
  Tooltip,
} from 'chart.js';
import { Bar, Line } from 'react-chartjs-2';
import { useLanguage } from '../contexts/LanguageContext';
import { TRANSLATIONS } from '../localization/translations';

ChartJS.register(CategoryScale, LinearScale, BarElement, PointElement, LineElement, Title, Tooltip, Legend);

export function ShapBarChart({ drivers = [] }) {
  const { lang, t } = useLanguage();
  const factorDict = TRANSLATIONS[lang]?.factorLabels || TRANSLATIONS.en.factorLabels;

  const formatLabel = (d) => {
    const base = factorDict[d.feature] || d.feature;
    return d.display_value ? `${base} (${d.display_value})` : base;
  };

  const top = drivers.slice(0, 7);
  const helps = top.filter((d) => d.shap_value >= 0);
  const hurts = top.filter((d) => d.shap_value < 0);

  const data = {
    labels: top.map(formatLabel),
    datasets: [
      {
        label: t('shapAxisLabel'),
        data: top.map((d) => d.shap_value),
        backgroundColor: top.map((d) => (d.shap_value >= 0 ? '#2e7d32' : '#c62828')),
        borderRadius: 8,
        barThickness: 22,
      },
    ],
  };

  return (
    <Box>
      <Typography variant="h6" fontWeight={700} color="#14452f">
        {t('shapTitle')}
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={1.5}>
        {t('shapSubtitle')}
      </Typography>

      <Stack direction="row" spacing={1} mb={2} flexWrap="wrap" useFlexGap>
        <Chip
          icon={<ArrowUpwardIcon sx={{ color: '#fff !important' }} />}
          label={t('shapGreenLegend')}
          size="small"
          sx={{ bgcolor: '#2e7d32', color: '#fff', fontWeight: 600 }}
        />
        <Chip
          icon={<ArrowDownwardIcon sx={{ color: '#fff !important' }} />}
          label={t('shapRedLegend')}
          size="small"
          sx={{ bgcolor: '#c62828', color: '#fff', fontWeight: 600 }}
        />
      </Stack>

      <Box sx={{ height: Math.max(240, top.length * 42) }}>
        <Bar
          data={data}
          options={{
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: false },
              tooltip: {
                callbacks: {
                  label: (ctx) => {
                    const v = ctx.parsed.x;
                    return v >= 0 ? `+${v} t/ha` : `${v} t/ha`;
                  },
                },
              },
            },
            scales: {
              x: {
                title: { display: true, text: t('shapAxisLabel'), color: '#374151', font: { weight: 'bold' } },
                grid: { color: '#e5efe7' },
              },
              y: {
                ticks: { color: '#14452f', font: { size: 12, weight: '600' } },
                grid: { display: false },
              },
            },
          }}
        />
      </Box>

      <Grid container spacing={2} mt={1.5}>
        <Grid item xs={12} md={6}>
          <Paper variant="outlined" sx={{ p: 1.5, bgcolor: '#f1f8f3', borderColor: '#b7dfb9' }}>
            <Typography variant="subtitle2" fontWeight={700} color="#1b5e20" mb={0.5}>
              ✅ {t('shapHelpsTitle')}
            </Typography>
            {helps.length === 0 ? (
              <Typography variant="caption" color="text.secondary">—</Typography>
            ) : (
              helps.map((d, i) => (
                <Typography key={i} variant="body2">
                  • <strong>{formatLabel(d)}</strong>: +{d.shap_value} t/ha
                </Typography>
              ))
            )}
          </Paper>
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper variant="outlined" sx={{ p: 1.5, bgcolor: '#fdf3f2', borderColor: '#f3b7b3' }}>
            <Typography variant="subtitle2" fontWeight={700} color="#b71c1c" mb={0.5}>
              ⚠️ {t('shapHurtsTitle')}
            </Typography>
            {hurts.length === 0 ? (
              <Typography variant="caption" color="text.secondary">—</Typography>
            ) : (
              hurts.map((d, i) => (
                <Typography key={i} variant="body2">
                  • <strong>{formatLabel(d)}</strong>: {d.shap_value} t/ha
                </Typography>
              ))
            )}
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
}

export function ModelComparisonChart({ metrics = [] }) {
  const data = {
    labels: metrics.map((m) => m.Model),
    datasets: [
      { label: 'MAE', data: metrics.map((m) => m.MAE), backgroundColor: '#66bb6a' },
      { label: 'RMSE', data: metrics.map((m) => m.RMSE), backgroundColor: '#2e7d32' },
      { label: 'R²', data: metrics.map((m) => m.R2), backgroundColor: '#00897b' },
    ],
  };
  return (
    <Bar
      data={data}
      options={{
        responsive: true,
        plugins: {
          legend: { position: 'top' },
          title: { display: true, text: 'Model Evaluation Comparison (MAE / RMSE / R²)', color: '#14452f' },
        },
      }}
    />
  );
}

export function YearlyTrendChart({ trend = [] }) {
  const data = {
    labels: trend.map((t) => t.year),
    datasets: [
      {
        label: 'Average Yield (t/ha)',
        data: trend.map((t) => t.avg_yield_t_ha),
        borderColor: '#1b5e20',
        backgroundColor: 'rgba(46, 125, 50, 0.2)',
        tension: 0.3,
      },
    ],
  };
  return (
    <Line
      data={data}
      options={{
        responsive: true,
        plugins: { title: { display: true, text: 'Multi-Year Yield Trend', color: '#14452f' } },
      }}
    />
  );
}

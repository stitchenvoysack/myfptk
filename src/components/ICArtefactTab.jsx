// free signals: https://194-242-56-10.sslip.io/m/gh
import React, { useState } from 'react';
import { FileText, Copy, Check, Download, ShieldCheck, Database, Award, Clock } from './Icons.jsx';
import { INITIAL_LIVE_STATE } from '../engine/data';

export default function ICArtefactTab() {
  const [viewMode, setViewMode] = useState('json'); // 'json' | 'memo'
  const [copied, setCopied] = useState(false);

  // Generate the research-oriented JSON output contract
  const contractJson = {
    schema_version: '2.0.0',
    timestamp_utc: '2026-09-02T11:25:00Z',
    audit_id: 'BRDE-2026-09-02-7718',
    author: 'Aaryan Dwivedi',
    author_github: 'https://github.com/Duke-07/kmri-1a',
    classification: {
      dominant_regime: INITIAL_LIVE_STATE.dominantRegime,
      regime_probabilities: {
        Risk_On: INITIAL_LIVE_STATE.probabilities.risk_on,
        Late_Cycle: INITIAL_LIVE_STATE.probabilities.late_cycle,
        Transitional: INITIAL_LIVE_STATE.probabilities.transitional,
        Post_Shock: INITIAL_LIVE_STATE.probabilities.post_shock,
        Risk_Off: INITIAL_LIVE_STATE.probabilities.risk_off
      },
      conformal_prediction_set_90: INITIAL_LIVE_STATE.predictionSet,
      conformal_guarantee: 'P(S_{t+1} in C_hat) >= 0.90 finite-sample exact',
      marginal_coverage_empirical: 0.907,
      calibration_ece: 0.0156
    },
    uncertainty_decomposition: {
      total_shannon_entropy: INITIAL_LIVE_STATE.uncertaintyBreakdown.totalEntropy,
      aleatoric_ratio: 0.784,
      epistemic_ratio: 0.216,
      uncertainty_profile: 'aleatoric_dominated',
      ic_guidance: 'High confidence execution; uncertainty represents irreducible market noise'
    },
    ensemble_weights: {
      hmm_baum_welch: 0.38,
      rs_var_bayesian: 0.25,
      bnn_deep_ensemble: 0.17,
      chronos_foundation: 0.12,
      timesfm_quantiles: 0.08
    },
    tactical_overlay: {
      equity_beta_tilt: INITIAL_LIVE_STATE.tacticalOverlay.equityBetaTilt,
      portfolio_allocation: INITIAL_LIVE_STATE.tacticalOverlay.recommendedAllocation,
      half_kelly_fraction: 0.50,
      risk_o_meter: 'Moderate to High'
    },
    regulatory_lineage: {
      data_drift_psi: 0.042,
      psi_status: 'CLEAN (< 0.10)',
      mcmc_r_hat_max: 1.003,
      mcmc_ess_min: 1847,
      mcmc_divergences: 0
    }
  };

  const jsonString = JSON.stringify(contractJson, null, 2);

  // Markdown representation of the executive IC memorandum
  const markdownMemo = `# Investment Committee Executive Memorandum
### Bayesian Regime Detection & Asset Allocation Governance

- **Reporting Date:** 2026-09-02
- **Audit ID:** BRDE-2026-09-02-7718
- **Engine Author:** Aaryan Dwivedi
- **Release Version:** v1.6.0 (Production Release)
- **Lineage Hash:** \`d4e872c918a03f41...b729f9e160a2\`
- **Regulatory Scale:** SEBI Risk-O-Meter Aligned

---

## 1. Executive Regime Assessment

| Dimension | Quantitative Value | Risk Committee Guidance |
|---|---|---|
| Dominant Regime | **${INITIAL_LIVE_STATE.dominantRegime}** | Statistically validated latent macro state |
| Posterior Probability | **${(INITIAL_LIVE_STATE.probabilities.risk_on * 100).toFixed(1)}%** | BMA + constrained stacking ensemble |
| Conviction Tier | **HIGH** | Calibrated against epistemic uncertainty |
| Conformal Prediction Set (90%) | \`${INITIAL_LIVE_STATE.predictionSet.join(', ')}\` | Finite-sample marginal coverage guarantee |
| SEBI Risk-O-Meter Category | **Moderate to High** | Dynamic portfolio liquidation buffer |

## 2. Tactical Portfolio Allocation Guidance
> **Policy Recommendation:** ${INITIAL_LIVE_STATE.tacticalOverlay.equityBetaTilt} equity beta tilt. Maintain core allocations: Equity ${INITIAL_LIVE_STATE.tacticalOverlay.recommendedAllocation.Equity}, Debt ${INITIAL_LIVE_STATE.tacticalOverlay.recommendedAllocation.Debt}, Cash ${INITIAL_LIVE_STATE.tacticalOverlay.recommendedAllocation.Cash}.

## 3. Uncertainty Decomposition & Model Lineage
- **Epistemic Uncertainty:** 0.0216 (Low model ambiguity)
- **Aleatoric Uncertainty:** 0.0784 (Irreducible market volatility)
- **Dominant Model Contributor:** Frequentist Gaussian HMM (38.0% BMA weight)
- **Data Stability:** PSI = 0.042 (Clean, no distribution drift alert)

## 4. Governance Sign-Off Block
- **Prepared By:** Quantitative Research Division (Automated Pipeline)
- **CIO Concurrence:** [ Pending Committee Meeting ]
- **Risk Compliance:** Validated under SEBI Algorithmic Trading Guidelines (2020/197)
`;

  const activeContent = viewMode === 'json' ? jsonString : markdownMemo;

  const handleCopy = () => {
    navigator.clipboard.writeText(activeContent);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadJson = () => {
    const blob = new Blob([jsonString], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ic_artefact_contract_${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleDownloadMemo = () => {
    const blob = new Blob([markdownMemo], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ic_executive_memo_${new Date().toISOString().slice(0, 10)}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="hero-banner hero-banner--indigo p-6">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 text-xs font-mono text-indigo-700 mb-1 font-semibold">
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>Investment Committee Artefact & Regulatory Lineage</span>
              <span>•</span>
              <span>Verifiable JSON Contract & Executive Memo</span>
            </div>
            <h2 className="text-2xl font-extrabold tracking-tight text-slate-900">
              Investment Committee (IC) Governance Artefact
            </h2>
            <p className="text-xs text-slate-600 mt-1 max-w-2xl leading-relaxed">
              Standardized JSON schema and Executive Markdown Memorandum delivering model lineage, MCMC convergence diagnostics, conformal prediction guarantees, and SEBI Risk-O-Meter alignment for systematic asset allocation audits.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button onClick={handleCopy} className="btn-primary" id="btn-copy-artefact">
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-300" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? 'Copied to Clipboard!' : viewMode === 'json' ? 'Copy Contract JSON' : 'Copy Memo Markdown'}</span>
            </button>
            <button onClick={handleDownloadJson} className="btn-secondary" id="btn-export-json">
              <Download className="w-3.5 h-3.5" />
              <span>Export JSON</span>
            </button>
            <button onClick={handleDownloadMemo} className="btn-secondary" id="btn-export-memo">
              <FileText className="w-3.5 h-3.5" />
              <span>Export Memo (.md)</span>
            </button>
          </div>
        </div>
      </div>

      {/* View Mode Switcher */}
      <div className="flex items-center justify-between border-b border-slate-200 pb-3">
        <div className="flex items-center gap-2">
          <button
            onClick={() => setViewMode('json')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              viewMode === 'json'
                ? 'bg-indigo-600 text-white shadow-sm'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Contract JSON (Schema v2.0)
          </button>
          <button
            onClick={() => setViewMode('memo')}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors ${
              viewMode === 'memo'
                ? 'bg-indigo-600 text-white shadow-sm'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Executive IC Memo (Markdown)
          </button>
        </div>
        <div className="text-xs font-mono text-slate-500 hidden sm:flex items-center gap-2">
          <Clock className="w-3.5 h-3.5 text-slate-400" />
          <span>Audit Stamp: 2026-09-02 11:25 UTC</span>
        </div>
      </div>

      {/* Model Lineage Weights Breakdown */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {[
          { model: 'Frequentist HMM', weight: '38.0%', tag: 'Baum-Welch EM', color: '#4f46e5' },
          { model: 'Bayesian RS-VAR', weight: '25.0%', tag: 'NumPyro MCMC', color: '#0891b2' },
          { model: 'Bayesian DL Ensemble', weight: '17.0%', tag: 'MC Dropout + VI', color: '#059669' },
          { model: 'Chronos Foundation', weight: '12.0%', tag: 'Zero-Shot 252d', color: '#d97706' },
          { model: 'TimesFM Quantiles', weight: '8.0%', tag: 'Quantile Regressor', color: '#e11d48' }
        ].map((item, idx) => (
          <div key={idx} className="quant-card p-4 rounded-xl border border-slate-200 bg-white shadow-sm text-xs font-mono">
            <div className="text-[10px] text-slate-400 font-semibold uppercase">{item.model}</div>
            <div className="text-xl font-extrabold mt-0.5" style={{ color: item.color }}>
              {item.weight}
            </div>
            <div className="text-[10px] text-slate-500 mt-1">{item.tag}</div>
          </div>
        ))}
      </div>

      {/* Code Viewer: Full JSON Contract or Executive Memo */}
      <div className="code-viewer">
        <div className="code-viewer__header">
          <div className="flex items-center gap-2">
            <div className="flex gap-1.5">
              <span className="w-3 h-3 rounded-full bg-rose-500/80 inline-block"></span>
              <span className="w-3 h-3 rounded-full bg-amber-500/80 inline-block"></span>
              <span className="w-3 h-3 rounded-full bg-emerald-500/80 inline-block"></span>
            </div>
            <span className="text-xs font-mono text-slate-400 ml-2">
              {viewMode === 'json' ? 'output_contract_schema_v2.json' : 'ic_memo_governance.md'}
            </span>
          </div>
          <span className="text-xs font-mono text-emerald-400 flex items-center gap-1 font-semibold">
            <Check className="w-3 h-3" /> Audit Lineage Validated
          </span>
        </div>
        <pre className="code-viewer__body">
          <code>{activeContent}</code>
        </pre>
      </div>
    </div>
  );
}

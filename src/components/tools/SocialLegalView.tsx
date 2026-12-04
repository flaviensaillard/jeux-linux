import React, { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Flame,
  Gavel,
  Handshake,
  Scale,
  ShieldAlert,
  Swords,
  Users,
} from 'lucide-react';
import {
  resolveComplaint,
  resolveConflict,
  resolveLawsuit,
} from '../../engine/socialLegalSystem';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type { UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
}

export const SocialLegalView: React.FC<Props> = ({ state, onUpdateState }) => {
  const [tab, setTab] = useState<'all' | 'conflicts' | 'legal'>('all');

  const activeConflicts = (state.conflicts ?? []).filter((c) => !c.resolved);
  const unresolvedComplaints = (state.complaints ?? []).filter((c) => !c.resolved);
  const activeLawsuits = (state.lawsuits ?? []).filter((l) => l.status === 'active');

  const hasHostessOrSec = state.girls.some(
    (g) =>
      g.stage === 'club' &&
      !g.leave.onLeave &&
      (g.backOfficeRole === 'hostess' || g.backOfficeRole === 'secretary'),
  );

  const findGirl = (id?: string) => state.girls.find((g) => g.id === id);

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      {/* Header */}
      <div className="rounded-2xl border border-amber-500/30 bg-slate-900/90 p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-extrabold text-white flex items-center gap-2">
              <Scale className="h-5 w-5 text-amber-400" />
              Conflits entre Filles, Plaintes Clients & Risques Juridiques
            </h2>
            <p className="text-xs text-slate-300 mt-0.5">
              Désamorce les rivalités (qui bloquent les scènes de groupe et créent des incidents en loge),
              calme les plaintes clients et règle les poursuites avant leur échéance.
            </p>
          </div>
          <div className="flex gap-2 text-xs">
            {(
              [
                ['all', 'Vue globale'],
                ['conflicts', `Conflits (${activeConflicts.length})`],
                ['legal', `Litiges (${unresolvedComplaints.length + activeLawsuits.length})`],
              ] as const
            ).map(([k, lbl]) => (
              <button
                key={k}
                onClick={() => setTab(k)}
                className={`rounded-lg px-3 py-1.5 font-bold ${
                  tab === k ? 'bg-amber-400 text-slate-950' : 'bg-white/5 text-slate-300 hover:bg-white/10'
                }`}
              >
                {lbl}
              </button>
            ))}
          </div>
        </div>

        {/* KPI */}
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4 text-xs">
          <div className="rounded-xl border border-red-500/30 bg-red-500/10 px-3.5 py-2.5">
            <div className="text-red-200 font-bold flex items-center gap-1">
              <ShieldAlert className="h-3.5 w-3.5" /> Risque Juridique
            </div>
            <div className="text-xl font-extrabold text-white">{state.legalRisk ?? 0}%</div>
          </div>
          <div className="rounded-xl border border-orange-500/30 bg-orange-500/10 px-3.5 py-2.5">
            <div className="text-orange-200 font-bold flex items-center gap-1">
              <Swords className="h-3.5 w-3.5" /> Conflits actifs
            </div>
            <div className="text-xl font-extrabold text-white">{activeConflicts.length}</div>
          </div>
          <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 px-3.5 py-2.5">
            <div className="text-amber-200 font-bold flex items-center gap-1">
              <AlertTriangle className="h-3.5 w-3.5" /> Plaintes en attente
            </div>
            <div className="text-xl font-extrabold text-white">{unresolvedComplaints.length}</div>
          </div>
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3.5 py-2.5">
            <div className="text-rose-200 font-bold flex items-center gap-1">
              <Gavel className="h-3.5 w-3.5" /> Poursuites en cours
            </div>
            <div className="text-xl font-extrabold text-white">{activeLawsuits.length}</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Conflits entre Filles */}
        {(tab === 'all' || tab === 'conflicts') && (
          <div className={`${tab === 'all' ? 'lg:col-span-6' : 'lg:col-span-12'} space-y-4`}>
            <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3">
              <h3 className="text-sm font-bold text-orange-300 flex items-center gap-2">
                <Swords className="h-4 w-4" />
                Conflits Actifs ({activeConflicts.length})
              </h3>

              {activeConflicts.length === 0 ? (
                <div className="rounded-xl border border-dashed border-white/10 p-6 text-center text-xs text-slate-400">
                  <CheckCircle2 className="mx-auto mb-1.5 h-5 w-5 text-emerald-400" />
                  Aucune rivalité ouverte actuellement : l’ambiance en loge et à l’Académie est calme.
                </div>
              ) : (
                <div className="space-y-3">
                  {activeConflicts.map((c) => {
                    const gA = findGirl(c.girlAId);
                    const gB = findGirl(c.girlBId);
                    if (!gA || !gB) return null;
                    return (
                      <div
                        key={c.id}
                        className="rounded-xl border border-orange-500/30 bg-slate-950/75 p-3.5 space-y-3 text-xs"
                      >
                        <div className="flex items-center justify-between gap-3">
                          <div className="flex items-center gap-2">
                            <img
                              src={getPortraitForOpenness(gA, gA.stage === 'club' ? 'club' : 'academy')}
                              alt={gA.fullName}
                              className="h-14 w-11 rounded-lg object-cover object-top"
                            />
                            <Flame className="h-4 w-4 text-orange-400" />
                            <img
                              src={getPortraitForOpenness(gB, gB.stage === 'club' ? 'club' : 'academy')}
                              alt={gB.fullName}
                              className="h-14 w-11 rounded-lg object-cover object-top"
                            />
                            <div>
                              <div className="font-bold text-white">
                                {gA.firstName} vs {gB.firstName}
                              </div>
                              <div className="text-[11px] text-slate-400">{c.reason}</div>
                            </div>
                          </div>
                          <span className="rounded-full bg-orange-500/20 px-2.5 py-1 font-bold text-orange-200">
                            Gravité {c.severity}%
                          </span>
                        </div>

                        <div className="flex flex-wrap gap-2">
                          <button
                            disabled={state.money < 80}
                            onClick={() => onUpdateState((p) => resolveConflict(p, c.id, 'mediate'))}
                            className="flex items-center gap-1 rounded-lg bg-sky-500 px-3 py-1.5 font-bold text-slate-950 hover:bg-sky-400 disabled:opacity-40"
                          >
                            <Handshake className="h-3.5 w-3.5" /> Médiation bureau (80$)
                          </button>
                          <button
                            disabled={state.money < 220}
                            onClick={() => onUpdateState((p) => resolveConflict(p, c.id, 'gift'))}
                            className="rounded-lg bg-emerald-500 px-3 py-1.5 font-bold text-slate-950 hover:bg-emerald-400 disabled:opacity-40"
                          >
                            Prime / Cadeau (220$)
                          </button>
                          <button
                            onClick={() => onUpdateState((p) => resolveConflict(p, c.id, 'separate'))}
                            className="rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 font-semibold text-slate-200 hover:bg-white/10"
                          >
                            Séparer ({gB.firstName} 1j de repos)
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Affinités */}
            <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-2 text-xs">
              <h3 className="text-sm font-bold text-white flex items-center gap-2">
                <Users className="h-4 w-4 text-sky-400" />
                Relations marquantes dans l’équipe
              </h3>
              <div className="grid grid-cols-1 gap-1.5 sm:grid-cols-2">
                {state.girls
                  .filter((g) => Object.keys(g.relationships ?? {}).length > 0)
                  .slice(0, 8)
                  .map((g) => (
                    <div key={g.id} className="rounded-lg bg-slate-950/70 px-3 py-2">
                      <div className="font-bold text-white">{g.fullName}</div>
                      <div className="text-[11px] text-slate-400 mt-0.5">
                        {Object.entries(g.relationships)
                          .map(([oid, score]) => {
                            const o = findGirl(oid);
                            return `${o?.firstName ?? oid}: ${score >= 0 ? `+${score}` : score}`;
                          })
                          .join(' · ')}
                      </div>
                    </div>
                  ))}
                {state.girls.every((g) => Object.keys(g.relationships ?? {}).length === 0) && (
                  <p className="text-slate-400 col-span-2">
                    Les affinités et rivalités évolueront au fil des journées, des cabines et des discussions.
                  </p>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Plaintes & Poursuites */}
        {(tab === 'all' || tab === 'legal') && (
          <div className={`${tab === 'all' ? 'lg:col-span-6' : 'lg:col-span-12'} space-y-4`}>
            {/* Poursuites */}
            <div className="rounded-2xl border border-rose-500/30 bg-slate-900/90 p-4 space-y-3">
              <h3 className="text-sm font-bold text-rose-300 flex items-center gap-2">
                <Gavel className="h-4 w-4" />
                Poursuites Judiciaires ({activeLawsuits.length})
              </h3>
              {activeLawsuits.length === 0 ? (
                <div className="rounded-xl border border-dashed border-white/10 p-4 text-center text-xs text-slate-400">
                  Aucune poursuite judiciaire active contre votre établissement.
                </div>
              ) : (
                <div className="space-y-3 text-xs">
                  {activeLawsuits.map((l) => {
                    const daysLeft = Math.max(0, l.deadlineDay - state.day);
                    const reducedCost = Math.round(l.settlementCost * 0.25);
                    return (
                      <div
                        key={l.id}
                        className="rounded-xl border border-rose-500/40 bg-slate-950/80 p-3.5 space-y-2.5"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-extrabold text-white">{l.title}</span>
                          <span className="rounded-full bg-rose-500/25 px-2.5 py-0.5 font-bold text-rose-200">
                            Échéance : {daysLeft} jour(s)
                          </span>
                        </div>
                        <p className="text-slate-300">{l.description}</p>
                        <div className="flex flex-wrap gap-2">
                          <button
                            disabled={state.money < l.settlementCost}
                            onClick={() => onUpdateState((p) => resolveLawsuit(p, l.id, 'settle'))}
                            className="rounded-lg bg-emerald-500 px-3 py-1.5 font-bold text-slate-950 disabled:opacity-40"
                          >
                            Accord amiable ({l.settlementCost}$)
                          </button>
                          <button
                            disabled={state.influence < l.influenceNeeded || state.money < reducedCost}
                            onClick={() => onUpdateState((p) => resolveLawsuit(p, l.id, 'influence'))}
                            className="rounded-lg bg-amber-400 px-3 py-1.5 font-bold text-slate-950 disabled:opacity-40"
                          >
                            Avocats (Inf {l.influenceNeeded} + {reducedCost}$)
                          </button>
                          <button
                            disabled={state.connection < l.connectionNeeded}
                            onClick={() => onUpdateState((p) => resolveLawsuit(p, l.id, 'crime'))}
                            className="rounded-lg bg-purple-500 px-3 py-1.5 font-bold text-white disabled:opacity-40"
                          >
                            Pression Crime (Con {l.connectionNeeded}, 0$)
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Plaintes clients */}
            <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-amber-300 flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4" />
                  Plaintes Clients ({unresolvedComplaints.length})
                </h3>
                {hasHostessOrSec && (
                  <span className="rounded bg-emerald-500/20 px-2 py-0.5 text-[10px] font-bold text-emerald-300">
                    Bonus Secrétaire / Hôtesse actif
                  </span>
                )}
              </div>

              {unresolvedComplaints.length === 0 ? (
                <div className="rounded-xl border border-dashed border-white/10 p-4 text-center text-xs text-slate-400">
                  Aucune plainte client non traitée.
                </div>
              ) : (
                <div className="space-y-2.5 text-xs">
                  {unresolvedComplaints.map((cmp) => {
                    const girl = findGirl(cmp.girlId);
                    const baseCost =
                      cmp.severity === 'critical' ? 350 : cmp.severity === 'major' ? 200 : 110;
                    const refundCost = hasHostessOrSec ? Math.round(baseCost * 0.6) : baseCost;
                    return (
                      <div
                        key={cmp.id}
                        className="rounded-xl border border-white/10 bg-slate-950/75 p-3 space-y-2"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-bold text-white">
                            {cmp.clientName} {girl ? `· (${girl.firstName})` : ''}
                          </span>
                          <span
                            className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                              cmp.severity === 'critical'
                                ? 'bg-red-500/25 text-red-200'
                                : cmp.severity === 'major'
                                  ? 'bg-orange-500/25 text-orange-200'
                                  : 'bg-amber-500/25 text-amber-200'
                            }`}
                          >
                            {cmp.severity.toUpperCase()} · J{cmp.day}
                          </span>
                        </div>
                        <p className="text-slate-300">{cmp.reason}</p>
                        <div className="flex flex-wrap gap-2">
                          <button
                            disabled={state.money < refundCost}
                            onClick={() => onUpdateState((p) => resolveComplaint(p, cmp.id, 'refund'))}
                            className="rounded-lg bg-emerald-500 px-3 py-1 font-bold text-slate-950 disabled:opacity-40"
                          >
                            Dédommager ({refundCost}$)
                          </button>
                          {hasHostessOrSec && (
                            <button
                              onClick={() => onUpdateState((p) => resolveComplaint(p, cmp.id, 'hostess'))}
                              className="rounded-lg bg-sky-500 px-3 py-1 font-bold text-slate-950"
                            >
                              Gérer via Hôtesse / Secrétaire (0$)
                            </button>
                          )}
                          <button
                            onClick={() => onUpdateState((p) => resolveComplaint(p, cmp.id, 'dismiss'))}
                            className="rounded-lg border border-white/15 bg-white/5 px-3 py-1 text-slate-300 hover:bg-white/10"
                          >
                            Classer sans suite
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

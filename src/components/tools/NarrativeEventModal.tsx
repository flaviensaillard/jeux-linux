import React from 'react';
import { CheckCircle2, Sparkles, TrendingUp, X } from 'lucide-react';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type { DailyNightSummary, NarrativeEvent, UnifiedGameState } from '../../types/game';

interface EventProps {
  state: UnifiedGameState;
  event: NarrativeEvent;
  onChoose: (choiceId: string) => void;
}

export const NarrativeEventModal: React.FC<EventProps> = ({ state, event, onChoose }) => {
  const involvedGirls = state.girls.filter((g) => event.involvedGirlIds.includes(g.id));

  const categoryBadge =
    event.category === 'double_life'
      ? 'Double Vie Élève'
      : event.category === 'mother_daughter'
        ? 'Synergie Mère / PTA'
        : event.category === 'inspection'
          ? 'Contrôle Officiel'
          : 'Gala & Synergie';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm">
      <div className="w-full max-w-2xl overflow-hidden rounded-3xl border border-fuchsia-500/40 bg-slate-950 shadow-2xl shadow-fuchsia-500/20">
        <div className="border-b border-white/10 bg-gradient-to-r from-fuchsia-950/60 via-slate-900 to-amber-950/40 px-6 py-4">
          <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-fuchsia-300">
            <Sparkles className="h-4 w-4" />
            <span>{categoryBadge}</span>
          </div>
          <h2 className="mt-1 text-xl font-black text-white">{event.title}</h2>
        </div>

        <div className="space-y-4 p-6">
          {involvedGirls.length > 0 && (
            <div className="flex flex-wrap gap-3">
              {involvedGirls.map((g) => (
                <div
                  key={g.id}
                  className="flex items-center gap-2.5 rounded-xl border border-white/10 bg-slate-900 px-3 py-2"
                >
                  <img
                    src={getPortraitForOpenness(g, g.stage === 'club' ? 'club' : 'academy')}
                    alt={g.fullName}
                    className="h-12 w-12 rounded-lg object-cover object-top"
                  />
                  <div className="text-xs">
                    <div className="font-bold text-white">{g.fullName}</div>
                    <div className="text-slate-400">
                      {g.stage} · Corrup {g.academy.corruption}% · Ouv {g.club.openness}%
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          <p className="rounded-2xl border border-white/10 bg-slate-900/70 p-4 text-sm leading-relaxed text-slate-200">
            {event.description}
          </p>

          <div className="space-y-2.5">
            {event.choices.map((c) => {
              const cantAfford = c.costMoney !== undefined && state.money < c.costMoney;
              const lowInfluence = c.minInfluence !== undefined && state.influence < c.minInfluence;
              const disabled = cantAfford || lowInfluence;

              return (
                <button
                  key={c.id}
                  disabled={disabled}
                  onClick={() => onChoose(c.id)}
                  className="w-full rounded-2xl border border-white/15 bg-slate-900 p-3.5 text-left transition hover:border-fuchsia-400/50 hover:bg-slate-800/80 disabled:cursor-not-allowed disabled:opacity-45"
                >
                  <div className="text-sm font-bold text-white">{c.label}</div>
                  <div className="mt-0.5 text-xs text-slate-400">{c.description}</div>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

interface SummaryProps {
  summary: DailyNightSummary;
  onClose: () => void;
}

export const NightSummaryModal: React.FC<SummaryProps> = ({ summary, onClose }) => {
  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">
      <div className="w-full max-w-xl rounded-3xl border border-emerald-500/35 bg-slate-950 p-6 shadow-2xl">
        <div className="flex items-center justify-between border-b border-white/10 pb-3">
          <div className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5 text-emerald-400" />
            <h2 className="text-lg font-black text-white">
              Bilan de fin du Jour {summary.day}
            </h2>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg bg-white/10 p-1.5 text-slate-300 hover:bg-white/20"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="mt-4 grid grid-cols-2 gap-2.5 text-xs">
          <div className="rounded-xl bg-slate-900 p-3">
            <div className="text-slate-400">Scolarité Académie</div>
            <div className="text-base font-bold text-rose-300">+{summary.academyIncome}$</div>
          </div>
          <div className="rounded-xl bg-slate-900 p-3">
            <div className="text-slate-400">Sponsors & Investissements</div>
            <div className="text-base font-bold text-sky-300">
              +{summary.sponsorIncome + summary.investmentIncome}$
            </div>
          </div>
          <div className="rounded-xl bg-slate-900 p-3">
            <div className="text-slate-400">Bonus Back-Office</div>
            <div className="text-base font-bold text-amber-300">+{summary.backOfficeBonus}$</div>
          </div>
          <div className="rounded-xl bg-slate-900 p-3">
            <div className="text-slate-400">Frais & Santé/Nurserie</div>
            <div className="text-base font-bold text-rose-400">
              -{summary.expenses + summary.healthCost}$
            </div>
          </div>
        </div>

        <div className="mt-3 flex items-center justify-between rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-2.5 text-sm">
          <span className="font-semibold text-emerald-200">Résultat net du matin :</span>
          <span className="text-lg font-black text-emerald-300">
            {summary.netMoney >= 0 ? '+' : ''}
            {summary.netMoney}$
          </span>
        </div>

        <div className="mt-3 flex flex-wrap gap-2 text-[11px] text-slate-300">
          <span className="rounded-full bg-white/5 px-2.5 py-1">
            Grossesses actives : {summary.activePregnancies}
          </span>
          <span className="rounded-full bg-white/5 px-2.5 py-1">
            Conflits ouverts : {summary.activeConflicts}
          </span>
          <span className="rounded-full bg-white/5 px-2.5 py-1">
            Procès actifs : {summary.activeLawsuits}
          </span>
        </div>

        {summary.notices.length > 0 && (
          <div className="mt-3 max-h-36 space-y-1.5 overflow-y-auto rounded-xl border border-white/10 bg-slate-900/70 p-3 text-xs text-slate-300">
            {summary.notices.map((n, i) => (
              <div key={i} className="flex items-start gap-1.5">
                <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-sky-400" />
                <span>{n}</span>
              </div>
            ))}
          </div>
        )}

        <button
          onClick={onClose}
          className="mt-4 w-full rounded-xl bg-emerald-500 py-2.5 text-sm font-bold text-slate-950 hover:bg-emerald-400"
        >
          Commencer la nouvelle journée
        </button>
      </div>
    </div>
  );
};

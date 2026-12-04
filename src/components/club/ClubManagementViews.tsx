import React from 'react';
import { CheckCircle2, Coins, Gavel, Shield, Shirt, TrendingUp, Wrench } from 'lucide-react';
import {
  CLUB_COSTUMES,
  CLUB_IMPROVEMENTS,
  CLUB_POLICIES,
  CRIME_SERVICES,
  INVESTMENTS,
} from '../../data/clubCatalog';
import type { GameMode, UnifiedGameState } from '../../types/game';

interface Props {
  section: 'policies' | 'improvements' | 'crime' | 'wardrobe';
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

export const ClubManagementViews: React.FC<Props> = ({
  section,
  state,
  onUpdateState,
  onNavigate,
}) => {
  const clubGirls = state.girls.filter((g) => g.stage === 'club');

  const buyPolicy = (policyId: string) => {
    const p = CLUB_POLICIES.find((x) => x.id === policyId);
    if (!p || state.unlockedPolicyIds.includes(p.id)) return;
    if (
      state.money < p.priceMoney ||
      state.reputation < p.priceReputation ||
      state.influence < p.priceInfluence ||
      state.connection < p.priceConnection
    )
      return;

    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - p.priceMoney,
      reputation: prev.reputation - p.priceReputation,
      influence: prev.influence - p.priceInfluence,
      connection: prev.connection - p.priceConnection,
      unlockedPolicyIds: [...prev.unlockedPolicyIds, p.id],
    }));
  };

  const upgradeImprovement = (impId: string) => {
    const imp = CLUB_IMPROVEMENTS.find((x) => x.id === impId);
    if (!imp) return;
    const cur = state.improvementLevels[impId] ?? 0;
    if (cur >= imp.maxLevel) return;
    const costM = imp.priceMoney[cur] ?? 0;
    const costI = imp.priceInfluence[cur] ?? 0;
    const costC = imp.priceConnection[cur] ?? 0;
    if (state.money < costM || state.influence < costI || state.connection < costC) return;

    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - costM,
      influence: prev.influence - costI,
      connection: prev.connection - costC,
      improvementLevels: { ...prev.improvementLevels, [impId]: cur + 1 },
    }));
  };

  const toggleCrimeService = (srvId: string) => {
    const srv = CRIME_SERVICES.find((x) => x.id === srvId);
    if (!srv) return;
    const isUnlocked = state.unlockedCrimeServiceIds.includes(srvId);
    if (!isUnlocked) {
      if (state.money < srv.unlockMoney || state.connection < srv.unlockConnection) return;
      onUpdateState((prev) => ({
        ...prev,
        money: prev.money - srv.unlockMoney,
        connection: prev.connection - srv.unlockConnection,
        unlockedCrimeServiceIds: [...prev.unlockedCrimeServiceIds, srvId],
        subscribedCrimeServiceIds: [...prev.subscribedCrimeServiceIds, srvId],
      }));
      return;
    }
    const isSub = state.subscribedCrimeServiceIds.includes(srvId);
    onUpdateState((prev) => ({
      ...prev,
      subscribedCrimeServiceIds: isSub
        ? prev.subscribedCrimeServiceIds.filter((id) => id !== srvId)
        : [...prev.subscribedCrimeServiceIds, srvId],
    }));
  };

  const brokerTrade = (dir: 'money_to_con' | 'rep_to_inf') => {
    if (dir === 'money_to_con' && state.money >= 1000) {
      onUpdateState((prev) => ({ ...prev, money: prev.money - 1000, connection: prev.connection + 2 }));
    } else if (dir === 'rep_to_inf' && state.reputation >= 5) {
      onUpdateState((prev) => ({ ...prev, reputation: prev.reputation - 5, influence: prev.influence + 3 }));
    }
  };

  const buyInvestment = (invId: string) => {
    const inv = INVESTMENTS.find((x) => x.id === invId);
    if (!inv || state.activeInvestmentIds.includes(invId)) return;
    if (state.money < inv.costMoney || state.connection < inv.costConnection) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - inv.costMoney,
      connection: prev.connection - inv.costConnection,
      academyPrestige: prev.academyPrestige + inv.academyPrestigeBoost,
      activeInvestmentIds: [...prev.activeInvestmentIds, invId],
    }));
  };

  const buyCostume = (costumeId: string) => {
    const c = CLUB_COSTUMES.find((x) => x.id === costumeId);
    if (!c || state.ownedCostumeIds.includes(c.id)) return;
    const discount = state.activeSponsorIds.includes('sp_boutique') ? 0.75 : 1;
    const price = Math.round(c.basePrice * discount);
    if (state.money < price) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - price,
      ownedCostumeIds: [...prev.ownedCostumeIds, c.id],
    }));
  };

  const equipCostume = (girlId: string, costumeId: string | null) => {
    onUpdateState((prev) => ({
      ...prev,
      girls: prev.girls.map((g) => (g.id === girlId ? { ...g, equippedCostumeId: costumeId } : g)),
    }));
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/10 bg-slate-900/90 p-4">
        <div className="flex items-center gap-2.5">
          {section === 'policies' && <Gavel className="h-5 w-5 text-purple-400" />}
          {section === 'improvements' && <Wrench className="h-5 w-5 text-emerald-400" />}
          {section === 'crime' && <Shield className="h-5 w-5 text-red-400" />}
          {section === 'wardrobe' && <Shirt className="h-5 w-5 text-pink-400" />}
          <h2 className="text-xl font-extrabold text-white">
            {section === 'policies'
              ? 'Politiques du Venus’s Club (26)'
              : section === 'improvements'
                ? 'Travaux & Améliorations du Club'
                : section === 'crime'
                  ? 'Bureau Crime, Power Broker & Investissements'
                  : 'Garde-robe & Costumes'}
          </h2>
        </div>
        <button
          onClick={() => onNavigate('club_hub')}
          className="rounded-xl border border-white/15 bg-white/5 px-4 py-2 text-xs font-bold text-slate-200 hover:bg-white/10"
        >
          Retour Hub
        </button>
      </div>

      {section === 'policies' && (
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
          {CLUB_POLICIES.map((p) => {
            const owned = state.unlockedPolicyIds.includes(p.id);
            const canBuy = !owned && state.money >= p.priceMoney;
            return (
              <div
                key={p.id}
                className={`flex items-center justify-between gap-3 rounded-xl border p-3.5 ${
                  owned ? 'border-purple-400/40 bg-purple-500/10' : 'border-white/10 bg-slate-900/90'
                }`}
              >
                <div>
                  <div className="text-sm font-bold text-white">{p.name}</div>
                  <p className="text-xs text-slate-400">{p.description}</p>
                  <div className="mt-1 text-[11px] text-fuchsia-300">
                    Ouverture min : {p.minOpenness}% · Catégorie : {p.category}
                  </div>
                </div>
                {owned ? (
                  <span className="flex items-center gap-1 text-xs font-bold text-emerald-400">
                    <CheckCircle2 className="h-4 w-4" />
                    Active
                  </span>
                ) : (
                  <button
                    disabled={!canBuy}
                    onClick={() => buyPolicy(p.id)}
                    className="shrink-0 rounded-lg bg-purple-500 px-3 py-1.5 text-xs font-bold text-white disabled:opacity-40"
                  >
                    {p.priceMoney} $
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}

      {section === 'improvements' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {CLUB_IMPROVEMENTS.map((imp) => {
            const cur = state.improvementLevels[imp.id] ?? 0;
            const maxed = cur >= imp.maxLevel;
            const mCost = imp.priceMoney[cur] ?? 0;
            const iCost = imp.priceInfluence[cur] ?? 0;
            const cCost = imp.priceConnection[cur] ?? 0;
            const canBuy = !maxed && state.money >= mCost && state.influence >= iCost && state.connection >= cCost;
            return (
              <div key={imp.id} className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-2.5">
                <div className="flex items-center justify-between">
                  <h3 className="text-base font-bold text-white">{imp.name}</h3>
                  <span className="rounded-full bg-emerald-500/20 px-2.5 py-0.5 text-xs font-bold text-emerald-300">
                    Niv {cur}/{imp.maxLevel}
                  </span>
                </div>
                <p className="text-xs text-slate-300">{imp.description}</p>
                <div className="text-[11px] text-amber-300">{imp.effectPerLevel}</div>
                {!maxed && (
                  <div className="flex items-center justify-between border-t border-white/10 pt-2.5 text-xs">
                    <span className="text-slate-300">
                      Prochain : <strong>{imp.subNames[cur]}</strong>
                    </span>
                    <button
                      disabled={!canBuy}
                      onClick={() => upgradeImprovement(imp.id)}
                      className="rounded-lg bg-emerald-500 px-3 py-1.5 font-bold text-slate-950 disabled:opacity-40"
                    >
                      {mCost}${iCost ? ` · ${iCost} Inf` : ''}{cCost ? ` · ${cCost} Con` : ''}
                    </button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {section === 'crime' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <div className="rounded-2xl border border-red-500/30 bg-slate-900/90 p-4 space-y-3">
              <h3 className="text-sm font-bold uppercase tracking-wider text-red-300">
                Power Broker (Échanges d’Influence & Connexions)
              </h3>
              <div className="flex flex-wrap gap-3">
                <button
                  disabled={state.money < 1000}
                  onClick={() => brokerTrade('money_to_con')}
                  className="rounded-xl bg-red-500/20 border border-red-500/40 px-4 py-2 text-xs font-bold text-red-200 hover:bg-red-500/30 disabled:opacity-40"
                >
                  1 000 $ → +2 Connexions
                </button>
                <button
                  disabled={state.reputation < 5}
                  onClick={() => brokerTrade('rep_to_inf')}
                  className="rounded-xl bg-amber-500/20 border border-amber-500/40 px-4 py-2 text-xs font-bold text-amber-200 hover:bg-amber-500/30 disabled:opacity-40"
                >
                  5 Réputation → +3 Influence
                </button>
              </div>
            </div>

            <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/90 p-4 space-y-3">
              <h3 className="text-sm font-bold uppercase tracking-wider text-emerald-300 flex items-center gap-2">
                <TrendingUp className="h-4 w-4" />
                Investissements (Revenus quotidiens + Prestige Académie)
              </h3>
              <div className="space-y-2">
                {INVESTMENTS.map((inv) => {
                  const owned = state.activeInvestmentIds.includes(inv.id);
                  const canBuy = !owned && state.money >= inv.costMoney && state.connection >= inv.costConnection;
                  return (
                    <div key={inv.id} className="flex items-center justify-between rounded-xl bg-white/5 px-3 py-2 text-xs">
                      <div>
                        <div className="font-bold text-white">{inv.name}</div>
                        <div className="text-slate-400">
                          +{inv.dailyMoneyReturn}$/jour · +{inv.dailyInfluenceReturn} Inf/jour · +{inv.academyPrestigeBoost} Prestige
                        </div>
                      </div>
                      {owned ? (
                        <span className="font-bold text-emerald-400">Actif</span>
                      ) : (
                        <button
                          disabled={!canBuy}
                          onClick={() => buyInvestment(inv.id)}
                          className="rounded-lg bg-emerald-500 px-3 py-1.5 font-bold text-slate-950 disabled:opacity-40"
                        >
                          {inv.costMoney}$ · {inv.costConnection} Con
                        </button>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
            {CRIME_SERVICES.map((srv) => {
              const unlocked = state.unlockedCrimeServiceIds.includes(srv.id);
              const sub = state.subscribedCrimeServiceIds.includes(srv.id);
              const canUnlock = state.money >= srv.unlockMoney && state.connection >= srv.unlockConnection;
              return (
                <div
                  key={srv.id}
                  className={`rounded-2xl border p-4 space-y-2 ${
                    sub ? 'border-red-400/50 bg-red-500/10' : 'border-white/10 bg-slate-900/90'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold text-white">{srv.name}</span>
                    {sub && <span className="text-[10px] font-bold text-emerald-300">ABONNÉ</span>}
                  </div>
                  <p className="text-xs text-slate-300">{srv.description}</p>
                  <div className="flex items-center justify-between pt-2 text-xs">
                    <span className="text-slate-400">Entretien : {srv.dailyFee}$/j</span>
                    <button
                      disabled={!unlocked && !canUnlock}
                      onClick={() => toggleCrimeService(srv.id)}
                      className={`rounded-lg px-3 py-1.5 font-bold ${
                        unlocked
                          ? sub
                            ? 'bg-white/10 text-white'
                            : 'bg-emerald-500 text-slate-950'
                          : 'bg-red-500 text-white disabled:opacity-40'
                      }`}
                    >
                      {unlocked
                        ? sub
                          ? 'Suspendre'
                          : 'Activer'
                        : `Débloquer (${srv.unlockMoney}$ · ${srv.unlockConnection} Con)`}
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {section === 'wardrobe' && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
            {CLUB_COSTUMES.map((c) => {
              const owned = state.ownedCostumeIds.includes(c.id);
              const discount = state.activeSponsorIds.includes('sp_boutique') ? 0.75 : 1;
              const price = Math.round(c.basePrice * discount);
              return (
                <div key={c.id} className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <h3 className="font-bold text-white">{c.name}</h3>
                    {owned && <span className="text-xs font-bold text-emerald-400">Possédé</span>}
                  </div>
                  <p className="text-xs text-slate-300">{c.description}</p>
                  {!owned && (
                    <button
                      disabled={state.money < price}
                      onClick={() => buyCostume(c.id)}
                      className="mt-2 flex items-center gap-1 rounded-lg bg-pink-500 px-3 py-1.5 text-xs font-bold text-white disabled:opacity-40"
                    >
                      <Coins className="h-3.5 w-3.5" />
                      Acheter ({price} $)
                    </button>
                  )}
                </div>
              );
            })}
          </div>

          <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4">
            <h3 className="text-sm font-bold text-white mb-3">Équiper vos filles</h3>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {clubGirls.map((g) => (
                <div key={g.id} className="flex items-center justify-between rounded-xl bg-white/5 p-3 text-xs">
                  <span className="font-bold text-white">{g.fullName}</span>
                  <select
                    value={g.equippedCostumeId ?? ''}
                    onChange={(e) => equipCostume(g.id, e.target.value || null)}
                    className="rounded-lg border border-white/15 bg-slate-950 px-2.5 py-1.5 text-xs text-white"
                  >
                    <option value="">Tenue standard</option>
                    {CLUB_COSTUMES.filter((c) => state.ownedCostumeIds.includes(c.id)).map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

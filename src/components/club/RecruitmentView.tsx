import React, { useState } from 'react';
import { Award, Dices, Eye, HelpCircle, Sparkles, UserPlus } from 'lucide-react';
import { computeClubRecruitmentCost, getPortraitForOpenness } from '../../engine/statBridge';
import type { GameMode, UnifiedGameState, UnifiedGirl } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

type RecTab = 'alumni' | 'standard' | 'scrambled' | 'lottery';

export const RecruitmentView: React.FC<Props> = ({ state, onUpdateState, onNavigate }) => {
  const [tab, setTab] = useState<RecTab>('alumni');
  const [msg, setMsg] = useState<string>(
    'Recrute les diplômées de Corrupted Academy (-50% à -100% !) ou engage de nouveaux talents.',
  );

  const alumniList = state.girls.filter((g) => g.stage === 'alumni');
  const poolList = state.girls.filter((g) => g.stage === 'street');

  const handleRecruit = (girl: UnifiedGirl) => {
    const cost = computeClubRecruitmentCost(girl);
    if (
      state.money < cost.money ||
      state.reputation < cost.reputation ||
      state.influence < cost.influence ||
      state.connection < cost.connection
    ) {
      setMsg(
        `Ressources insuffisantes pour ${girl.fullName} (requis : ${cost.money}$, Rep ${cost.reputation}, Inf ${cost.influence}, Con ${cost.connection}).`,
      );
      return;
    }

    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - cost.money,
      reputation: prev.reputation - cost.reputation,
      influence: prev.influence - cost.influence,
      connection: prev.connection - cost.connection,
      girls: prev.girls.map((g) =>
        g.id === girl.id ? { ...g, stage: 'club', revealedInScrambled: true } : g,
      ),
      notifications: [
          {
            id: `rec-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'synergy' as const,
            message: `${girl.fullName} a rejoint le Venus's Club${
              girl.stage === 'alumni' ? ' via la Passerelle Diplômée !' : ' !'
            }`,
          },
        ...prev.notifications,
      ].slice(0, 40),
    }));
    setMsg(`${girl.fullName} fait maintenant partie de votre équipe au Venus's Club !`);
  };

  const handleRevealScrambled = (girlId: string) => {
    if (state.money < 150) {
      setMsg('Il faut 150 $ pour lever le voile sur un dossier mystère.');
      return;
    }
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - 150,
      girls: prev.girls.map((g) => (g.id === girlId ? { ...g, revealedInScrambled: true } : g)),
    }));
    setMsg('Profil révélé !');
  };

  const handlePlayLottery = () => {
    const ticket = 800;
    if (state.money < ticket) {
      setMsg('Il faut 800 $ pour lancer la Loterie du Club.');
      return;
    }
    const candidates = poolList.filter((g) => g.inLottery || !g.revealedInScrambled);
    if (candidates.length === 0) {
      onUpdateState((prev) => ({
        ...prev,
        money: prev.money - ticket + 400,
        assistantPoints: prev.assistantPoints + 25,
      }));
      setMsg('Vivier Loterie épuisé : vous gagnez +25 Points d’Assistante et 400 $ de bonus !');
      return;
    }
    const winner = candidates[Math.floor(Math.random() * candidates.length)];
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - ticket,
      girls: prev.girls.map((g) =>
        g.id === winner.id ? { ...g, stage: 'club', revealedInScrambled: true } : g,
      ),
      notifications: [
          {
            id: `lot-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'success' as const,
            message: `Loterie : ${winner.fullName} a été tirée au sort et rejoint le Club !`,
          },
        ...prev.notifications,
      ].slice(0, 40),
    }));
    setMsg(`Jackpot ! ${winner.fullName} rejoint immédiatement le Venus’s Club !`);
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-white/10 bg-slate-900/90 p-4">
        <div>
          <h2 className="text-xl font-extrabold text-white">Centre de Recrutement du Club</h2>
          <p className="text-xs text-slate-300">{msg}</p>
        </div>
        <button
          onClick={() => onNavigate('club_hub')}
          className="rounded-xl border border-white/15 bg-white/5 px-4 py-2 text-xs font-bold text-slate-200 hover:bg-white/10"
        >
          Retour Hub
        </button>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          { id: 'alumni', label: `Diplômées Académie (${alumniList.length})`, icon: Award },
          { id: 'standard', label: `Catalogue Classique (${poolList.length})`, icon: UserPlus },
          { id: 'scrambled', label: 'Recrutement Mystère', icon: HelpCircle },
          { id: 'lottery', label: 'Loterie du Syndicat (800 $)', icon: Dices },
        ].map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id as RecTab)}
              className={`flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold ${
                tab === t.id
                  ? 'bg-rose-500 text-white'
                  : 'border border-white/10 bg-slate-900 text-slate-300 hover:bg-slate-800'
              }`}
            >
              <Icon className="h-4 w-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {tab === 'lottery' ? (
        <div className="mx-auto max-w-xl rounded-2xl border border-amber-400/30 bg-slate-900/90 p-8 text-center space-y-4">
          <Dices className="mx-auto h-14 w-14 text-amber-400" />
          <h3 className="text-xl font-extrabold text-white">Loterie Spéciale du Club</h3>
          <p className="text-xs text-slate-300">
            Tente ta chance pour 800 $ : recrute immédiatement une fille du vivier (dont les
            rencontres de rue ou talents cachés) quel que soit son tarif habituel !
          </p>
          <button
            onClick={handlePlayLottery}
            className="rounded-xl bg-gradient-to-r from-amber-400 to-rose-500 px-6 py-3 text-sm font-extrabold text-slate-950 hover:brightness-110"
          >
            Tirer un ticket (800 $)
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {(tab === 'alumni' ? alumniList : poolList).map((g) => {
            const isHidden = tab === 'scrambled' && !g.revealedInScrambled;
            const cost = computeClubRecruitmentCost(g);
            return (
              <div
                key={g.id}
                className="flex flex-col justify-between rounded-2xl border border-white/10 bg-slate-900/90 p-4"
              >
                <div className="flex gap-3.5">
                  <img
                    src={getPortraitForOpenness(g, g.stage === 'alumni' ? 'academy' : 'club')}
                    alt={isHidden ? 'Mystère' : g.fullName}
                    className={`h-40 w-28 shrink-0 rounded-xl border border-white/10 object-cover object-top ${
                      isHidden ? 'blur-md brightness-50' : ''
                    }`}
                  />
                  <div className="flex-1 space-y-1.5 text-xs">
                    <div className="flex items-start justify-between gap-2">
                      <h3 className="text-base font-bold text-white">
                        {isHidden ? 'Profil Confidentiel ???' : g.fullName}
                      </h3>
                      {g.stage === 'alumni' && (
                        <span className="rounded-full bg-amber-400/20 px-2 py-0.5 text-[10px] font-bold text-amber-300">
                          Diplômée
                        </span>
                      )}
                    </div>

                    <div className="text-[11px] text-slate-400">
                      {g.physical.age} ans · {g.physical.hairColor} · Poitrine {g.physical.bustType}
                    </div>
                    <p className="text-[11px] text-slate-300 line-clamp-3">
                      {isHidden ? 'Révèle ce dossier pour découvrir sa bio et ses compétences.' : g.bio}
                    </p>

                    {!isHidden && (
                      <div className="grid grid-cols-2 gap-1 pt-1 text-[11px]">
                        <div className="rounded bg-fuchsia-500/15 px-2 py-0.5 text-fuchsia-200">
                          Ouverture: {g.club.openness}%
                        </div>
                        <div className="rounded bg-white/5 px-2 py-0.5">
                          Spé: {g.club.specialty}
                        </div>
                        <div className="rounded bg-white/5 px-2 py-0.5">Danse: {g.club.dancing}</div>
                        <div className="rounded bg-white/5 px-2 py-0.5">Oral: {g.club.oral}</div>
                      </div>
                    )}
                  </div>
                </div>

                <div className="mt-4 flex items-center justify-between border-t border-white/10 pt-3 text-xs">
                  {isHidden ? (
                    <>
                      <span className="text-slate-400">Dossier chiffré</span>
                      <button
                        onClick={() => handleRevealScrambled(g.id)}
                        className="flex items-center gap-1 rounded-lg bg-indigo-500 px-3 py-1.5 font-bold text-white"
                      >
                        <Eye className="h-3.5 w-3.5" />
                        Révéler (150 $)
                      </button>
                    </>
                  ) : (
                    <>
                      <div className="font-bold text-emerald-300">
                        {cost.isFreeAlumni ? (
                          <span className="flex items-center gap-1">
                            <Sparkles className="h-3.5 w-3.5" /> GRATUIT (Alumni !)
                          </span>
                        ) : (
                          `${cost.money} $${cost.reputation ? ` · ${cost.reputation} Rep` : ''}`
                        )}
                      </div>
                      <button
                        onClick={() => handleRecruit(g)}
                        className="rounded-xl bg-rose-500 px-3.5 py-1.5 font-bold text-white hover:bg-rose-400"
                      >
                        Engager au Club
                      </button>
                    </>
                  )}
                </div>
              </div>
            );
          })}

          {tab === 'alumni' && alumniList.length === 0 && (
            <div className="col-span-full rounded-2xl border border-dashed border-amber-500/30 bg-slate-900/60 p-8 text-center space-y-3">
              <p className="text-sm text-slate-300">
                Aucune diplômée en attente pour le moment. Forme tes élèves à Corrupted Academy et
                organise une remise des diplômes !
              </p>
              <button
                onClick={() => onNavigate('academy_graduation')}
                className="rounded-xl bg-amber-400 px-4 py-2 text-xs font-bold text-slate-950"
              >
                Voir les diplômables
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

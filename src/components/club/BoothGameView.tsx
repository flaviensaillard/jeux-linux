import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  CheckCircle2,
  Clock,
  Coins,
  Flame,
  Pause,
  Play,
  Sparkles,
  UserCheck,
  Video,
  Zap,
} from 'lucide-react';
import { CLUB_COSTUMES, CLUB_POLICIES } from '../../data/clubCatalog';
import { fetchGirlLocalVideos, updateMissions, type LocalVideoItem } from '../../engine/gameStore';
import { PREGNANCY_DURATION_DAYS, resolveBoothMedicalOutcome } from '../../engine/healthSystem';
import { getPresetMultipliers } from '../../engine/narrativeEventsEngine';
import { createComplaint, getActiveConflictsForGirl } from '../../engine/socialLegalSystem';
import { getPortraitForOpenness } from '../../engine/statBridge';
import type {
  BoothClient,
  BoothSlot,
  ClientType,
  FinisherType,
  GameMode,
  GirlConsents,
  HelpRequestType,
  UnifiedGameState,
  UnifiedGirl,
} from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

const FINISHER_LABELS: Record<FinisherType, { label: string; consentKey: keyof GirlConsents; bonus: number }> = {
  body_cumshot: { label: 'Finition Corps', consentKey: 'doBodyCumshot', bonus: 60 },
  tits_cumshot: { label: 'Finition Poitrine', consentKey: 'doTitsCumshot', bonus: 75 },
  facial: { label: 'Finition Visage', consentKey: 'doFacial', bonus: 90 },
  swallow: { label: 'Finition Orale', consentKey: 'doSwallow', bonus: 110 },
  creampie: { label: 'Finition Interne', consentKey: 'doCreampie', bonus: 140 },
  anal_creampie: { label: 'Finition Anal', consentKey: 'doAnalCreampie', bonus: 165 },
  threesome_finish: { label: 'Finition Double', consentKey: 'doThreesomeFinish', bonus: 210 },
  group_finish: { label: 'Finition Groupe', consentKey: 'doGroupFinish', bonus: 280 },
};

const HELP_LABELS: Record<HelpRequestType, { label: string; serviceId: string }> = {
  drink: { label: 'Boisson', serviceId: 'auto_drinks' },
  cigarettes: { label: 'Cigarettes', serviceId: 'auto_cigs' },
  condoms: { label: 'Préservatifs', serviceId: 'auto_condoms' },
  drugs: { label: 'Stimulant VIP', serviceId: 'auto_drugs' },
};

const CLIENT_NAMES = ['Marc', 'Julien', 'Alexandre', 'Damien', 'Sébastien', 'Laurent', 'Romain', 'Fabien'];

function generateClient(state: UnifiedGameState): BoothClient {
  const unlockedPolicies = CLUB_POLICIES.filter(
    (p) => state.unlockedPolicyIds.includes(p.id) && p.category !== 'finisher',
  );
  const chosenPolicy =
    unlockedPolicies[Math.floor(Math.random() * unlockedPolicies.length)] ?? CLUB_POLICIES[0];

  const unlockedFinishers = (Object.keys(FINISHER_LABELS) as FinisherType[]).filter((f) => {
    const policy = CLUB_POLICIES.find((p) => p.consentKey === FINISHER_LABELS[f].consentKey);
    return !policy || state.unlockedPolicyIds.includes(policy.id);
  });
  const chosenFinisher =
    unlockedFinishers[Math.floor(Math.random() * Math.max(1, unlockedFinishers.length))] ??
    'body_cumshot';

  const roll = Math.random();
  let type: ClientType = 'NORMAL';
  if (state.subscribedCrimeServiceIds.includes('patronage') && roll < 0.25) type = 'MAFIA';
  else if (roll < 0.2) type = 'VIP';
  else if (roll > 0.9) type = 'POLICE';
  else if (roll > 0.84) type = 'GROUP';

  const hasPregnantAtClub = state.girls.some((g) => g.stage === 'club' && g.health.isPregnant);
  const hasLactatingAtClub = state.girls.some((g) => g.stage === 'club' && g.health.isLactating);
  const prefersPregnant = Math.random() < (hasPregnantAtClub ? 0.28 : 0.12);
  const prefersLactating = !prefersPregnant && Math.random() < (hasLactatingAtClub ? 0.28 : 0.12);

  const typeMult = type === 'MAFIA' ? 1.5 : type === 'VIP' ? 1.35 : type === 'GROUP' ? 1.6 : 1;
  return {
    id: `cl-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
    name: `${CLIENT_NAMES[Math.floor(Math.random() * CLIENT_NAMES.length)]}`,
    type,
    desiredAct: chosenPolicy.consentKey,
    desiredActLabel: chosenPolicy.name,
    desiredFinisher: chosenFinisher,
    preferredHair: Math.random() > 0.5 ? (Math.random() > 0.5 ? 'BLOND' : 'BRUNETTE') : undefined,
    prefersPregnant,
    prefersLactating,
    patience: 100,
    happiness: 65,
    basePayout: Math.round((140 + chosenPolicy.minOpenness * 3.5) * typeMult),
  };
}

export const BoothGameView: React.FC<Props> = ({ state, onUpdateState, onNavigate }) => {
  const boothCount = Math.min(6, 2 + (state.improvementLevels.new_booths ?? 0));
  const clubGirls = state.girls.filter(
    (g) => g.stage === 'club' && g.backOfficeRole === 'none' && !g.leave.onLeave,
  );

  const [booths, setBooths] = useState<BoothSlot[]>(() =>
    Array.from({ length: boothCount }, (_, idx) => ({
      boothNumber: idx + 1,
      specialty: 'ANY',
      client: idx === 0 ? generateClient(state) : null,
      girlId: null,
      timeLeft: 0,
      totalDuration: 12,
      helpRequested: null,
      helpTimer: 0,
      awaitingFinisher: false,
      finished: false,
    })),
  );
  const [selectedGirlId, setSelectedGirlId] = useState<string | null>(clubGirls[0]?.id ?? null);
  const [draggedGirlId, setDraggedGirlId] = useState<string | null>(null);
  const [paused, setPaused] = useState(false);
  const [speed, setSpeed] = useState<1 | 2>(1);
  const [sessionEarned, setSessionEarned] = useState(0);
  const [sessionClients, setSessionClients] = useState(0);
  const [zoomBooth, setZoomBooth] = useState<number | null>(null);
  const [zoomVideos, setZoomVideos] = useState<LocalVideoItem[]>([]);
  const [zoomVideoIdx, setZoomVideoIdx] = useState<number>(0);
  const [shiftLog, setShiftLog] = useState<string>(
    'Glisse une fille (ou sélectionne-la puis clique sur une cabine avec un client) pour démarrer la prestation !',
  );

  // Sync booth count if upgraded
  useEffect(() => {
    setBooths((prev) => {
      if (prev.length === boothCount) return prev;
      if (prev.length < boothCount) {
        const extra = Array.from({ length: boothCount - prev.length }, (_, i) => ({
          boothNumber: prev.length + i + 1,
          specialty: 'ANY' as const,
          client: null,
          girlId: null,
          timeLeft: 0,
          totalDuration: 12,
          helpRequested: null,
          helpTimer: 0,
          awaitingFinisher: false,
          finished: false,
        }));
        return [...prev, ...extra];
      }
      return prev.slice(0, boothCount);
    });
  }, [boothCount]);

  const busyGirlIds = useMemo(
    () => new Set(booths.map((b) => b.girlId).filter(Boolean) as string[]),
    [booths],
  );

  const boothsRef = useRef<BoothSlot[]>(booths);
  boothsRef.current = booths;
  const stateRef = useRef<UnifiedGameState>(state);
  stateRef.current = state;

  // Boucle temps réel des cabines
  useEffect(() => {
    if (paused) return;
    const interval = setInterval(() => {
      const curState = stateRef.current;
      const departedAngry: BoothClient[] = [];

      const nextBooths = boothsRef.current.map((booth) => {
        // Arrivée automatique de nouveaux clients dans les cabines vides
        if (!booth.client) {
          const secLvl = curState.improvementLevels.security ?? 0;
          const spawnChance = 0.22 + secLvl * 0.05;
          if (Math.random() < spawnChance) {
            return { ...booth, client: generateClient(curState) };
          }
          return booth;
        }

        // Attente d'assignation : patience baisse selon le Preset UX
        if (!booth.girlId) {
          const drain = 2 * speed * getPresetMultipliers(curState.preset).patienceDrainMult;
          const nextPatience = booth.client.patience - drain;
          if (nextPatience <= 0) {
            departedAngry.push(booth.client);
            return { ...booth, client: null };
          }
          return { ...booth, client: { ...booth.client, patience: nextPatience } };
        }

        // En cours de prestation
        if (!booth.awaitingFinisher && !booth.finished) {
          const nextTime = Math.max(0, booth.timeLeft - 1 * speed);
          let nextHelp = booth.helpRequested;
          let nextHelpTimer = booth.helpTimer;
          let nextHappiness = booth.client.happiness;

          // Demande d'aide aléatoire
          if (!nextHelp && nextTime > 2 && Math.random() < 0.14) {
            const keys: HelpRequestType[] = ['drink', 'cigarettes', 'condoms', 'drugs'];
            const picked = keys[Math.floor(Math.random() * keys.length)];
            const autoServiceId = HELP_LABELS[picked].serviceId;
            if (curState.subscribedCrimeServiceIds.includes(autoServiceId)) {
              nextHappiness = Math.min(100, nextHappiness + 10);
            } else {
              nextHelp = picked;
              nextHelpTimer = 8;
            }
          } else if (nextHelp) {
            nextHelpTimer = Math.max(0, nextHelpTimer - 1 * speed);
            if (nextHelpTimer === 0) {
              nextHelp = null;
              nextHappiness = Math.max(10, nextHappiness - 18);
            }
          }

          if (nextTime === 0) {
            return {
              ...booth,
              timeLeft: 0,
              helpRequested: null,
              awaitingFinisher: true,
              client: { ...booth.client, happiness: nextHappiness },
            };
          }

          return {
            ...booth,
            timeLeft: nextTime,
            helpRequested: nextHelp,
            helpTimer: nextHelpTimer,
            client: { ...booth.client, happiness: nextHappiness },
          };
        }

        return booth;
      });

      setBooths(nextBooths);

      if (departedAngry.length > 0) {
        const firstAngry = departedAngry[0];
        setShiftLog(
          `${firstAngry.name} (${firstAngry.type}) est parti furieux après avoir trop attendu !`,
        );
        if (firstAngry.type === 'VIP' || firstAngry.type === 'POLICE' || Math.random() < 0.45) {
          onUpdateState((prev) =>
            createComplaint(prev, {
              clientName: firstAngry.name,
              reason: `Attente interminable en cabine (${firstAngry.type})`,
              severity: firstAngry.type === 'POLICE' || firstAngry.type === 'VIP' ? 'major' : 'minor',
            }),
          );
        }
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [paused, speed, onUpdateState]);

  const assignGirlToBooth = (boothNumber: number, girlId: string) => {
    const girl = state.girls.find((g) => g.id === girlId);
    const booth = booths.find((b) => b.boothNumber === boothNumber);
    if (!girl || !booth || !booth.client) return;
    if (busyGirlIds.has(girlId)) {
      setShiftLog(`${girl.firstName} est déjà occupée dans une autre cabine !`);
      return;
    }
    if (girl.club.energy < 15) {
      setShiftLog(`${girl.firstName} est trop fatiguée (${girl.club.energy}%). Mets-la au repos ou avance la phase.`);
      return;
    }

    const negotiatorActive = state.subscribedCrimeServiceIds.includes('negotiator');
    const canDoAct = girl.consents[booth.client.desiredAct] || negotiatorActive;
    if (!canDoAct) {
      setShiftLog(
        `${girl.firstName} n'a pas encore assez d'Ouverture (${girl.club.openness}%) pour « ${booth.client.desiredActLabel} » ! Forme-la à l'Académie ou active le Négociateur.`,
      );
      return;
    }

    const activeConflicts = getActiveConflictsForGirl(state, girl.id);
    if (booth.client.type === 'GROUP' && activeConflicts.length > 0) {
      setShiftLog(
        `${girl.firstName} refuse la scène de GROUPE tant que son conflit avec une collègue n'est pas réglé (onglet Social / Litiges) !`,
      );
      return;
    }

    const traitMatchBonus =
      booth.client.preferredHair && booth.client.preferredHair === girl.physical.hairColor ? 15 : 0;

    setBooths((prev) =>
      prev.map((b) =>
        b.boothNumber === boothNumber
          ? {
              ...b,
              girlId,
              timeLeft: 10,
              totalDuration: 10,
              awaitingFinisher: false,
              finished: false,
              client: b.client
                ? { ...b.client, happiness: Math.min(100, b.client.happiness + traitMatchBonus) }
                : null,
            }
          : b,
      ),
    );
    setShiftLog(
      `${girl.firstName} entre en cabine #${boothNumber} avec ${booth.client.name} (${booth.client.desiredActLabel})${
        traitMatchBonus ? ' · Bonus trait physique +15% !' : ''
      }`,
    );
  };

  const handleServeHelp = (boothNumber: number) => {
    setBooths((prev) =>
      prev.map((b) =>
        b.boothNumber === boothNumber && b.helpRequested && b.client
          ? {
              ...b,
              helpRequested: null,
              helpTimer: 0,
              client: { ...b.client, happiness: Math.min(100, b.client.happiness + 18) },
            }
          : b,
      ),
    );
  };

  const handleChooseFinisher = (boothNumber: number, finisher: FinisherType) => {
    const booth = booths.find((b) => b.boothNumber === boothNumber);
    if (!booth || !booth.client || !booth.girlId) return;
    const girl = state.girls.find((g) => g.id === booth.girlId);
    if (!girl) return;

    const meta = FINISHER_LABELS[finisher];
    const matchedFav = finisher === booth.client.desiredFinisher;
    const costume = CLUB_COSTUMES.find((c) => c.id === girl.equippedCostumeId);
    const earningsMul =
      (costume?.effectType === 'earnings' || costume?.effectType === 'all' ? 1.25 : 1) *
      (state.subscribedCrimeServiceIds.includes('coach') ? 1.2 : 1);
    const repMul = costume?.effectType === 'reputation' || costume?.effectType === 'all' ? 1.3 : 1;
    const energyCost = Math.max(
      8,
      Math.round(
        18 *
          (costume?.effectType === 'energy' || costume?.effectType === 'all' ? 0.75 : 1) *
          (1 - (state.improvementLevels.maid ?? 0) * 0.1),
      ),
    );

    const fetishMatch =
      (booth.client.prefersPregnant && girl.health.isPregnant) ||
      (booth.client.prefersLactating && girl.health.isLactating);
    const fetishMul = fetishMatch ? 1.65 : 1;

    const presetMult = getPresetMultipliers(state.preset);
    const happinessFactor = 0.7 + booth.client.happiness / 150;
    const payout = Math.round(
      (booth.client.basePayout + (matchedFav ? meta.bonus : Math.round(meta.bonus * 0.45))) *
        happinessFactor *
        earningsMul *
        fetishMul *
        presetMult.payoutMult,
    );
    const repGain = Math.round((matchedFav ? 2 : 1) * repMul + (fetishMatch ? 1 : 0));
    const infGain = booth.client.type === 'VIP' || booth.client.type === 'MAFIA' ? 1 : 0;
    const opennessGain = matchedFav ? 2 : 1;

    const medical = resolveBoothMedicalOutcome(
      girl,
      finisher,
      state.improvementLevels.security ?? 0,
      state.day,
      `${booth.client.name} (${booth.client.type})`,
    );

    onUpdateState((prev) => {
      const nextGirls = prev.girls.map((g) => {
        if (g.id !== girl.id) return g;
        return {
          ...medical.girl,
          club: {
            ...medical.girl.club,
            openness: Math.min(100, medical.girl.club.openness + opennessGain),
            energy: Math.max(0, medical.girl.club.energy - energyCost),
            moneyEarned: medical.girl.club.moneyEarned + payout,
            clientsServed: medical.girl.club.clientsServed + 1,
          },
        };
      });

      let updated: UnifiedGameState = {
        ...prev,
        money: prev.money + payout,
        reputation: prev.reputation + repGain,
        influence: prev.influence + infGain,
        assistantPoints: prev.assistantPoints + (matchedFav ? 2 : 1),
        girls: nextGirls,
        stats: {
          ...prev.stats,
          totalClientsServed: prev.stats.totalClientsServed + 1,
          totalClubEarnings: prev.stats.totalClubEarnings + payout,
        },
      };
      if (medical.clientExposedToSti) {
        updated = createComplaint(updated, {
          clientName: booth.client!.name,
          girlId: girl.id,
          reason: `Risque sanitaire / MST non protégée signalée après le passage avec ${girl.firstName}`,
          severity: 'critical',
        });
      } else if (booth.client!.type === 'POLICE' && booth.client!.happiness < 45) {
        updated = createComplaint(updated, {
          clientName: booth.client!.name,
          girlId: girl.id,
          reason: `Client Police mécontent du service en cabine`,
          severity: 'major',
        });
      }
      return updateMissions(updated, 'serve_clients', 1);
    });

    setSessionEarned((s) => s + payout);
    setSessionClients((c) => c + 1);
    setShiftLog(
      `Cabine #${boothNumber} terminée : ${girl.firstName} gagne +${payout}$${
        matchedFav ? ' (Finisher Favori !)' : ''
      }${fetishMatch ? ' (Bonus Client Enceinte/Lactation +65% !)' : ''}, +${repGain} Rep, +${opennessGain} Ouverture !`,
    );

    setBooths((prev) =>
      prev.map((b) =>
        b.boothNumber === boothNumber
          ? {
              ...b,
              client: null,
              girlId: null,
              timeLeft: 0,
              awaitingFinisher: false,
              finished: false,
            }
          : b,
      ),
    );
  };

  const zoomedBoothObj = booths.find((b) => b.boothNumber === zoomBooth) ?? null;
  const zoomedGirl = zoomedBoothObj?.girlId
    ? state.girls.find((g) => g.id === zoomedBoothObj.girlId) ?? null
    : null;

  useEffect(() => {
    let active = true;
    if (!zoomedGirl || !state.localPaths.enableLocalVideos) {
      setZoomVideos([]);
      setZoomVideoIdx(0);
      return;
    }
    const hint = zoomedBoothObj?.client?.desiredAct
      ? String(zoomedBoothObj.client.desiredAct).replace(/^do/, '').toLowerCase()
      : '';
    fetchGirlLocalVideos(state, zoomedGirl, 'club', hint).then((list) => {
      if (!active) return;
      setZoomVideos(list);
      setZoomVideoIdx(0);
    });
    return () => {
      active = false;
    };
  }, [zoomedGirl?.id, zoomedBoothObj?.client?.desiredAct, state.localPaths.enableLocalVideos]);

  const zoomedVideoItem = zoomVideos[zoomVideoIdx] ?? null;
  const zoomedVideoUrl = zoomedVideoItem?.url ?? null;

  return (
    <div className="relative min-h-[calc(100vh-49px)] w-full overflow-hidden bg-black">
      {/* Décor Salle des Cabines en plein écran */}
      <div
        className="fixed inset-0 top-12 bg-cover bg-center"
        style={{ backgroundImage: "url('/assets/club/bg/booth_area.webp')" }}
      />
      <div className="fixed inset-0 top-12 bg-black/65" />

      <div className="relative z-10 mx-auto max-w-[1650px] space-y-4 p-4">
      {/* Header Booth Game */}
      <div className="game-glass flex flex-wrap items-center justify-between gap-3 rounded-2xl px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-rose-500/20 p-2 text-rose-400">
            <Flame className="h-5 w-5" />
          </div>
          <div>
            <h2 className="text-base font-extrabold text-white">
              Booth Game en Temps Réel ({boothCount} cabines)
            </h2>
            <p className="text-xs text-slate-400">{shiftLog}</p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <div className="rounded-lg bg-emerald-500/15 px-3 py-1.5 font-bold text-emerald-300 flex items-center gap-1.5">
            <Coins className="h-3.5 w-3.5" />
            Session : +{sessionEarned}$ ({sessionClients} clients)
          </div>
          <button
            onClick={() => setPaused((p) => !p)}
            className="flex items-center gap-1 rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 font-bold text-white hover:bg-white/10"
          >
            {paused ? <Play className="h-3.5 w-3.5 text-emerald-400" /> : <Pause className="h-3.5 w-3.5 text-amber-400" />}
            {paused ? 'Reprendre' : 'Pause'}
          </button>
          <button
            onClick={() => setSpeed((s) => (s === 1 ? 2 : 1))}
            className={`rounded-lg px-3 py-1.5 font-bold ${
              speed === 2 ? 'bg-amber-400 text-slate-950' : 'border border-white/15 bg-white/5 text-slate-200'
            }`}
          >
            Vitesse x{speed}
          </button>
          <button
            onClick={() => onNavigate('club_hub')}
            className="rounded-lg border border-white/15 bg-white/5 px-3 py-1.5 font-semibold text-slate-300 hover:bg-white/10"
          >
            Retour Hub
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        {/* Roster des filles disponibles à glisser-déposer */}
        <div className="game-glass lg:col-span-4 space-y-2.5 rounded-2xl p-3.5">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-rose-300">
              Filles disponibles (Glisser ou Cliquer)
            </h3>
            <button
              onClick={() => onNavigate('club_recruitment')}
              className="text-[11px] font-semibold text-amber-300 hover:underline"
            >
              + Recruter
            </button>
          </div>

          {clubGirls.length === 0 ? (
            <div className="rounded-xl border border-dashed border-white/15 p-6 text-center text-xs text-slate-400">
              Aucune fille disponible en cabine (vérifie le Recrutement ou retire-en une du Back Office).
            </div>
          ) : (
            <div className="space-y-2 max-h-[560px] overflow-y-auto pr-1">
              {clubGirls.map((g) => {
                const isBusy = busyGirlIds.has(g.id);
                const isSelected = selectedGirlId === g.id;
                return (
                  <div
                    key={g.id}
                    draggable={!isBusy}
                    onDragStart={() => {
                      setDraggedGirlId(g.id);
                      setSelectedGirlId(g.id);
                    }}
                    onClick={() => !isBusy && setSelectedGirlId(g.id)}
                    className={`flex items-center gap-3 rounded-xl border p-2.5 transition ${
                      isBusy
                        ? 'border-white/5 bg-slate-950/50 opacity-50'
                        : isSelected
                          ? 'cursor-grab border-rose-400 bg-rose-500/15 shadow-lg shadow-rose-500/15'
                          : 'cursor-grab border-white/10 bg-white/5 hover:border-white/25'
                    }`}
                  >
                    <img
                      src={getPortraitForOpenness(g, 'club')}
                      alt={g.fullName}
                      className="h-16 w-12 shrink-0 rounded-lg object-cover object-top"
                    />
                    <div className="min-w-0 flex-1 text-xs">
                      <div className="flex items-center justify-between gap-1">
                        <span className="truncate font-bold text-white">{g.fullName}</span>
                        <div className="flex gap-1">
                          {g.health.isPregnant && g.health.pregnancyConfirmed && (
                            <span className="rounded bg-pink-500/25 px-1.5 py-0.5 text-[9px] font-bold text-pink-200">
                              Enceinte J{g.health.pregnancyDay}/{PREGNANCY_DURATION_DAYS}
                            </span>
                          )}
                          {g.health.isLactating && (
                            <span className="rounded bg-sky-500/25 px-1.5 py-0.5 text-[9px] font-bold text-sky-200">
                              Lactation
                            </span>
                          )}
                          {getActiveConflictsForGirl(state, g.id).length > 0 && (
                            <span className="rounded bg-orange-500/25 px-1.5 py-0.5 text-[9px] font-bold text-orange-200">
                              Conflit
                            </span>
                          )}
                          {g.alumniDiscountApplied && (
                            <span className="rounded bg-amber-400/20 px-1.5 py-0.5 text-[9px] font-bold text-amber-300">
                              Diplômée
                            </span>
                          )}
                        </div>
                      </div>
                      <div className="mt-1 flex items-center gap-2 text-[11px] text-slate-300">
                        <span className="text-fuchsia-300">Ouv. {g.club.openness}%</span>
                        <span className="flex items-center gap-0.5 text-emerald-300">
                          <Zap className="h-3 w-3" />
                          {g.club.energy}%
                        </span>
                        <span className="text-slate-400">{g.club.specialty}</span>
                      </div>
                      <div className="mt-1 h-1.5 w-full rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-emerald-400"
                          style={{ width: `${Math.min(100, g.club.energy)}%` }}
                        />
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Grille des Cabines */}
        <div className="lg:col-span-8 grid grid-cols-1 gap-4 md:grid-cols-2">
          {booths.map((booth) => {
            const assignedGirl = booth.girlId
              ? state.girls.find((g) => g.id === booth.girlId) ?? null
              : null;

            return (
              <div
                key={booth.boothNumber}
                onDragOver={(e) => e.preventDefault()}
                onDrop={() => {
                  if (draggedGirlId) {
                    assignGirlToBooth(booth.boothNumber, draggedGirlId);
                    setDraggedGirlId(null);
                  }
                }}
                className={`relative overflow-hidden rounded-2xl border p-4 backdrop-blur-md transition ${
                  booth.awaitingFinisher
                    ? 'border-amber-400 bg-black/80 shadow-lg shadow-amber-500/20'
                    : booth.helpRequested
                      ? 'border-rose-500 bg-black/80 shadow-lg shadow-rose-500/25'
                      : 'border-white/15 bg-black/75'
                }`}
              >
                <img
                  src={booth.boothNumber % 2 === 1 ? '/assets/club/ui/booth_01.webp' : '/assets/club/ui/booth_02.webp'}
                  alt=""
                  className="pointer-events-none absolute inset-0 h-full w-full object-cover opacity-20"
                />
                <div className="relative z-10">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-xs font-extrabold uppercase tracking-wider text-slate-300">
                    Cabine #{booth.boothNumber}
                  </span>
                  {booth.client && (
                    <span
                      className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                        booth.client.type === 'MAFIA'
                          ? 'bg-red-500/25 text-red-300'
                          : booth.client.type === 'VIP'
                            ? 'bg-amber-400/25 text-amber-300'
                            : booth.client.type === 'POLICE'
                              ? 'bg-sky-500/25 text-sky-300'
                              : 'bg-white/10 text-slate-300'
                      }`}
                    >
                      {booth.client.type} · {booth.client.name}
                    </span>
                  )}
                </div>

                {!booth.client ? (
                  <div className="flex h-44 flex-col items-center justify-center rounded-xl border border-dashed border-white/10 bg-slate-950/50 text-xs text-slate-500">
                    <Clock className="mb-1.5 h-5 w-5 animate-pulse" />
                    En attente du prochain client…
                  </div>
                ) : !assignedGirl ? (
                  <div className="space-y-3">
                    <div className="flex items-center gap-3 rounded-xl bg-slate-950/75 p-3">
                      <img
                        src={
                          booth.client.type === 'MAFIA'
                            ? '/assets/club/ui/mafia_icon.webp'
                            : booth.client.type === 'POLICE'
                              ? '/assets/club/ui/police_icon.webp'
                              : '/assets/club/ui/client_01.webp'
                        }
                        alt=""
                        className="h-14 w-14 rounded-lg object-cover"
                      />
                      <div className="text-xs space-y-1 flex-1">
                        <div className="font-bold text-white">
                          Demande : <span className="text-rose-300">{booth.client.desiredActLabel}</span>
                        </div>
                        <div className="text-slate-400">
                          Finisher favori : {FINISHER_LABELS[booth.client.desiredFinisher].label}
                        </div>
                        {(booth.client.prefersPregnant || booth.client.prefersLactating) && (
                          <div className="inline-block rounded bg-pink-500/25 px-2 py-0.5 text-[10px] font-bold text-pink-200">
                            {booth.client.prefersPregnant
                              ? 'Recherche : Fille Enceinte (+65% gains)'
                              : 'Recherche : Lactation (+65% gains)'}
                          </div>
                        )}
                        <div className="text-emerald-300 font-semibold">
                          Gain estimé : ~{booth.client.basePayout} $
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span>Patience client</span>
                      <span>{booth.client.patience}%</span>
                    </div>
                    <div className="h-1.5 w-full rounded-full bg-slate-800">
                      <div
                        className="h-full rounded-full bg-amber-400 transition-all"
                        style={{ width: `${booth.client.patience}%` }}
                      />
                    </div>

                    <button
                      disabled={!selectedGirlId}
                      onClick={() => selectedGirlId && assignGirlToBooth(booth.boothNumber, selectedGirlId)}
                      className="flex w-full items-center justify-center gap-2 rounded-xl bg-rose-500 py-2 text-xs font-bold text-white hover:bg-rose-400 disabled:opacity-40"
                    >
                      <UserCheck className="h-4 w-4" />
                      Assigner la fille sélectionnée (ou glisser ici)
                    </button>
                  </div>
                ) : (
                  <div className="space-y-3">
                    <div className="flex items-center gap-3">
                      <img
                        src={getPortraitForOpenness(assignedGirl, 'club')}
                        alt={assignedGirl.fullName}
                        className="h-24 w-18 rounded-xl border border-white/15 object-cover object-top"
                      />
                      <div className="flex-1 text-xs space-y-1">
                        <div className="font-bold text-white text-sm">{assignedGirl.fullName}</div>
                        <div className="text-rose-300">{booth.client.desiredActLabel}</div>
                        <div className="text-slate-300">
                          Bonheur client : <strong>{booth.client.happiness}%</strong>
                        </div>
                        {!booth.awaitingFinisher && (
                          <div className="text-amber-300 font-semibold">
                            Temps restant : {booth.timeLeft}s
                          </div>
                        )}
                      </div>
                      <button
                        onClick={() => setZoomBooth(booth.boothNumber)}
                        title="Zoomer sur la cabine"
                        className="rounded-lg border border-white/15 bg-white/5 p-2 text-slate-200 hover:bg-white/10"
                      >
                        <Video className="h-4 w-4" />
                      </button>
                    </div>

                    {booth.helpRequested && (
                      <button
                        onClick={() => handleServeHelp(booth.boothNumber)}
                        className="flex w-full items-center justify-between rounded-xl bg-rose-600 px-3 py-2 text-xs font-bold text-white animate-pulse"
                      >
                        <span>
                          Aide urgente : {HELP_LABELS[booth.helpRequested].label} ({booth.helpTimer}s)
                        </span>
                        <span className="rounded bg-white/20 px-2 py-0.5">Servir !</span>
                      </button>
                    )}

                    {booth.awaitingFinisher ? (
                      <div className="space-y-1.5 rounded-xl border border-amber-400/40 bg-amber-500/10 p-2.5">
                        <div className="text-[11px] font-bold text-amber-300 flex items-center gap-1">
                          <Sparkles className="h-3.5 w-3.5" />
                          Choisis le Finisher (Favori : {FINISHER_LABELS[booth.client.desiredFinisher].label})
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {(Object.keys(FINISHER_LABELS) as FinisherType[])
                            .filter((fk) => assignedGirl.consents[FINISHER_LABELS[fk].consentKey] || fk === 'body_cumshot')
                            .slice(0, 5)
                            .map((fk) => {
                              const isFav = fk === booth.client?.desiredFinisher;
                              return (
                                <button
                                  key={fk}
                                  onClick={() => handleChooseFinisher(booth.boothNumber, fk)}
                                  className={`rounded-lg px-2 py-1 text-[11px] font-bold ${
                                    isFav
                                      ? 'bg-amber-400 text-slate-950'
                                      : 'bg-white/10 text-white hover:bg-white/20'
                                  }`}
                                >
                                  {FINISHER_LABELS[fk].label} {isFav ? '★' : ''}
                                </button>
                              );
                            })}
                        </div>
                      </div>
                    ) : (
                      <div className="h-2 w-full rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-rose-500 to-amber-400 transition-all"
                          style={{
                            width: `${Math.round(((booth.totalDuration - booth.timeLeft) / booth.totalDuration) * 100)}%`,
                          }}
                        />
                      </div>
                    )}
                  </div>
                )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
      </div>

      {/* Modal Zoom Cabine (supporte les vidéos locales Linux Mint si configurées) */}
      {zoomedBoothObj && zoomedGirl && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
          <div className="w-full max-w-2xl rounded-2xl border border-rose-500/40 bg-slate-900 p-5 space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-bold text-white">
                Cabine #{zoomedBoothObj.boothNumber} · {zoomedGirl.fullName}
              </h3>
              <button
                onClick={() => setZoomBooth(null)}
                className="rounded-lg bg-white/10 px-3 py-1 text-xs font-bold text-white"
              >
                Fermer
              </button>
            </div>

            <div className="relative flex aspect-video items-center justify-center overflow-hidden rounded-xl border border-white/10 bg-slate-950">
              {zoomedVideoUrl ? (
                <video src={zoomedVideoUrl} autoPlay loop controls className="h-full w-full object-contain" />
              ) : (
                <>
                  <img
                    src="/assets/club/bg/booth_area.webp"
                    alt=""
                    className="absolute inset-0 h-full w-full object-cover opacity-35"
                  />
                  <img
                    src={getPortraitForOpenness(zoomedGirl, 'club')}
                    alt={zoomedGirl.fullName}
                    className="relative h-full object-contain"
                  />
                </>
              )}
            </div>

            <div className="flex items-center justify-between text-xs text-slate-300">
              <span>Prestation : {zoomedBoothObj.client?.desiredActLabel}</span>
              <div className="flex items-center gap-2">
                {zoomVideos.length > 1 && (
                  <button
                    onClick={() => setZoomVideoIdx((i) => (i + 1) % zoomVideos.length)}
                    className="rounded-lg border border-white/15 bg-white/10 px-2.5 py-1 font-bold text-white hover:bg-white/20"
                  >
                    Clip suivant ({zoomVideoIdx + 1}/{zoomVideos.length})
                  </button>
                )}
                <span className="flex items-center gap-1 text-emerald-300">
                  <CheckCircle2 className="h-4 w-4" />
                  {zoomedVideoItem
                    ? `${zoomedVideoItem.name} (${zoomedVideoItem.side})`
                    : state.localPaths.enableLocalVideos
                      ? 'Aucune vidéo locale trouvée pour cette fille'
                      : 'Mode portrait (activez les vidéos locales dans Galerie/Saves)'}
                </span>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

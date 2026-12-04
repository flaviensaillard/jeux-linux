import React, { useEffect, useState } from 'react';
import { Award, Briefcase, CheckCircle2, Gamepad2, Heart, Play, Sparkles, Timer } from 'lucide-react';
import { ASSISTANT_ITEMS, PERSONAL_IMPROVEMENTS } from '../../data/clubCatalog';
import { updateMissions } from '../../engine/gameStore';
import type { GameMode, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

type AssistantTab = 'missions' | 'store' | 'match3' | 'dodging';

const GEM_COLORS = ['bg-rose-500', 'bg-sky-400', 'bg-amber-400', 'bg-emerald-400', 'bg-fuchsia-500'];
const GEM_SYMBOLS = ['♥', '♦', '★', '♣', '✦'];

function makeBoard(): number[] {
  return Array.from({ length: 36 }, () => Math.floor(Math.random() * GEM_COLORS.length));
}

function findMatches(board: number[]): Set<number> {
  const matched = new Set<number>();
  for (let r = 0; r < 6; r++) {
    for (let c = 0; c < 4; c++) {
      const i = r * 6 + c;
      if (board[i] === board[i + 1] && board[i] === board[i + 2]) {
        matched.add(i);
        matched.add(i + 1);
        matched.add(i + 2);
      }
    }
  }
  for (let c = 0; c < 6; c++) {
    for (let r = 0; r < 4; r++) {
      const i = r * 6 + c;
      if (board[i] === board[i + 6] && board[i] === board[i + 12]) {
        matched.add(i);
        matched.add(i + 6);
        matched.add(i + 12);
      }
    }
  }
  return matched;
}

export const AssistantOfficeView: React.FC<Props> = ({ state, onUpdateState, onNavigate }) => {
  const [tab, setTab] = useState<AssistantTab>('missions');

  // --- Match-3 Mini-Game State ---
  const [board, setBoard] = useState<number[]>(() => makeBoard());
  const [selectedCell, setSelectedCell] = useState<number | null>(null);
  const [m3Score, setM3Score] = useState(0);
  const [m3Moves, setM3Moves] = useState(14);

  // --- Dodging Mini-Game State ---
  const [dodgeRunning, setDodgeRunning] = useState(false);
  const [playerPos, setPlayerPos] = useState({ x: 50, y: 78 });
  const [dodgeScore, setDodgeScore] = useState(0);
  const [dodgeHealth, setDodgeHealth] = useState(3 + (state.personalImprovementLevels.shades ?? 0));
  const [freezeTimeLeft, setFreezeTimeLeft] = useState(0);
  const [obstacles, setObstacles] = useState<{ id: number; x: number; y: number; good: boolean }[]>([]);

  const buyAssistantItem = (itemId: string) => {
    const item = ASSISTANT_ITEMS.find((x) => x.id === itemId);
    if (!item) return;
    const cur = state.assistantItemLevels[itemId] ?? 0;
    if (cur >= item.subNames.length) return;
    const costAP = item.pricesAP[cur] ?? 20;
    if (state.assistantPoints < costAP) return;
    onUpdateState((prev) => ({
      ...prev,
      assistantPoints: prev.assistantPoints - costAP,
      assistantItemLevels: { ...prev.assistantItemLevels, [itemId]: cur + 1 },
    }));
  };

  const buyPersonalImp = (impId: string) => {
    const imp = PERSONAL_IMPROVEMENTS.find((x) => x.id === impId);
    if (!imp) return;
    const cur = state.personalImprovementLevels[impId] ?? 0;
    if (cur >= imp.maxLevel) return;
    const costM = imp.priceMoney[cur] ?? 0;
    const costAP = imp.priceAP[cur] ?? 0;
    if (state.money < costM || state.assistantPoints < costAP) return;
    onUpdateState((prev) => ({
      ...prev,
      money: prev.money - costM,
      assistantPoints: prev.assistantPoints - costAP,
      personalImprovementLevels: { ...prev.personalImprovementLevels, [impId]: cur + 1 },
    }));
  };

  // Match-3 cell click
  const handleCellClick = (idx: number) => {
    if (m3Moves <= 0) return;
    if (selectedCell === null) {
      setSelectedCell(idx);
      return;
    }
    const r1 = Math.floor(selectedCell / 6);
    const c1 = selectedCell % 6;
    const r2 = Math.floor(idx / 6);
    const c2 = idx % 6;
    if (Math.abs(r1 - r2) + Math.abs(c1 - c2) !== 1) {
      setSelectedCell(idx);
      return;
    }

    const next = [...board];
    [next[selectedCell], next[idx]] = [next[idx], next[selectedCell]];
    const matches = findMatches(next);

    if (matches.size > 0) {
      const eyeBonus = (state.personalImprovementLevels.eye_contact ?? 0) * 5;
      const gained = matches.size * 15 + eyeBonus;
      const newTotal = m3Score + gained;
      matches.forEach((m) => {
        next[m] = Math.floor(Math.random() * GEM_COLORS.length);
      });
      setBoard(next);
      setM3Score(newTotal);
      setM3Moves((m) => m - 1);
      if (m3Moves - 1 === 0) {
        const rewardAP = Math.max(8, Math.round(newTotal / 20));
        onUpdateState((prev) => {
          const base: UnifiedGameState = {
            ...prev,
            assistantPoints: prev.assistantPoints + rewardAP,
            stats: {
              ...prev.stats,
              bestMatch3Score: Math.max(prev.stats.bestMatch3Score, newTotal),
            },
          };
          return updateMissions(base, 'date_score', newTotal);
        });
      }
    } else {
      // Petit coup nul mais fluide
      setM3Moves((m) => Math.max(0, m - 1));
    }
    setSelectedCell(null);
  };

  // Dodging game loop
  useEffect(() => {
    if (!dodgeRunning) return;
    const speedFactor = Math.max(0.55, 1 - (state.personalImprovementLevels.focus_training ?? 0) * 0.1);
    const interval = setInterval(() => {
      if (freezeTimeLeft > 0) {
        setFreezeTimeLeft((f) => Math.max(0, f - 0.1));
        return;
      }

      setObstacles((prev) => {
        const moved = prev
          .map((o) => ({ ...o, y: o.y + (o.good ? 3.5 : 4.2 * speedFactor) }))
          .filter((o) => o.y <= 105);

        if (Math.random() < 0.35) {
          moved.push({
            id: Date.now() + Math.random(),
            x: 8 + Math.random() * 84,
            y: 0,
            good: Math.random() < 0.42,
          });
        }
        return moved;
      });
    }, 100);

    return () => clearInterval(interval);
  }, [dodgeRunning, freezeTimeLeft, state.personalImprovementLevels.focus_training]);

  // Collision check for Dodging game
  useEffect(() => {
    if (!dodgeRunning) return;
    setObstacles((prev) => {
      let hitBad = false;
      let hitGood = 0;
      const kept = prev.filter((o) => {
        const dist = Math.hypot(o.x - playerPos.x, o.y - playerPos.y);
        if (dist < 10) {
          if (o.good) hitGood += 25 + (state.personalImprovementLevels.eye_contact ?? 0) * 8;
          else hitBad = true;
          return false;
        }
        return true;
      });

      if (hitGood > 0) {
        setDodgeScore((s) => s + hitGood);
      }
      if (hitBad) {
        setDodgeHealth((h) => {
          const next = h - 1;
          if (next <= 0) {
            setDodgeRunning(false);
            const rewardAP = Math.max(10, Math.round(dodgeScore / 15));
            onUpdateState((p) => {
              const base: UnifiedGameState = {
                ...p,
                assistantPoints: p.assistantPoints + rewardAP,
                stats: {
                  ...p.stats,
                  bestDodgingScore: Math.max(p.stats.bestDodgingScore, dodgeScore),
                },
              };
              return updateMissions(base, 'date_score', dodgeScore);
            });
          }
          return next;
        });
      }
      return kept;
    });
  }, [playerPos, obstacles.length, dodgeRunning]);

  // Keyboard controls for Dodging game
  useEffect(() => {
    if (tab !== 'dodging' || !dodgeRunning) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'ArrowLeft' || e.key === 'a' || e.key === 'q') {
        setPlayerPos((p) => ({ ...p, x: Math.max(8, p.x - 6) }));
      } else if (e.key === 'ArrowRight' || e.key === 'd') {
        setPlayerPos((p) => ({ ...p, x: Math.min(92, p.x + 6) }));
      } else if (e.key === 'ArrowUp' || e.key === 'w' || e.key === 'z') {
        setPlayerPos((p) => ({ ...p, y: Math.max(15, p.y - 6) }));
      } else if (e.key === 'ArrowDown' || e.key === 's') {
        setPlayerPos((p) => ({ ...p, y: Math.min(90, p.y + 6) }));
      } else if (e.code === 'Space' && (state.personalImprovementLevels.time_freeze ?? 0) > 0) {
        e.preventDefault();
        setFreezeTimeLeft(2.5);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [tab, dodgeRunning, state.personalImprovementLevels.time_freeze]);

  const startDodging = () => {
    setDodgeHealth(3 + (state.personalImprovementLevels.shades ?? 0));
    setDodgeScore(0);
    setObstacles([]);
    setPlayerPos({ x: 50, y: 78 });
    setFreezeTimeLeft(0);
    setDodgeRunning(true);
  };

  return (
    <div className="mx-auto max-w-[1600px] space-y-5 p-4">
      <div className="relative overflow-hidden rounded-2xl border border-fuchsia-500/30 bg-slate-900 p-5">
        <div
          className="absolute inset-0 bg-cover bg-center opacity-25"
          style={{ backgroundImage: "url('/assets/club/bg/office.webp')" }}
        />
        <div className="relative flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <img
              src="/assets/club/girls/nicole_aniston/portrait.webp"
              alt="Nicole Aniston"
              className="h-20 w-16 rounded-xl border border-fuchsia-400/40 object-cover object-top"
            />
            <div>
              <div className="text-xs font-bold uppercase tracking-widest text-fuchsia-300">
                Assistante Personnelle · Pont Académie & Club
              </div>
              <h2 className="text-2xl font-extrabold text-white">Bureau de Nicole</h2>
              <p className="text-xs text-slate-300">
                Points d’Assistante disponibles :{' '}
                <strong className="text-fuchsia-300">{state.assistantPoints} PA</strong>
              </p>
            </div>
          </div>

          <button
            onClick={() => onNavigate('club_hub')}
            className="rounded-xl border border-white/15 bg-slate-950/70 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800"
          >
            Retour Hub
          </button>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {[
          { id: 'missions', label: 'Missions', icon: Award },
          { id: 'store', label: 'Boutique PA & Coaching', icon: Briefcase },
          { id: 'match3', label: 'Rendez-vous : Match-3', icon: Gamepad2 },
          { id: 'dodging', label: 'Rendez-vous : Esquive (Temps réel)', icon: Heart },
        ].map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.id}
              onClick={() => setTab(t.id as AssistantTab)}
              className={`flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold ${
                tab === t.id
                  ? 'bg-fuchsia-500 text-white'
                  : 'border border-white/10 bg-slate-900 text-slate-300 hover:bg-slate-800'
              }`}
            >
              <Icon className="h-4 w-4" />
              {t.label}
            </button>
          );
        })}
      </div>

      {tab === 'missions' && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {state.missions.map((m) => (
            <div
              key={m.id}
              className={`rounded-2xl border p-4 space-y-2 ${
                m.completed ? 'border-emerald-500/40 bg-emerald-500/10' : 'border-white/10 bg-slate-900/90'
              }`}
            >
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-white">{m.title}</h3>
                {m.completed ? (
                  <span className="flex items-center gap-1 text-xs font-bold text-emerald-300">
                    <CheckCircle2 className="h-4 w-4" /> Validée
                  </span>
                ) : (
                  <span className="text-xs font-bold text-fuchsia-300">
                    {m.progress}/{m.targetValue}
                  </span>
                )}
              </div>
              <p className="text-xs text-slate-300">{m.description}</p>
              <div className="text-xs font-semibold text-amber-300">
                Récompense : +{m.rewardAP} PA · +{m.rewardMoney} $
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === 'store' && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="space-y-3">
            <h3 className="text-sm font-bold uppercase tracking-wider text-fuchsia-300">
              Compétences & Tenues de Nicole (Points Assistante)
            </h3>
            {ASSISTANT_ITEMS.map((item) => {
              const cur = state.assistantItemLevels[item.id] ?? 0;
              const maxed = cur >= item.subNames.length;
              const price = item.pricesAP[cur] ?? 0;
              return (
                <div key={item.id} className="flex items-center justify-between rounded-xl border border-white/10 bg-slate-900/90 p-3.5 text-xs">
                  <div>
                    <div className="font-bold text-white text-sm">
                      {item.name} ({cur}/{item.subNames.length})
                    </div>
                    <p className="text-slate-400">{item.description}</p>
                  </div>
                  {maxed ? (
                    <span className="font-bold text-emerald-400">Max</span>
                  ) : (
                    <button
                      disabled={state.assistantPoints < price}
                      onClick={() => buyAssistantItem(item.id)}
                      className="shrink-0 rounded-lg bg-fuchsia-500 px-3 py-1.5 font-bold text-white disabled:opacity-40"
                    >
                      {item.subNames[cur]} ({price} PA)
                    </button>
                  )}
                </div>
              );
            })}
          </div>

          <div className="space-y-3">
            <h3 className="text-sm font-bold uppercase tracking-wider text-amber-300">
              Améliorations Personnelles (Mini-jeux Dates)
            </h3>
            {PERSONAL_IMPROVEMENTS.map((imp) => {
              const cur = state.personalImprovementLevels[imp.id] ?? 0;
              const maxed = cur >= imp.maxLevel;
              const mCost = imp.priceMoney[cur] ?? 0;
              const apCost = imp.priceAP[cur] ?? 0;
              return (
                <div key={imp.id} className="flex items-center justify-between rounded-xl border border-white/10 bg-slate-900/90 p-3.5 text-xs">
                  <div>
                    <div className="font-bold text-white text-sm">
                      {imp.name} ({cur}/{imp.maxLevel})
                    </div>
                    <p className="text-slate-400">{imp.description}</p>
                  </div>
                  {maxed ? (
                    <span className="font-bold text-emerald-400">Max</span>
                  ) : (
                    <button
                      disabled={state.money < mCost || state.assistantPoints < apCost}
                      onClick={() => buyPersonalImp(imp.id)}
                      className="shrink-0 rounded-lg bg-amber-400 px-3 py-1.5 font-bold text-slate-950 disabled:opacity-40"
                    >
                      {mCost}$ · {apCost} PA
                    </button>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {tab === 'match3' && (
        <div className="mx-auto max-w-lg rounded-2xl border border-fuchsia-500/30 bg-slate-900/95 p-5 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-bold text-white">Rendez-vous Match-3 avec Nicole</h3>
              <p className="text-xs text-slate-400">
                Clique deux cases adjacentes pour aligner 3 symboles identiques et gagner des PA !
              </p>
            </div>
            <button
              onClick={() => {
                setBoard(makeBoard());
                setM3Score(0);
                setM3Moves(14);
                setSelectedCell(null);
              }}
              className="rounded-lg bg-white/10 px-3 py-1.5 text-xs font-bold text-white"
            >
              Rejouer
            </button>
          </div>

          <div className="flex justify-between rounded-xl bg-slate-950/80 px-4 py-2 text-xs font-bold">
            <span className="text-fuchsia-300">Score : {m3Score}</span>
            <span className="text-amber-300">Coups restants : {m3Moves}</span>
          </div>

          <div className="grid grid-cols-6 gap-2">
            {board.map((val, idx) => (
              <button
                key={idx}
                onClick={() => handleCellClick(idx)}
                className={`flex h-12 items-center justify-center rounded-xl text-xl font-bold text-white transition ${
                  GEM_COLORS[val]
                } ${selectedCell === idx ? 'ring-4 ring-white scale-105' : 'hover:brightness-110'}`}
              >
                {GEM_SYMBOLS[val]}
              </button>
            ))}
          </div>

          {m3Moves === 0 && (
            <div className="rounded-xl bg-emerald-500/20 p-3 text-center text-xs font-bold text-emerald-300">
              Rendez-vous terminé ! Score {m3Score} → +{Math.max(8, Math.round(m3Score / 20))} Points
              d’Assistante gagnés !
            </div>
          )}
        </div>
      )}

      {tab === 'dodging' && (
        <div className="mx-auto max-w-2xl rounded-2xl border border-rose-500/30 bg-slate-900/95 p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-lg font-bold text-white">Rendez-vous Esquive (Date Game)</h3>
              <p className="text-xs text-slate-400">
                Déplace-toi (Flèches / ZQSD / Souris), attrape les cœurs ★ verts et esquive les
                regards rouges !
                {(state.personalImprovementLevels.time_freeze ?? 0) > 0 && ' · ESPACE = Gel du temps !'}
              </p>
            </div>
            <button
              onClick={startDodging}
              className="flex items-center gap-1.5 rounded-xl bg-rose-500 px-4 py-2 text-xs font-bold text-white"
            >
              <Play className="h-4 w-4" />
              {dodgeRunning ? 'Recommencer' : 'Lancer le Date'}
            </button>
          </div>

          <div className="flex justify-between rounded-xl bg-slate-950/80 px-4 py-2 text-xs font-bold">
            <span className="text-emerald-300">Score : {dodgeScore}</span>
            <span className="text-rose-300">Vies : {'♥ '.repeat(Math.max(0, dodgeHealth))}</span>
            {freezeTimeLeft > 0 && (
              <span className="flex items-center gap-1 text-sky-300">
                <Timer className="h-3.5 w-3.5" /> Gel {freezeTimeLeft.toFixed(1)}s
              </span>
            )}
          </div>

          <div
            onMouseMove={(e) => {
              if (!dodgeRunning) return;
              const rect = e.currentTarget.getBoundingClientRect();
              const x = ((e.clientX - rect.left) / rect.width) * 100;
              const y = ((e.clientY - rect.top) / rect.height) * 100;
              setPlayerPos({
                x: Math.max(8, Math.min(92, x)),
                y: Math.max(15, Math.min(90, y)),
              });
            }}
            className="relative h-80 w-full overflow-hidden rounded-xl border border-white/15 bg-slate-950 select-none"
          >
            <img
              src="/assets/club/ui/tennis_date.webp"
              alt=""
              className="absolute inset-0 h-full w-full object-cover opacity-25"
            />
            {obstacles.map((o) => (
              <div
                key={o.id}
                style={{ left: `${o.x}%`, top: `${o.y}%` }}
                className={`absolute -translate-x-1/2 -translate-y-1/2 flex h-7 w-7 items-center justify-center rounded-full text-xs font-bold shadow ${
                  o.good ? 'bg-emerald-400 text-slate-950' : 'bg-rose-600 text-white'
                }`}
              >
                {o.good ? '★' : '!'}
              </div>
            ))}
            <div
              style={{ left: `${playerPos.x}%`, top: `${playerPos.y}%` }}
              className="absolute -translate-x-1/2 -translate-y-1/2 flex h-9 w-9 items-center justify-center rounded-full border-2 border-white bg-sky-500 text-xs font-extrabold text-white shadow-lg"
            >
              <Sparkles className="h-4 w-4" />
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

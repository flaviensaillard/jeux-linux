import React, { useEffect, useState } from 'react';
import { Award, CheckCircle2, Flame, GraduationCap, Heart, Sparkles, Video } from 'lucide-react';
import { EXAM_ACTIONS } from '../../data/academyCatalog';
import { fetchGirlLocalVideos, type LocalVideoItem } from '../../engine/gameStore';
import {
  computeClubStatsFromAcademy,
  getPortraitForOpenness,
  isEligibleForGraduation,
} from '../../engine/statBridge';
import type { ExamAction, GameMode, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  selectedGirlId: string | null;
  onSelectGirlId: (id: string) => void;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
  onNavigate: (mode: GameMode) => void;
}

export const ExamRoomView: React.FC<Props> = ({
  state,
  selectedGirlId,
  onSelectGirlId,
  onUpdateState,
  onNavigate,
}) => {
  const students = state.girls.filter((g) => g.stage === 'academy');
  const activeGirl =
    students.find((g) => g.id === selectedGirlId) ?? students[0] ?? null;

  const [intensity, setIntensity] = useState<'gentle' | 'normal' | 'firm'>('normal');
  const [feedback, setFeedback] = useState<string>(
    "Sélectionne une action pédagogique ou pratique pour faire progresser l'élève.",
  );
  const [localVideos, setLocalVideos] = useState<LocalVideoItem[]>([]);
  const [showVideo, setShowVideo] = useState<boolean>(false);
  const [videoIdx, setVideoIdx] = useState<number>(0);

  useEffect(() => {
    let active = true;
    if (!activeGirl || !state.localPaths.enableLocalVideos) {
      setLocalVideos([]);
      setShowVideo(false);
      return;
    }
    fetchGirlLocalVideos(state, activeGirl, 'academy').then((list) => {
      if (!active) return;
      setLocalVideos(list);
      setVideoIdx(0);
    });
    return () => {
      active = false;
    };
  }, [activeGirl?.id, state.localPaths.enableLocalVideos]);

  if (!activeGirl) {
    return (
      <div className="mx-auto max-w-3xl p-8 text-center">
        <div className="rounded-2xl border border-white/10 bg-slate-900 p-8 space-y-4">
          <GraduationCap className="mx-auto h-12 w-12 text-sky-400" />
          <h2 className="text-xl font-bold text-white">Aucune élève inscrite actuellement</h2>
          <p className="text-sm text-slate-400">
            Explore la carte de la ville pour recruter de nouvelles filles dans la rue et les
            inscrire à Corrupted Academy.
          </p>
          <button
            onClick={() => onNavigate('academy_map')}
            className="rounded-xl bg-sky-500 px-5 py-2.5 text-sm font-bold text-slate-950"
          >
            Aller sur la Carte de la Ville
          </button>
        </div>
      </div>
    );
  }

  const assistantBonus = state.unlockedAcademyUpgradeIds.includes('upg_assistant_desk') ? 1.25 : 1;
  const intensityMul = intensity === 'gentle' ? 0.85 : intensity === 'firm' ? 1.25 : 1;
  const totalMul = assistantBonus * intensityMul;

  const handlePerformAction = (action: ExamAction) => {
    if (activeGirl.academy.tolerance < action.toleranceCost) {
      setFeedback(
        `${activeGirl.firstName} est fatiguée pour aujourd'hui (Tolérance insuffisante). Termine l'examen ou passe au lendemain !`,
      );
      return;
    }

    onUpdateState((prev) => {
      const girls = prev.girls.map((g) => {
        if (g.id !== activeGirl.id) return g;
        const nextAcademy = {
          ...g.academy,
          tolerance: Math.max(0, g.academy.tolerance - action.toleranceCost),
          arousal: Math.min(100, g.academy.arousal + Math.round(action.arousalGain * intensityMul)),
          corruption: Math.min(100, g.academy.corruption + Math.round(action.corruptionGain * totalMul)),
          naturism: Math.min(100, g.academy.naturism + Math.round(action.naturismGain * totalMul)),
          discipline: Math.min(100, g.academy.discipline + Math.round(action.disciplineGain * totalMul)),
          affection: Math.min(
            100,
            g.academy.affection +
              Math.round((action.affectionGain + (intensity === 'gentle' ? 3 : 0)) * assistantBonus),
          ),
          fame: Math.min(100, g.academy.fame + Math.round(action.fameGain * totalMul)),
          grades: Math.min(100, g.academy.grades + 5),
          shootAcceptance: Math.min(100, g.academy.shootAcceptance + 4),
          obedience: Math.min(100, g.academy.obedience + (intensity === 'firm' ? 5 : 2)),
        };
        const synced = computeClubStatsFromAcademy(nextAcademy, g.physical, g.club);
        if (action.unlocksConsent) {
          synced.consents[action.unlocksConsent] = true;
        }
        return {
          ...g,
          academy: nextAcademy,
          club: synced.club,
          consents: synced.consents,
        };
      });

      const suspicionHit = action.category === 'oral' || action.category === 'avance' ? 4 : 1;
      return {
        ...prev,
        ptaSuspicion: Math.min(100, prev.ptaSuspicion + suspicionHit),
        girls,
      };
    });

    setFeedback(
      `Action « ${action.name} » effectuée (${intensity}) : +${Math.round(
        action.corruptionGain * totalMul,
      )} Corruption, +${Math.round(action.naturismGain * totalMul)} Naturisme, +5 Notes !`,
    );
  };

  const handleFinishExam = () => {
    const bonusGrades = activeGirl.academy.arousal >= 50 ? 10 : 6;
    onUpdateState((prev) => {
      const girls = prev.girls.map((g) => {
        if (g.id !== activeGirl.id) return g;
        const nextAcademy = {
          ...g.academy,
          grades: Math.min(100, g.academy.grades + bonusGrades),
          examsCompleted: g.academy.examsCompleted + 1,
          arousal: Math.max(0, g.academy.arousal - 40),
        };
        const synced = computeClubStatsFromAcademy(nextAcademy, g.physical, g.club);
        return { ...g, academy: nextAcademy, club: synced.club, consents: synced.consents };
      });
      return {
        ...prev,
        academyPrestige: prev.academyPrestige + 3,
        money: prev.money + 180,
        girls,
        stats: { ...prev.stats, totalExamsRun: prev.stats.totalExamsRun + 1 },
        notifications: [
          {
            id: `exam-${Date.now()}`,
            time: `J${prev.day}`,
            type: 'success' as const,
            message: `Examen validé pour ${activeGirl.fullName} ! (+${bonusGrades}% Notes, +3 Prestige, +180$)`,
          },
          ...prev.notifications,
        ].slice(0, 40),
      };
    });
    setFeedback(`Examen validé pour ${activeGirl.fullName} (+${bonusGrades} Notes, +180 $, +3 Prestige) !`);
  };

  const grad = isEligibleForGraduation(activeGirl);

  return (
    <div className="mx-auto grid max-w-[1600px] grid-cols-1 gap-5 p-4 lg:grid-cols-12">
      {/* Colonne gauche : Portrait live & Jauges */}
      <div className="lg:col-span-4 space-y-4">
        <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4">
          <label className="block text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-1.5">
            Élève en cours d’examen
          </label>
          <select
            value={activeGirl.id}
            onChange={(e) => onSelectGirlId(e.target.value)}
            className="w-full rounded-xl border border-white/15 bg-slate-950 px-3 py-2 text-sm font-semibold text-white"
          >
            {students.map((s) => (
              <option key={s.id} value={s.id}>
                {s.fullName} (Corrup {s.academy.corruption}% · Notes {s.academy.grades}%)
              </option>
            ))}
          </select>

          <div className="relative mt-4 overflow-hidden rounded-xl border border-white/10 bg-slate-950">
            <img
              src="/assets/academy/bg/classroom.webp"
              alt="Salle de classe"
              className="absolute inset-0 h-full w-full object-cover opacity-35"
            />
            <div className="relative flex flex-col items-center pt-4 pb-2">
              {showVideo && localVideos[videoIdx] ? (
                <video
                  src={localVideos[videoIdx].url}
                  autoPlay
                  loop
                  controls
                  className="h-80 w-full rounded-lg bg-black object-contain"
                />
              ) : (
                <img
                  src={getPortraitForOpenness(activeGirl, 'academy')}
                  alt={activeGirl.fullName}
                  className="h-80 object-contain drop-shadow-[0_8px_25px_rgba(0,0,0,0.85)]"
                />
              )}
              {localVideos.length > 0 && (
                <div className="mt-2 flex items-center gap-2 text-[11px]">
                  <button
                    onClick={() => setShowVideo((v) => !v)}
                    className="flex items-center gap-1 rounded-lg bg-rose-500/85 px-2.5 py-1 font-bold text-white hover:bg-rose-500"
                  >
                    <Video className="h-3.5 w-3.5" />
                    {showVideo ? 'Voir portrait' : `Clip vidéo (${localVideos.length})`}
                  </button>
                  {showVideo && localVideos.length > 1 && (
                    <button
                      onClick={() => setVideoIdx((i) => (i + 1) % localVideos.length)}
                      className="rounded-lg bg-white/15 px-2.5 py-1 font-bold text-white hover:bg-white/25"
                    >
                      Suivant ({videoIdx + 1}/{localVideos.length})
                    </button>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Jauges principales */}
          <div className="mt-4 space-y-2.5 text-xs">
            {[
              { label: 'Tolérance restante', val: activeGirl.academy.tolerance, color: 'bg-emerald-500' },
              { label: 'Excitation (Arousal)', val: activeGirl.academy.arousal, color: 'bg-rose-500' },
              { label: 'Notes académiques', val: activeGirl.academy.grades, color: 'bg-sky-500' },
              { label: 'Corruption', val: activeGirl.academy.corruption, color: 'bg-fuchsia-500' },
              { label: 'Naturisme', val: activeGirl.academy.naturism, color: 'bg-amber-500' },
              { label: 'Affection', val: activeGirl.academy.affection, color: 'bg-pink-400' },
            ].map((bar) => (
              <div key={bar.label}>
                <div className="flex justify-between text-[11px] mb-1">
                  <span className="text-slate-300">{bar.label}</span>
                  <span className="font-bold text-white">{bar.val}%</span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
                  <div className={`h-full ${bar.color} transition-all`} style={{ width: `${bar.val}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Colonne centrale : Actions d'Examen */}
      <div className="lg:col-span-5 space-y-4">
        <div className="rounded-2xl border border-white/10 bg-slate-900/90 p-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-lg font-bold text-white">Salle d’Examen & Formation</h2>
              <p className="text-xs text-slate-400">
                Examens validés : {activeGirl.academy.examsCompleted} · Chaque action façonne son futur profil au Club.
              </p>
            </div>
            <div className="flex rounded-xl border border-white/10 bg-slate-950 p-1 text-xs">
              {(['gentle', 'normal', 'firm'] as const).map((lvl) => (
                <button
                  key={lvl}
                  onClick={() => setIntensity(lvl)}
                  className={`rounded-lg px-2.5 py-1 font-semibold capitalize ${
                    intensity === lvl ? 'bg-rose-500 text-white' : 'text-slate-400 hover:text-white'
                  }`}
                >
                  {lvl === 'gentle' ? 'Douce' : lvl === 'normal' ? 'Normale' : 'Ferme'}
                </button>
              ))}
            </div>
          </div>

          <div className="rounded-xl border border-rose-500/25 bg-rose-500/10 px-3 py-2 text-xs text-rose-100">
            {feedback}
          </div>

          <div className="space-y-2.5">
            {EXAM_ACTIONS.map((act) => {
              const unlocked =
                activeGirl.academy.corruption >= act.minCorruption &&
                activeGirl.academy.affection >= act.minAffection &&
                activeGirl.academy.naturism >= act.minNaturism;
              const enoughTol = activeGirl.academy.tolerance >= act.toleranceCost;

              return (
                <div
                  key={act.id}
                  className={`flex items-center justify-between gap-3 rounded-xl border p-3 ${
                    unlocked ? 'border-white/10 bg-white/5' : 'border-white/5 bg-slate-950/60 opacity-60'
                  }`}
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-bold text-white">{act.name}</span>
                      <span className="rounded bg-white/10 px-1.5 py-0.5 text-[10px] uppercase text-slate-300">
                        {act.category}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 mt-0.5">{act.description}</p>
                    <div className="mt-1 flex flex-wrap gap-2 text-[10px] text-slate-300">
                      <span>Tolérance -{act.toleranceCost}</span>
                      <span className="text-rose-300">+{act.corruptionGain} Corrup</span>
                      <span className="text-amber-300">+{act.naturismGain} Nat</span>
                      {!unlocked && (
                        <span className="text-red-300">
                          Req : Corrup {act.minCorruption}, Nat {act.minNaturism}, Aff {act.minAffection}
                        </span>
                      )}
                    </div>
                  </div>
                  <button
                    disabled={!unlocked || !enoughTol}
                    onClick={() => handlePerformAction(act)}
                    className="shrink-0 rounded-xl bg-rose-500 px-3.5 py-2 text-xs font-bold text-white hover:bg-rose-400 disabled:cursor-not-allowed disabled:bg-white/10 disabled:text-slate-500"
                  >
                    Exécuter
                  </button>
                </div>
              );
            })}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/10 pt-3">
            <button
              onClick={handleFinishExam}
              className="flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-xs font-bold text-slate-950 hover:bg-emerald-400"
            >
              <CheckCircle2 className="h-4 w-4" />
              Valider la Session d’Examen (+180 $, +Notes)
            </button>

            {grad.eligible && (
              <button
                onClick={() => onNavigate('academy_graduation')}
                className="flex items-center gap-2 rounded-xl bg-amber-400 px-4 py-2.5 text-xs font-bold text-slate-950 hover:bg-amber-300"
              >
                <Award className="h-4 w-4" />
                Diplômer pour Venus’s Club !
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Colonne droite : Aperçu en direct du Pont vers Venus's Club */}
      <div className="lg:col-span-3 space-y-4">
        <div className="rounded-2xl border border-fuchsia-500/30 bg-slate-900/90 p-4 space-y-3">
          <div className="flex items-center gap-2 text-sm font-bold text-fuchsia-300">
            <Sparkles className="h-4 w-4" />
            Projection Venus’s Club (Temps Réel)
          </div>
          <p className="text-xs text-slate-400">
            Voici les statistiques exactes que {activeGirl.firstName} aura au{' '}
            <strong className="text-rose-300">Venus’s Club</strong> une fois diplômée :
          </p>

          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className="rounded-lg bg-fuchsia-500/15 p-2">
              <div className="text-[10px] text-fuchsia-200">Ouverture</div>
              <div className="text-base font-extrabold text-white">{activeGirl.club.openness}%</div>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              <div className="text-[10px] text-slate-400">Spécialité</div>
              <div className="text-sm font-bold text-amber-300">{activeGirl.club.specialty}</div>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              Danse : <strong>{activeGirl.club.dancing}</strong>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              Pose : <strong>{activeGirl.club.posing}</strong>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              Prélim. : <strong>{activeGirl.club.foreplay}</strong>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              Oral : <strong>{activeGirl.club.oral}</strong>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              Sexe : <strong>{activeGirl.club.sex}</strong>
            </div>
            <div className="rounded-lg bg-white/5 p-2">
              Popularité : <strong>{activeGirl.club.popularity}</strong>
            </div>
          </div>

          <div className="border-t border-white/10 pt-3">
            <div className="text-[11px] font-bold text-slate-300 mb-1.5">Critères de Diplôme :</div>
            {grad.eligible ? (
              <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-300">
                <Heart className="h-4 w-4" />
                Éligible pour la Cérémonie !
              </div>
            ) : (
              <ul className="space-y-1 text-[11px] text-amber-200">
                {grad.reasons.map((r) => (
                  <li key={r}>• {r}</li>
                ))}
              </ul>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

import React, { useEffect, useState } from 'react';
import { Award, CheckCircle2, GraduationCap, Sparkles, Video } from 'lucide-react';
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
  const activeGirl = students.find((g) => g.id === selectedGirlId) ?? students[0] ?? null;

  const [intensity, setIntensity] = useState<'gentle' | 'normal' | 'firm'>('normal');
  const [feedback, setFeedback] = useState<string>(
    '« Je suis prête pour l’évaluation, Monsieur le Directeur… Par quoi commençons-nous ? »',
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
      <div className="relative flex min-h-[calc(100vh-49px)] items-center justify-center bg-black p-6">
        <img
          src="/assets/academy/bg/classroom.webp"
          alt=""
          className="absolute inset-0 h-full w-full object-cover opacity-40"
        />
        <div className="relative z-10 vn-textbox max-w-md rounded-2xl p-8 text-center space-y-4">
          <GraduationCap className="mx-auto h-12 w-12 text-sky-400" />
          <h2 className="text-xl font-black text-white">Aucune élève inscrite</h2>
          <p className="text-xs text-slate-300">
            Explore la Carte de la Ville pour recruter de nouvelles élèves !
          </p>
          <button
            onClick={() => onNavigate('academy_map')}
            className="rounded-xl bg-sky-500 px-5 py-2.5 text-xs font-black text-slate-950"
          >
            Ouvrir la Carte de la Ville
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
        `${activeGirl.firstName} est fatiguée pour aujourd’hui (Tolérance insuffisante). Valide la session ou passe au lendemain !`,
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
        return { ...g, academy: nextAcademy, club: synced.club, consents: synced.consents };
      });

      const suspicionHit = action.category === 'oral' || action.category === 'avance' ? 4 : 1;
      return {
        ...prev,
        ptaSuspicion: Math.min(100, prev.ptaSuspicion + suspicionHit),
        girls,
      };
    });

    setFeedback(
      `${action.name} (${intensity === 'gentle' ? 'douce' : intensity === 'firm' ? 'ferme' : 'normale'}) : +${Math.round(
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
    setFeedback(`Examen validé pour ${activeGirl.fullName} : +${bonusGrades} Notes, +180$, +3 Prestige !`);
  };

  const grad = isEligibleForGraduation(activeGirl);

  return (
    <div className="relative flex min-h-[calc(100vh-49px)] flex-col justify-between overflow-hidden bg-black">
      {/* Décor Salle de Classe en plein écran */}
      <img
        src="/assets/academy/bg/classroom.webp"
        alt="Salle de classe"
        className="fixed inset-0 top-12 h-[calc(100vh-48px)] w-full object-cover"
      />
      <div className="fixed inset-0 top-12 bg-gradient-to-t from-black/90 via-black/15 to-black/45" />

      {/* Rangée haute flottante : Sélecteur élève + Jauges à gauche | Projection Club à droite */}
      <div className="relative z-10 mx-auto flex w-full max-w-[1650px] items-start justify-between gap-4 p-4">
        {/* HUD Gauche compact */}
        <div className="game-glass w-64 rounded-2xl p-3.5 space-y-2.5 text-xs">
          <select
            value={activeGirl.id}
            onChange={(e) => onSelectGirlId(e.target.value)}
            className="w-full rounded-xl border border-white/20 bg-black/70 px-2.5 py-1.5 font-bold text-white"
          >
            {students.map((s) => (
              <option key={s.id} value={s.id}>
                {s.fullName}
              </option>
            ))}
          </select>

          <div className="flex rounded-lg border border-white/15 bg-black/60 p-0.5 text-[11px]">
            {(['gentle', 'normal', 'firm'] as const).map((lvl) => (
              <button
                key={lvl}
                onClick={() => setIntensity(lvl)}
                className={`flex-1 rounded-md py-1 font-bold ${
                  intensity === lvl ? 'bg-rose-600 text-white' : 'text-slate-300'
                }`}
              >
                {lvl === 'gentle' ? 'Douce' : lvl === 'normal' ? 'Normale' : 'Ferme'}
              </button>
            ))}
          </div>

          <div className="space-y-1.5">
            {[
              { label: 'Tolérance', val: activeGirl.academy.tolerance, color: 'bg-emerald-500' },
              { label: 'Excitation', val: activeGirl.academy.arousal, color: 'bg-rose-500' },
              { label: 'Notes', val: activeGirl.academy.grades, color: 'bg-sky-500' },
              { label: 'Corruption', val: activeGirl.academy.corruption, color: 'bg-fuchsia-500' },
              { label: 'Naturisme', val: activeGirl.academy.naturism, color: 'bg-amber-400' },
            ].map((bar) => (
              <div key={bar.label}>
                <div className="flex justify-between text-[10px]">
                  <span className="text-slate-300">{bar.label}</span>
                  <span className="font-bold text-white">{bar.val}%</span>
                </div>
                <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/10">
                  <div className={`h-full ${bar.color}`} style={{ width: `${bar.val}%` }} />
                </div>
              </div>
            ))}
          </div>

          {localVideos.length > 0 && (
            <div className="flex gap-1.5 pt-1">
              <button
                onClick={() => setShowVideo((v) => !v)}
                className="flex flex-1 items-center justify-center gap-1 rounded-lg bg-rose-600 py-1.5 text-[11px] font-bold text-white hover:bg-rose-500"
              >
                <Video className="h-3.5 w-3.5" />
                {showVideo ? 'Portrait' : `Clip (${localVideos.length})`}
              </button>
              {showVideo && localVideos.length > 1 && (
                <button
                  onClick={() => setVideoIdx((i) => (i + 1) % localVideos.length)}
                  className="rounded-lg bg-white/15 px-2 py-1.5 text-[11px] font-bold text-white"
                >
                  ▸
                </button>
              )}
            </div>
          )}
        </div>

        {/* HUD Droit compact : Futur Club & Critères Diplôme */}
        <div className="game-glass hidden w-64 rounded-2xl p-3.5 space-y-2 text-xs md:block">
          <div className="flex items-center gap-1.5 font-bold text-fuchsia-300">
            <Sparkles className="h-3.5 w-3.5" />
            Projection Venus’s Club
          </div>
          <div className="grid grid-cols-2 gap-1.5 text-[11px]">
            <div className="rounded bg-fuchsia-500/20 px-2 py-1 text-white">
              Ouv. <strong>{activeGirl.club.openness}%</strong>
            </div>
            <div className="rounded bg-white/10 px-2 py-1 text-amber-300 font-bold">
              {activeGirl.club.specialty}
            </div>
            <div className="rounded bg-white/5 px-2 py-1">Danse {activeGirl.club.dancing}</div>
            <div className="rounded bg-white/5 px-2 py-1">Pose {activeGirl.club.posing}</div>
            <div className="rounded bg-white/5 px-2 py-1">Oral {activeGirl.club.oral}</div>
            <div className="rounded bg-white/5 px-2 py-1">Sexe {activeGirl.club.sex}</div>
          </div>
          {grad.eligible ? (
            <button
              onClick={() => onNavigate('academy_graduation')}
              className="flex w-full items-center justify-center gap-1 rounded-xl bg-amber-400 py-2 text-xs font-black text-slate-950 hover:bg-amber-300"
            >
              <Award className="h-4 w-4" /> Diplômer maintenant !
            </button>
          ) : (
            <div className="text-[10px] text-amber-200/90">
              Diplôme : {grad.reasons.join(' · ')}
            </div>
          )}
        </div>
      </div>

      {/* Personnage taille réelle au centre devant le décor */}
      <div className="pointer-events-none fixed inset-x-0 bottom-44 top-14 z-0 flex items-end justify-center">
        {showVideo && localVideos[videoIdx] ? (
          <video
            src={localVideos[videoIdx].url}
            autoPlay
            loop
            controls
            className="pointer-events-auto h-full max-w-3xl rounded-2xl border border-white/20 bg-black object-contain shadow-2xl"
          />
        ) : (
          <img
            src={getPortraitForOpenness(activeGirl, 'academy')}
            alt={activeGirl.fullName}
            className="h-full max-h-[78vh] object-contain object-bottom drop-shadow-[0_10px_35px_rgba(0,0,0,0.95)]"
          />
        )}
      </div>

      {/* Boîte de Dialogue Ren'Py & Boutons d'Action en bas */}
      <div className="relative z-20 mx-auto mb-4 w-[96%] max-w-6xl">
        <div className="mb-1 flex items-center justify-between px-2">
          <div className="vn-namebox rounded-t-xl rounded-br-xl px-5 py-1 text-sm font-black text-white">
            {activeGirl.fullName} · Examen #{activeGirl.academy.examsCompleted + 1}
          </div>
          <button
            onClick={handleFinishExam}
            className="flex items-center gap-1.5 rounded-full bg-emerald-500 px-4 py-1 text-xs font-black text-slate-950 shadow-lg hover:bg-emerald-400"
          >
            <CheckCircle2 className="h-3.5 w-3.5" /> Valider Session (+180$)
          </button>
        </div>

        <div className="vn-textbox rounded-2xl p-4 space-y-3">
          <p className="text-sm text-slate-100">{feedback}</p>

          <div className="grid grid-cols-2 gap-2 sm:grid-cols-3 lg:grid-cols-6">
            {EXAM_ACTIONS.map((act) => {
              const unlocked =
                activeGirl.academy.corruption >= act.minCorruption &&
                activeGirl.academy.affection >= act.minAffection &&
                activeGirl.academy.naturism >= act.minNaturism;
              const enoughTol = activeGirl.academy.tolerance >= act.toleranceCost;

              return (
                <button
                  key={act.id}
                  disabled={!unlocked || !enoughTol}
                  onClick={() => handlePerformAction(act)}
                  title={
                    unlocked
                      ? `${act.description} (Tolérance -${act.toleranceCost})`
                      : `Requis : Corrup ${act.minCorruption}, Nat ${act.minNaturism}, Aff ${act.minAffection}`
                  }
                  className={`rounded-xl border px-3 py-2 text-left text-xs transition ${
                    unlocked && enoughTol
                      ? 'border-rose-400/40 bg-rose-500/20 text-white hover:bg-rose-500/35'
                      : 'cursor-not-allowed border-white/10 bg-black/50 text-slate-500'
                  }`}
                >
                  <div className="font-bold truncate">{act.name}</div>
                  <div className="text-[10px] text-rose-200/80">
                    {unlocked ? `Tol -${act.toleranceCost} · +${act.corruptionGain} Cor` : `Req Cor ${act.minCorruption}%`}
                  </div>
                </button>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

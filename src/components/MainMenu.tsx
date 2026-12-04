import React from 'react';
import {
  ArrowRight,
  Award,
  Building2,
  Compass,
  FolderCog,
  GraduationCap,
  Layers,
  Play,
  RotateCcw,
  Sparkles,
} from 'lucide-react';
import type { GameMode, UnifiedGameState } from '../types/game';

interface Props {
  state: UnifiedGameState;
  onStartOrResume: (target: GameMode) => void;
  onNewGame: () => void;
}

export const MainMenu: React.FC<Props> = ({ state, onStartOrResume, onNewGame }) => {
  const academyCount = state.girls.filter((g) => g.stage === 'academy').length;
  const alumniCount = state.girls.filter((g) => g.stage === 'alumni').length;
  const clubCount = state.girls.filter((g) => g.stage === 'club').length;

  return (
    <div className="relative min-h-screen overflow-hidden bg-slate-950">
      {/* Split atmospheric background */}
      <div className="pointer-events-none absolute inset-0 grid grid-cols-1 md:grid-cols-2 opacity-35">
        <div
          className="bg-cover bg-center"
          style={{ backgroundImage: "url('/assets/academy/bg/school_outside.webp')" }}
        />
        <div
          className="bg-cover bg-center"
          style={{ backgroundImage: "url('/assets/club/bg/main_club.webp')" }}
        />
      </div>
      <div className="pointer-events-none absolute inset-0 bg-gradient-to-b from-slate-950/75 via-slate-950/80 to-slate-950" />

      <div className="relative mx-auto flex max-w-6xl flex-col items-center px-6 py-12">
        <img
          src="/assets/club/ui/logo.webp"
          alt="Venus's Club Logo"
          className="mb-3 h-20 object-contain drop-shadow-[0_0_25px_rgba(244,63,94,0.45)]"
        />

        <div className="mb-2 inline-flex items-center gap-2 rounded-full border border-rose-500/40 bg-rose-500/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-rose-300">
          <Sparkles className="h-3.5 w-3.5" />
          Édition Unifiée · Corrupted Academy × Venus’s Club
        </div>

        <h1 className="text-center text-3xl font-extrabold tracking-tight text-white sm:text-5xl">
          De la Salle de Classe aux Néons du Club
        </h1>
        <p className="mt-3 max-w-2xl text-center text-sm text-slate-300 sm:text-base">
          Recrute dans la rue ou à l’école, forme tes élèves à{' '}
          <span className="font-semibold text-sky-300">Corrupted Academy</span>, remets-leur leur
          diplôme puis transfère-les au{' '}
          <span className="font-semibold text-rose-300">Venus’s Club</span> avec leurs stats,
          traits et GirlPacks unifiés.
        </p>

        {/* Actions principales */}
        <div className="mt-8 flex flex-wrap justify-center gap-3">
          <button
            onClick={() => onStartOrResume('academy_map')}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-sky-500 to-indigo-600 px-6 py-3.5 text-sm font-bold text-white shadow-xl shadow-sky-500/25 transition hover:scale-[1.02]"
          >
            <Play className="h-4 w-4" />
            Continuer — Académie & Ville (Jour {state.day})
          </button>

          <button
            onClick={() => onStartOrResume('club_hub')}
            className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-rose-500 to-fuchsia-600 px-6 py-3.5 text-sm font-bold text-white shadow-xl shadow-rose-500/25 transition hover:scale-[1.02]"
          >
            <Building2 className="h-4 w-4" />
            Entrer au Venus’s Club ({clubCount} recrues)
          </button>

          <button
            onClick={onNewGame}
            className="flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-5 py-3.5 text-sm font-semibold text-slate-200 hover:bg-white/10"
          >
            <RotateCcw className="h-4 w-4" />
            Nouvelle Partie
          </button>
        </div>

        {/* Cartes de présentation du pont entre les 2 jeux */}
        <div className="mt-12 grid w-full grid-cols-1 gap-5 md:grid-cols-3">
          <button
            onClick={() => onStartOrResume('academy_map')}
            className="group rounded-2xl border border-sky-500/30 bg-slate-900/80 p-5 text-left transition hover:border-sky-400 hover:bg-slate-900"
          >
            <div className="flex items-center justify-between">
              <div className="rounded-xl bg-sky-500/20 p-2.5 text-sky-300">
                <Compass className="h-6 w-6" />
              </div>
              <span className="text-xs font-semibold text-sky-300">{academyCount} élèves actives</span>
            </div>
            <h2 className="mt-4 text-lg font-bold text-white">1. Ville, Rue & Académie</h2>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
              Explore la carte (Parc, Mall, Plage, Jetée, Bar, Studio). Aborde de nouvelles filles
              dans la rue, inscris-les à l’école, vote des règles et anime les examens.
            </p>
            <div className="mt-4 flex items-center gap-1 text-xs font-semibold text-sky-300 group-hover:translate-x-1 transition">
              Ouvrir la carte <ArrowRight className="h-3.5 w-3.5" />
            </div>
          </button>

          <button
            onClick={() => onStartOrResume('academy_graduation')}
            className="group rounded-2xl border border-amber-500/30 bg-slate-900/80 p-5 text-left transition hover:border-amber-400 hover:bg-slate-900"
          >
            <div className="flex items-center justify-between">
              <div className="rounded-xl bg-amber-500/20 p-2.5 text-amber-300">
                <Award className="h-6 w-6" />
              </div>
              <span className="text-xs font-semibold text-amber-300">
                {alumniCount} en attente Club
              </span>
            </div>
            <h2 className="mt-4 text-lg font-bold text-white">2. Diplôme & Pont des Stats</h2>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
              Corruption, Naturisme, Discipline et Notes sont convertis en Ouverture, Danse, Pose,
              Oral et Actes débloqués — avec jusqu’à -100% sur leur recrutement au Club !
            </p>
            <div className="mt-4 flex items-center gap-1 text-xs font-semibold text-amber-300 group-hover:translate-x-1 transition">
              Voir la passerelle <ArrowRight className="h-3.5 w-3.5" />
            </div>
          </button>

          <button
            onClick={() => onStartOrResume('club_booths')}
            className="group rounded-2xl border border-rose-500/30 bg-slate-900/80 p-5 text-left transition hover:border-rose-400 hover:bg-slate-900"
          >
            <div className="flex items-center justify-between">
              <div className="rounded-xl bg-rose-500/20 p-2.5 text-rose-300">
                <GraduationCap className="h-6 w-6" />
              </div>
              <span className="text-xs font-semibold text-rose-300">Temps réel + Mini-jeux</span>
            </div>
            <h2 className="mt-4 text-lg font-bold text-white">3. Venus’s Club & Cabines</h2>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-400">
              Planning, Back Office (6 postes), Cabines en temps réel avec drag-and-drop et
              finishers, Politiques, Services Criminels (bouclier PTA !) et Rendez-vous avec Nicole.
            </p>
            <div className="mt-4 flex items-center gap-1 text-xs font-semibold text-rose-300 group-hover:translate-x-1 transition">
              Lancer les Cabines <ArrowRight className="h-3.5 w-3.5" />
            </div>
          </button>
        </div>

        {/* Raccourcis Studio GirlPack & Paramètres Linux */}
        <div className="mt-6 flex flex-wrap justify-center gap-3">
          <button
            onClick={() => onStartOrResume('studio_packs')}
            className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-2 text-xs font-semibold text-emerald-200 hover:bg-emerald-500/20"
          >
            <Layers className="h-4 w-4" />
            Studio GirlPacks Unifiés (Importer / Fusionner / Créer)
          </button>
          <button
            onClick={() => onStartOrResume('gallery_settings')}
            className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-4 py-2 text-xs font-semibold text-slate-300 hover:bg-white/10"
          >
            <FolderCog className="h-4 w-4" />
            Galerie, Sauvegardes & Vidéos Locales (Linux Mint)
          </button>
        </div>
      </div>
    </div>
  );
};

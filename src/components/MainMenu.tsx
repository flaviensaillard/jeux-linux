import React from 'react';
import {
  Building2,
  FolderCog,
  GraduationCap,
  Layers,
  Play,
  RotateCcw,
} from 'lucide-react';
import type { GameMode, UnifiedGameState } from '../types/game';

interface Props {
  state: UnifiedGameState;
  onStartOrResume: (target: GameMode) => void;
  onNewGame: () => void;
}

export const MainMenu: React.FC<Props> = ({ state, onStartOrResume, onNewGame }) => {
  const academyCount = state.girls.filter((g) => g.stage === 'academy').length;
  const clubCount = state.girls.filter((g) => g.stage === 'club').length;

  return (
    <div className="relative flex min-h-screen w-full overflow-hidden bg-black">
      {/* Arrière-plan immersif combinant les deux écrans d'origine */}
      <div
        className="absolute inset-0 bg-cover bg-center"
        style={{ backgroundImage: "url('/assets/academy/gui/main_menu.webp')" }}
      />
      <div
        className="absolute inset-y-0 right-0 w-1/2 bg-cover bg-center opacity-55"
        style={{
          backgroundImage: "url('/assets/club/bg/main_club.webp')",
          maskImage: 'linear-gradient(to left, rgba(0,0,0,0.95) 20%, transparent 100%)',
          WebkitMaskImage: 'linear-gradient(to left, rgba(0,0,0,0.95) 20%, transparent 100%)',
        }}
      />
      <div className="absolute inset-0 bg-gradient-to-r from-black/90 via-black/45 to-black/35" />

      {/* Colonne de menu façon Ren'Py / jeu PC */}
      <aside className="relative z-10 flex w-full max-w-md flex-col justify-between border-r border-white/10 bg-black/55 p-8 backdrop-blur-md">
        <div>
          <img
            src="/assets/club/ui/logo.webp"
            alt="Venus's Club"
            className="h-20 object-contain drop-shadow-[0_0_25px_rgba(244,63,94,0.6)]"
          />
          <div className="mt-3 text-xs font-bold uppercase tracking-[0.22em] text-rose-300">
            Corrupted Academy × Venus’s Club
          </div>
          <h1 className="mt-1 text-2xl font-black tracking-tight text-white game-text-shadow">
            Édition Unifiée
          </h1>
        </div>

        <nav className="my-8 space-y-2.5">
          <button
            onClick={() => onStartOrResume('academy_map')}
            className="group flex w-full items-center gap-3 rounded-xl border border-sky-400/40 bg-gradient-to-r from-sky-600/85 to-indigo-700/85 px-5 py-3.5 text-left text-sm font-bold text-white shadow-lg transition hover:translate-x-1 hover:from-sky-500 hover:to-indigo-600"
          >
            <Play className="h-4 w-4 fill-current" />
            <div>
              <div>Continuer — Ville & Académie</div>
              <div className="text-[11px] font-normal text-sky-100/80">
                Jour {state.day} · {academyCount} élève(s)
              </div>
            </div>
          </button>

          <button
            onClick={() => onStartOrResume('club_hub')}
            className="group flex w-full items-center gap-3 rounded-xl border border-rose-400/40 bg-gradient-to-r from-rose-600/85 to-fuchsia-700/85 px-5 py-3.5 text-left text-sm font-bold text-white shadow-lg transition hover:translate-x-1 hover:from-rose-500 hover:to-fuchsia-600"
          >
            <Building2 className="h-4 w-4" />
            <div>
              <div>Entrer au Venus’s Club</div>
              <div className="text-[11px] font-normal text-rose-100/80">
                {clubCount} fille(s) active(s) · {state.money.toLocaleString()}$
              </div>
            </div>
          </button>

          <button
            onClick={() => onStartOrResume('academy_office')}
            className="flex w-full items-center gap-3 rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-left text-sm font-semibold text-slate-100 transition hover:translate-x-1 hover:bg-white/15"
          >
            <GraduationCap className="h-4 w-4 text-sky-300" />
            <span>Bureau du Proviseur</span>
          </button>

          <button
            onClick={() => onStartOrResume('studio_packs')}
            className="flex w-full items-center gap-3 rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-left text-sm font-semibold text-slate-100 transition hover:translate-x-1 hover:bg-white/15"
          >
            <Layers className="h-4 w-4 text-amber-300" />
            <span>Studio GirlPacks</span>
          </button>

          <button
            onClick={() => onStartOrResume('gallery_settings')}
            className="flex w-full items-center gap-3 rounded-xl border border-white/15 bg-white/5 px-5 py-3 text-left text-sm font-semibold text-slate-100 transition hover:translate-x-1 hover:bg-white/15"
          >
            <FolderCog className="h-4 w-4 text-emerald-300" />
            <span>Sauvegardes, Vidéos & Alpaca</span>
          </button>

          <button
            onClick={onNewGame}
            className="flex w-full items-center gap-3 rounded-xl border border-white/10 bg-black/40 px-5 py-2.5 text-left text-xs font-semibold text-slate-300 transition hover:bg-white/10 hover:text-white"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Nouvelle Partie</span>
          </button>
        </nav>

        <div className="text-[11px] text-slate-400">
          Raccourcis : <span className="text-slate-200">Alt+P</span> Parler ·{' '}
          <span className="text-slate-200">Alt+C</span> Club ·{' '}
          <span className="text-slate-200">Alt+T</span> Triche
        </div>
      </aside>

      {/* Mise en scène personnage à droite */}
      <div className="pointer-events-none relative z-10 hidden flex-1 items-end justify-end pr-10 md:flex">
        <img
          src="/assets/academy/girls/elsa_jean/clothed.webp"
          alt="Elsa Jean"
          className="h-[88vh] object-contain object-bottom drop-shadow-[0_12px_40px_rgba(0,0,0,0.9)]"
        />
      </div>
    </div>
  );
};

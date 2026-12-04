import React, { useState } from 'react';
import { Baby, Building2, GraduationCap, HeartHandshake, Sparkles } from 'lucide-react';
import { resolveBabyChoice } from '../../engine/healthSystem';
import type { BabyCareOption, UnifiedGameState } from '../../types/game';

interface Props {
  state: UnifiedGameState;
  onUpdateState: (updater: (prev: UnifiedGameState) => UnifiedGameState) => void;
}

export const BirthChoiceModal: React.FC<Props> = ({ state, onUpdateState }) => {
  const birth = state.pendingBirths?.[0];
  const mothers = state.girls.filter((g) => g.stage === 'mother');
  const [selectedMother, setSelectedMother] = useState<string>(
    mothers[0]?.fullName ?? 'Cherie Deville',
  );

  if (!birth) return null;

  const nurseryAlreadyBuilt = state.unlockedAcademyUpgradeIds.includes('club_nursery_built');

  const handleChoose = (option: BabyCareOption) => {
    onUpdateState((prev) => {
      const next = resolveBabyChoice(
        prev,
        birth,
        option,
        option === 'academy_mothers' ? selectedMother : undefined,
      );
      return {
        ...next,
        pendingBirths: (next.pendingBirths ?? []).slice(1),
      };
    });
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
      <div className="w-full max-w-2xl rounded-2xl border border-pink-400/50 bg-slate-900 p-6 space-y-5 shadow-2xl">
        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-pink-500/20 p-3 text-pink-300">
            <Baby className="h-6 w-6" />
          </div>
          <div>
            <h2 className="text-lg font-extrabold text-white">
              Naissance — {birth.girlName} a accouché !
            </h2>
            <p className="text-xs text-slate-300">
              Père : <strong>{birth.fatherLabel}</strong> · Jour {birth.birthDay}. Elle prend 2 jours
              de récupération puis reprendra le travail avec le statut{' '}
              <strong className="text-sky-300">Lactation</strong>. Que devient le bébé ?
            </p>
          </div>
        </div>

        <div className="space-y-3 text-xs">
          {/* Option 1 : Nurserie du Club */}
          <button
            onClick={() => handleChoose('club_nursery')}
            className="w-full rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-left transition hover:bg-rose-500/20"
          >
            <div className="flex items-center justify-between font-bold text-white text-sm">
              <span className="flex items-center gap-2">
                <Building2 className="h-4 w-4 text-rose-400" />
                1. Nurserie Privée du Venus’s Club
              </span>
              <span className="text-amber-300">
                {nurseryAlreadyBuilt ? 'Déjà construite' : '450$ construction'} · 35$/jour
              </span>
            </div>
            <p className="mt-1 text-slate-300">
              L’enfant reste tout près de sa mère dans une suite sécurisée.{' '}
              <strong className="text-emerald-300">+8 Affection</strong> et{' '}
              <strong className="text-sky-300">Lactation prolongée à 21 jours</strong> !
            </p>
          </button>

          {/* Option 2 : Confié aux Mères de l'Académie */}
          <div className="rounded-xl border border-sky-500/40 bg-sky-500/10 p-4 space-y-2.5">
            <div className="flex items-center justify-between font-bold text-white text-sm">
              <span className="flex items-center gap-2">
                <GraduationCap className="h-4 w-4 text-sky-400" />
                2. Confier aux Mères de Corrupted Academy
              </span>
              <span className="text-emerald-300">10$/jour · +4 Affection</span>
            </div>
            <p className="text-slate-300">
              Une mère de l’Académie veille sur l’enfant (coût minime, +3% Suspicion PTA si sans couverture).
            </p>
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={selectedMother}
                onChange={(e) => setSelectedMother(e.target.value)}
                className="rounded-lg border border-white/15 bg-slate-950 px-3 py-1.5 text-white font-semibold"
              >
                {(mothers.length > 0
                  ? mothers.map((m) => m.fullName)
                  : ['Cherie Deville', 'Phoenix Marie', 'Penny Barber']
                ).map((name) => (
                  <option key={name} value={name}>
                    Tutrice : {name}
                  </option>
                ))}
              </select>
              <button
                onClick={() => handleChoose('academy_mothers')}
                className="rounded-lg bg-sky-500 px-4 py-1.5 font-bold text-slate-950 hover:bg-sky-400"
              >
                Confier à {selectedMother}
              </button>
            </div>
          </div>

          {/* Option 3 : Placement / Adoption VIP */}
          <button
            onClick={() => handleChoose('vip_adoption')}
            className="w-full rounded-xl border border-purple-500/40 bg-purple-500/10 p-4 text-left transition hover:bg-purple-500/20"
          >
            <div className="flex items-center justify-between font-bold text-white text-sm">
              <span className="flex items-center gap-2">
                <HeartHandshake className="h-4 w-4 text-purple-400" />
                3. Placement / Adoption VIP discrète
              </span>
              <span className="text-emerald-300">+250$ immédiat · 0$/jour</span>
            </div>
            <p className="mt-1 text-slate-300">
              Prise en charge totale via un réseau privé (aucun coût quotidien ; lactation courte de 5j, léger impact moral si faible corruption).
            </p>
          </button>
        </div>

        <div className="text-[11px] text-slate-400 flex items-center gap-1.5">
          <Sparkles className="h-3.5 w-3.5 text-amber-300" />
          Dans tous les cas, l’enfant est enregistré dans l’historique familial de {birth.girlName} et dans sa mémoire !
        </div>
      </div>
    </div>
  );
};

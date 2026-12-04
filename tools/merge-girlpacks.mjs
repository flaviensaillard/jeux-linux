#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';

const VIDEO_EXTS = new Set(['.mp4', '.webm', '.ogv', '.mkv', '.avi', '.mov', '.m4v', '.rvideo']);
const IMAGE_EXTS = new Set(['.webp', '.png', '.jpg', '.jpeg']);

function printHelp() {
  console.log(`
╔═══════════════════════════════════════════════════════════════════════╗
║  Outil de Fusion GirlPacks : Corrupted Academy × Venus's Club         ║
╚═══════════════════════════════════════════════════════════════════════╝

Fusionne en un seul dossier unifié (<out>/<actrice_id>/) les packs
téléchargés pour Corrupted Academy (CorruptedSchool) et Venus's Club
(Club-liberté), en détectant automatiquement les actrices communes.

Usage :
  node tools/merge-girlpacks.mjs [options]

Options :
  --academy <chemin>     Dossier Corrupted Academy (racine game/, girls/, ou pack seul)
  --club <chemin>        Dossier Venus's Club (racine, Girlpacks/, ou pack seul)
  --out <chemin>         Dossier de sortie (défaut : ./girlpacks)
  --videos <mode>        symlink (défaut) | copy | list-only
                           - symlink   : lie les vidéos locales sans dupliquer les Go
                           - copy      : copie les vidéos dans le dossier fusionné
                           - list-only : garde uniquement la structure + videos_fichiers.txt
  --overwrite            Écrase un fiche.json déjà présent dans --out
  --dry-run              Simule l'analyse et affiche les fusions sans rien écrire
  --help, -h             Affiche cette aide

Exemples sur Linux Mint :
  node tools/merge-girlpacks.mjs \\
    --academy "/home/anonym/Téléchargements/CorruptedSchool/game" \\
    --club "/home/anonym/Téléchargements/Club-liberté/Girlpacks" \\
    --out "./girlpacks" --videos=symlink

  # Simulation rapide avant d'écrire :
  node tools/merge-girlpacks.mjs --academy ./packs_cs --club ./packs_vc --dry-run
`);
}

function parseArgs(argv) {
  const args = {
    academy: '',
    club: '',
    out: './girlpacks',
    videos: 'symlink',
    overwrite: false,
    dryRun: false,
    help: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const cur = argv[i];
    if (cur === '--help' || cur === '-h') args.help = true;
    else if (cur === '--dry-run') args.dryRun = true;
    else if (cur === '--overwrite') args.overwrite = true;
    else if (cur.startsWith('--academy=')) args.academy = cur.slice('--academy='.length);
    else if (cur === '--academy' && argv[i + 1]) args.academy = argv[++i];
    else if (cur.startsWith('--club=')) args.club = cur.slice('--club='.length);
    else if (cur === '--club' && argv[i + 1]) args.club = argv[++i];
    else if (cur.startsWith('--out=')) args.out = cur.slice('--out='.length);
    else if (cur === '--out' && argv[i + 1]) args.out = argv[++i];
    else if (cur.startsWith('--videos=')) args.videos = cur.slice('--videos='.length);
    else if (cur === '--videos' && argv[i + 1]) args.videos = argv[++i];
  }
  return args;
}

function normalizeKey(raw) {
  return String(raw || '')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/^(hex|mod|cs|vc)_+/i, '')
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '');
}

function clamp(v, min = 0, max = 100) {
  return Math.max(min, Math.min(max, Math.round(v)));
}

function readJsonSafe(filePath) {
  try {
    const raw = fs.readFileSync(filePath, 'utf8').replace(/^\uFEFF/, '');
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function collectFilesRecursive(dir, filterFn, baseDir = dir) {
  if (!dir || !fs.existsSync(dir)) return [];
  const results = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      results.push(...collectFilesRecursive(full, filterFn, baseDir));
    } else if (filterFn(full, entry.name)) {
      results.push({ full, rel: path.relative(baseDir, full) });
    }
  }
  return results;
}

function scanAcademyPacks(academyInput) {
  const packs = [];
  if (!academyInput) return packs;
  const root = path.resolve(academyInput);
  if (!fs.existsSync(root)) {
    console.warn(`⚠️  Dossier Académie introuvable : ${root}`);
    return packs;
  }

  const candidateDirs = [];
  const checkPackDir = (dir, isMotherHint = false) => {
    const girlCfg = path.join(dir, 'girl_config.json');
    const motherCfg = path.join(dir, 'mother_config.json');
    if (fs.existsSync(girlCfg) || fs.existsSync(motherCfg)) {
      candidateDirs.push({ dir, isMother: isMotherHint || fs.existsSync(motherCfg) });
      return true;
    }
    return false;
  };

  if (!checkPackDir(root, false)) {
    const scanContainer = (container, isMotherHint) => {
      if (!fs.existsSync(container)) return;
      for (const entry of fs.readdirSync(container, { withFileTypes: true })) {
        if (entry.isDirectory()) {
          checkPackDir(path.join(container, entry.name), isMotherHint);
        }
      }
    };
    const girlsSub = path.join(root, 'girls');
    const mothersSub = path.join(root, 'mothers');
    if (fs.existsSync(girlsSub) || fs.existsSync(mothersSub)) {
      scanContainer(girlsSub, false);
      scanContainer(mothersSub, true);
    } else {
      scanContainer(root, false);
    }
  }

  for (const item of candidateDirs) {
    const cfgPath = fs.existsSync(path.join(item.dir, 'girl_config.json'))
      ? path.join(item.dir, 'girl_config.json')
      : path.join(item.dir, 'mother_config.json');
    const cfg = readJsonSafe(cfgPath);
    if (!cfg) continue;
    const manifest = readJsonSafe(path.join(item.dir, 'manifest.json'));
    const firstName = cfg.first_name || manifest?.name?.split(' ')[0] || path.basename(item.dir);
    const lastName = cfg.last_name || manifest?.name?.split(' ').slice(1).join(' ') || '';
    const fullName = `${firstName} ${lastName}`.trim();
    const key = normalizeKey(cfg.id || fullName || path.basename(item.dir));

    const fullbodyDir = path.join(item.dir, 'fullbody');
    const images = collectFilesRecursive(item.dir, (_f, name) => IMAGE_EXTS.has(path.extname(name).toLowerCase()));
    const videos = collectFilesRecursive(path.join(item.dir, 'vids'), (_f, name) =>
      VIDEO_EXTS.has(path.extname(name).toLowerCase()),
    );

    packs.push({
      key,
      id: cfg.id || key,
      firstName,
      lastName,
      fullName,
      isMother: item.isMother,
      daughterId: cfg.daughter_id,
      traits: Array.isArray(cfg.traits) ? cfg.traits : [],
      age: cfg.age,
      height: cfg.height,
      modder: cfg.modder || manifest?.modder,
      shortDescription: manifest?.short_description || '',
      dir: item.dir,
      fullbodyDir: fs.existsSync(fullbodyDir) ? fullbodyDir : null,
      images,
      videos,
    });
  }
  return packs;
}

function scanClubPacks(clubInput) {
  const packs = [];
  if (!clubInput) return packs;
  const root = path.resolve(clubInput);
  if (!fs.existsSync(root)) {
    console.warn(`⚠️  Dossier Venus's Club introuvable : ${root}`);
    return packs;
  }

  const candidateDirs = [];
  const findDescPath = (dir) => {
    const p1 = path.join(dir, 'JSON_data', 'Description.json');
    const p2 = path.join(dir, 'Description.json');
    if (fs.existsSync(p1)) return p1;
    if (fs.existsSync(p2)) return p2;
    return null;
  };

  if (findDescPath(root)) {
    candidateDirs.push(root);
  } else {
    const gpSub = path.join(root, 'Girlpacks');
    const container = fs.existsSync(gpSub) ? gpSub : root;
    for (const entry of fs.readdirSync(container, { withFileTypes: true })) {
      if (entry.isDirectory()) {
        const sub = path.join(container, entry.name);
        if (findDescPath(sub)) candidateDirs.push(sub);
      }
    }
  }

  for (const dir of candidateDirs) {
    const descPath = findDescPath(dir);
    const desc = readJsonSafe(descPath);
    if (!desc) continue;
    const name = String(desc.name || path.basename(dir)).trim();
    const key = normalizeKey(name);

    const bioCandidates = [
      path.join(dir, 'texts', 'Bio.txt'),
      path.join(dir, 'Bio.txt'),
    ];
    let bio = '';
    for (const bp of bioCandidates) {
      if (fs.existsSync(bp)) {
        bio = fs.readFileSync(bp, 'utf8').trim();
        break;
      }
    }

    const images = collectFilesRecursive(path.join(dir, 'images'), (_f, n) =>
      IMAGE_EXTS.has(path.extname(n).toLowerCase()),
    );
    const videos = collectFilesRecursive(path.join(dir, 'videos'), (_f, n) =>
      VIDEO_EXTS.has(path.extname(n).toLowerCase()),
    );

    packs.push({
      key,
      name,
      desc,
      bio,
      dir,
      images,
      videos,
    });
  }
  return packs;
}

function buildUnifiedGirl(academyPack, clubPack) {
  const fullName = clubPack?.name || academyPack?.fullName || 'Nouvelle Recrue';
  const [splitFirst, ...splitRest] = fullName.split(' ');
  const firstName = academyPack?.firstName || splitFirst || fullName;
  const lastName = academyPack?.lastName || splitRest.join(' ');
  const id = normalizeKey(academyPack?.id || fullName);

  const traitsSet = new Set(academyPack?.traits || []);
  const normEnum = (val, fallback) =>
    val ? String(val).toUpperCase().replace(/\s+/g, '_') : fallback;

  const hairFromTraits = traitsSet.has('blonde_hair')
    ? 'BLOND'
    : traitsSet.has('red_hair')
      ? 'RED'
      : traitsSet.has('black_hair')
        ? 'BLACK'
        : 'BRUNETTE';
  const eyeFromTraits = traitsSet.has('blue_eyes')
    ? 'BLUE'
    : traitsSet.has('green_eyes')
      ? 'GREEN'
      : 'BROWN';
  const bustFromTraits = traitsSet.has('big_boobs')
    ? 'BIG'
    : traitsSet.has('small_boobs')
      ? 'SMALL'
      : 'MEDIUM';
  const skinFromTraits = traitsSet.has('black')
    ? 'DARK'
    : traitsSet.has('latina')
      ? 'OLIVE'
      : 'LIGHT';

  const desc = clubPack?.desc || {};
  const physical = {
    age: Number(desc.age ?? academyPack?.age ?? (academyPack?.isMother ? 38 : 20)),
    height: Number(desc.height ?? academyPack?.height ?? 165),
    bustType: normEnum(desc.bustType, bustFromTraits),
    eyeColor: normEnum(desc.eyeColor, eyeFromTraits),
    hairColor: normEnum(desc.hairColor, hairFromTraits),
    bodyType: normEnum(desc.bodyType, 'AVERAGE'),
    skinComplexion: normEnum(desc.skinComplexion, skinFromTraits),
    traits: Array.from(
      new Set([
        ...traitsSet,
        ...(traitsSet.has('blonde_hair') ? [] : [`${normEnum(desc.hairColor, hairFromTraits).toLowerCase()}_hair`]),
        `${normEnum(desc.eyeColor, eyeFromTraits).toLowerCase()}_eyes`,
        ...(academyPack && clubPack ? ['dual_universe_pack'] : []),
      ]),
    ),
  };

  const academy = {
    affection: academyPack?.isMother ? 18 : 15,
    corruption: academyPack?.isMother ? 20 : 12,
    discipline: 22,
    fear: 14,
    intellect: 42,
    naturism: 15,
    grades: 45,
    fame: 15,
    shootProficiency: 18,
    shootAcceptance: 18,
    tolerance: 100,
    arousal: 0,
    motivation: 50,
    obedience: 24,
    examsCompleted: 0,
    daysEnrolled: academyPack ? 1 : 0,
  };

  const cOpen = Number(desc.openness ?? 0);
  const cDance = Number(desc.dancing ?? 0);
  const cPose = Number(desc.posing ?? 0);
  const cFore = Number(desc.foreplay ?? 0);
  const cOral = Number(desc.oral ?? 0);
  const cSex = Number(desc.sex ?? 0);
  const cGroup = Number(desc.group ?? 0);
  const cPop = Number(desc.popularity ?? 0);

  // Si le Description.json a des stats > 0 et pas de pack Académie, dériver les stats Académie
  if (!academyPack && clubPack && (cOpen > 0 || cDance > 0 || cPop > 0)) {
    academy.corruption = clamp(cOpen * 0.85 + cSex * 0.15);
    academy.naturism = clamp(cPose * 0.65 + cOpen * 0.35);
    academy.discipline = clamp(cDance * 0.5 + Number(desc.specialSkill ?? 3) * 5);
    academy.fame = clamp(cPop);
    academy.affection = clamp(cOpen * 0.4 + cPop * 0.3 + 20);
  }

  const openness = Math.max(
    cOpen,
    clamp(0.52 * academy.corruption + 0.28 * academy.naturism + 0.12 * academy.affection + 0.08 * academy.obedience),
  );

  const club = {
    openness,
    dancing: Math.max(cDance, clamp(0.42 * academy.discipline + 0.33 * academy.motivation + 0.25 * (100 - academy.fear))),
    posing: Math.max(cPose, clamp(0.48 * academy.naturism + 0.34 * academy.shootProficiency + 0.18 * academy.fame)),
    foreplay: Math.max(cFore, clamp(0.45 * academy.corruption + 0.3 * academy.affection + 0.25 * academy.shootAcceptance)),
    oral: Math.max(cOral, clamp(0.58 * academy.corruption + 0.22 * academy.obedience + 0.2 * academy.shootAcceptance)),
    sex: Math.max(cSex, clamp(0.64 * academy.corruption + 0.2 * academy.affection + 0.16 * academy.obedience)),
    group: Math.max(cGroup, openness >= 35 ? clamp(0.55 * academy.corruption + 0.25 * academy.fame + 0.2 * academy.naturism) : 5),
    popularity: Math.max(cPop, clamp(0.55 * academy.fame + 0.25 * academy.grades + 0.2 * academy.affection)),
    energy: 100,
    maxEnergy: 100,
    specialSkill: Number(desc.specialSkill ?? 4),
    specialty: 'DANCING',
    moneyEarned: 0,
    clientsServed: 0,
  };

  const consents = {
    doDance: Boolean(desc.doDance ?? true),
    doDanceCloser: Boolean(desc.doDanceCloser ?? openness >= 6),
    doDanceTopless: Boolean(desc.doDanceTopless ?? openness >= 12),
    doPoseNaked: Boolean(desc.doPoseNaked ?? openness >= 18),
    doSoloFingering: Boolean(desc.doSoloFingering ?? openness >= 24),
    doToysMasturbation: Boolean(desc.doToysMasturbation ?? openness >= 30),
    doHandjob: Boolean(desc.doHandjob ?? openness >= 34),
    doFootjob: Boolean(desc.doFootjob ?? openness >= 40),
    doTitsjob: Boolean(desc.doTitsjob ?? openness >= 45),
    doBlowjob: Boolean(desc.doBlowjob ?? openness >= 50),
    doDeepthroat: Boolean(desc.doDeepthroat ?? openness >= 56),
    doFacefuck: Boolean(desc.doFacefuck ?? openness >= 62),
    doFacingVaginal: Boolean(desc.doFacingVaginal ?? openness >= 66),
    doBackVaginal: Boolean(desc.doBackVaginal ?? openness >= 72),
    doAnal: Boolean(desc.doAnal ?? openness >= 78),
    doThreesome: Boolean(desc.doThreesome ?? openness >= 83),
    doFoursome: Boolean(desc.doFoursome ?? openness >= 88),
    doOrgy: Boolean(desc.doOrgy ?? openness >= 94),
    doBodyCumshot: Boolean(desc.doBodyCumshot ?? openness >= 35),
    doTitsCumshot: Boolean(desc.doTitsCumshot ?? openness >= 45),
    doFacial: Boolean(desc.doFacial ?? openness >= 50),
    doSwallow: Boolean(desc.doSwallow ?? openness >= 60),
    doCreampie: Boolean(desc.doCreampie ?? openness >= 72),
    doAnalCreampie: Boolean(desc.doAnalCreampie ?? openness >= 83),
    doThreesomeFinish: Boolean(desc.doThreesomeFinish ?? openness >= 88),
    doGroupFinish: Boolean(desc.doGroupFinish ?? openness >= 94),
  };

  const bio =
    clubPack?.bio ||
    academyPack?.shortDescription ||
    `${fullName} — fiche unifiée générée par merge-girlpacks.`;

  const stage = academyPack?.isMother
    ? 'mother'
    : academyPack
      ? 'academy'
      : 'street';

  return {
    id,
    firstName,
    lastName,
    fullName,
    origin: academyPack && clubPack ? 'custom_pack' : academyPack ? 'corrupted_school' : 'club_liberte',
    stage,
    bio,
    physical,
    academy,
    club,
    consents,
    portraits: {
      clothed: `/assets/academy/girls/elsa_jean/clothed.webp`,
    },
    moneyCost: Number(desc.moneyCost ?? 800),
    reputationCost: Number(desc.reputationCost ?? 0),
    influenceCost: Number(desc.influenceCost ?? 0),
    connectionCost: Number(desc.connectionCost ?? 0),
    inLottery: Boolean(desc.inLottery ?? false),
    revealedInScrambled: Boolean(academyPack),
    schedule: { morning: 'rest', evening: 'work', night: 'rest' },
    backOfficeRole: 'none',
    equippedCostumeId: null,
    alumniDiscountApplied: false,
    lessonsTakenToday: 0,
    ...(academyPack?.daughterId ? { daughterId: academyPack.daughterId } : {}),
    videoFolderAcademy: 'videos/academy',
    videoFolderClub: 'videos/club',
    diskFolder: id,
  };
}

function linkOrCopyFile(src, dest, mode) {
  fs.mkdirSync(path.dirname(dest), { recursive: true });
  if (fs.existsSync(dest)) fs.rmSync(dest, { force: true });
  if (mode === 'symlink') {
    fs.symlinkSync(src, dest);
  } else if (mode === 'copy') {
    fs.copyFileSync(src, dest);
  }
}

function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || (!args.academy && !args.club)) {
    printHelp();
    process.exit(args.help ? 0 : 1);
  }
  if (!['symlink', 'copy', 'list-only'].includes(args.videos)) {
    console.error(`❌ Mode --videos invalide : ${args.videos} (attendu : symlink | copy | list-only)`);
    process.exit(1);
  }

  const academyPacks = scanAcademyPacks(args.academy);
  const clubPacks = scanClubPacks(args.club);

  const byKey = new Map();
  for (const ap of academyPacks) {
    byKey.set(ap.key, { academy: ap, club: null });
  }
  for (const cp of clubPacks) {
    if (byKey.has(cp.key)) {
      byKey.get(cp.key).club = cp;
    } else {
      byKey.set(cp.key, { academy: null, club: cp });
    }
  }

  const outRoot = path.resolve(args.out);
  let mergedCount = 0;
  let academyOnlyCount = 0;
  let clubOnlyCount = 0;
  let skippedCount = 0;

  console.log(`\n🔎 Scan terminé : ${academyPacks.length} pack(s) Académie, ${clubPacks.length} pack(s) Club.`);
  console.log(`📁 Sortie : ${outRoot} | Vidéos : ${args.videos} | Dry-run : ${args.dryRun ? 'OUI' : 'NON'}\n`);

  for (const [key, pair] of byKey.entries()) {
    const kind =
      pair.academy && pair.club
        ? 'FUSIONNÉ (Academy + Club)'
        : pair.academy
          ? 'ACADEMY SEUL'
          : 'CLUB SEUL';
    if (pair.academy && pair.club) mergedCount++;
    else if (pair.academy) academyOnlyCount++;
    else clubOnlyCount++;

    const vidCount = (pair.academy?.videos.length || 0) + (pair.club?.videos.length || 0);
    const imgCount = (pair.academy?.images.length || 0) + (pair.club?.images.length || 0);
    console.log(`  • [${kind}] ${key} — ${imgCount} image(s), ${vidCount} vidéo(s)`);

    if (args.dryRun) continue;

    const girl = buildUnifiedGirl(pair.academy, pair.club);
    const targetDir = path.join(outRoot, girl.id);
    const portraitsDir = path.join(targetDir, 'portraits');
    fs.mkdirSync(path.join(portraitsDir, 'academy'), { recursive: true });
    fs.mkdirSync(path.join(portraitsDir, 'club'), { recursive: true });
    fs.mkdirSync(path.join(targetDir, 'videos', 'academy'), { recursive: true });
    fs.mkdirSync(path.join(targetDir, 'videos', 'club'), { recursive: true });

    // 1. Copier les portraits Academy (fullbody prioritaires + sous-dossier academy/)
    if (pair.academy) {
      if (pair.academy.fullbodyDir) {
        for (const f of fs.readdirSync(pair.academy.fullbodyDir)) {
          const src = path.join(pair.academy.fullbodyDir, f);
          if (fs.statSync(src).isFile() && IMAGE_EXTS.has(path.extname(f).toLowerCase())) {
            fs.copyFileSync(src, path.join(portraitsDir, f.toLowerCase()));
          }
        }
      }
      for (const img of pair.academy.images) {
        const dest = path.join(portraitsDir, 'academy', img.rel);
        fs.mkdirSync(path.dirname(dest), { recursive: true });
        fs.copyFileSync(img.full, dest);
      }
    }

    // 2. Copier les portraits Club (les portraits principaux à la racine de portraits/, le reste dans portraits/club/)
    if (pair.club) {
      const keyClubNames = new Set([
        'portrait',
        'portrait25',
        'portrait50',
        'portrait75',
        'portrait100',
        'portrait_small',
      ]);
      for (const img of pair.club.images) {
        const baseName = path.basename(img.full).toLowerCase();
        const stem = baseName.replace(/\.(webp|png|jpe?g)$/i, '');
        if (keyClubNames.has(stem)) {
          fs.copyFileSync(img.full, path.join(portraitsDir, baseName));
        } else {
          const dest = path.join(portraitsDir, 'club', img.rel);
          fs.mkdirSync(path.dirname(dest), { recursive: true });
          fs.copyFileSync(img.full, dest);
        }
      }
    }

    // 3. Gérer les vidéos (toujours générer videos_fichiers.txt, puis symlink/copy/list-only)
    const videoListLines = [];
    if (pair.academy && pair.academy.videos.length > 0) {
      const acadVidDir = path.join(targetDir, 'videos', 'academy');
      fs.mkdirSync(acadVidDir, { recursive: true });
      for (const v of pair.academy.videos) {
        videoListLines.push(`videos/academy/${v.rel}`);
        if (args.videos !== 'list-only') {
          linkOrCopyFile(v.full, path.join(acadVidDir, v.rel), args.videos);
        }
      }
    }
    if (pair.club && pair.club.videos.length > 0) {
      const clubVidDir = path.join(targetDir, 'videos', 'club');
      fs.mkdirSync(clubVidDir, { recursive: true });
      for (const v of pair.club.videos) {
        videoListLines.push(`videos/club/${v.rel}`);
        if (args.videos !== 'list-only') {
          linkOrCopyFile(v.full, path.join(clubVidDir, v.rel), args.videos);
        }
      }
    }
    if (videoListLines.length > 0) {
      fs.writeFileSync(
        path.join(targetDir, 'videos_fichiers.txt'),
        videoListLines.sort().join('\n') + '\n',
        'utf8',
      );
    }

    // 4. Écrire fiche.json unifié
    const fichePath = path.join(targetDir, 'fiche.json');
    if (fs.existsSync(fichePath) && !args.overwrite) {
      skippedCount++;
      console.log(`    ↳ fiche.json déjà présent (conservé ; ajoutez --overwrite pour écraser)`);
    } else {
      const payload = {
        format: 'corrupted-club-unified-v2',
        mergedAt: new Date().toISOString(),
        sources: {
          academyDir: pair.academy?.dir || null,
          clubDir: pair.club?.dir || null,
        },
        note: 'Modifiez librement age, height (cm), eyeColor, hairColor, bustType, bodyType, skinComplexion, traits, bio, etc. puis rechargez dans le jeu.',
        girl,
      };
      fs.writeFileSync(fichePath, JSON.stringify(payload, null, 2), 'utf8');
    }
  }

  console.log(`\n✅ Résumé : ${mergedCount} fusionnée(s), ${academyOnlyCount} Académie seule(s), ${clubOnlyCount} Club seul(s).`);
  if (skippedCount > 0) {
    console.log(`ℹ️  ${skippedCount} fiche(s) déjà existante(s) conservée(s) (utilisez --overwrite pour les regénérer).`);
  }
}

main();

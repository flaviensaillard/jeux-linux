init -2 python:
    PHASES = ["Matin", "Après-midi", "Soir", "Nuit"]

    CITY_LOCS = [
        {"id": "home", "name": "Maison (Chambre)", "bg": "academy/bg/bedroom.webp", "px": 1440, "py": 330, "color": "#6366f1", "desc": "Se reposer / dormir pour passer à la journée suivante."},
        {"id": "beach", "name": "Plage Dorée", "bg": "academy/bg/beach.webp", "px": 240, "py": 250, "color": "#f59e0b", "desc": "Profils à l'aise en maillot (Naturisme élevé)."},
        {"id": "pier", "name": "La Jetée", "bg": "academy/bg/pier.webp", "px": 190, "py": 490, "color": "#06b6d4", "desc": "Étudiantes et voyageuses au bord de l'eau."},
        {"id": "park", "name": "Parc Central", "bg": "academy/bg/park.webp", "px": 500, "py": 740, "color": "#10b981", "desc": "Promenade idéale pour recruter de futures élèves."},
        {"id": "mall", "name": "Centre Commercial", "bg": "academy/bg/mall.webp", "px": 840, "py": 380, "color": "#d946ef", "desc": "Boutiques de cadeaux et rencontres faciles."},
        {"id": "bar", "name": "Le Velvet Bar", "bg": "academy/bg/bar.webp", "px": 1030, "py": 580, "color": "#9333ea", "desc": "Ambiance nocturne : forte Ouverture pour le Club."},
        {"id": "shoot_studio", "name": "Studio Photo", "bg": "academy/bg/shoot_studio.webp", "px": 1300, "py": 150, "color": "#ec4899", "desc": "Séances photo pour monter Notoriété & Pose."},
        {"id": "academy", "name": "Corrupted Academy", "bg": "academy/bg/school_outside.webp", "px": 1610, "py": 490, "color": "#0ea5e9", "desc": "Bureau du Directeur, Règles PTA, Sponsors et Diplômes."},
    ]

    ## Les 26 vraies Politiques de Venus's Club
    CLUB_POLICIES_LIST = [
        {"id": "dance", "name": "Danse standard", "cat": "dance", "consent": "doDance", "cost": 0, "minOpen": 0, "desc": "Autorise les danses classiques en cabine."},
        {"id": "dance_closer", "name": "Danse rapprochée", "cat": "dance", "consent": "doDanceCloser", "cost": 1000, "minOpen": 6, "desc": "Autorise les danses très proches des clients."},
        {"id": "dance_topless", "name": "Danse topless", "cat": "dance", "consent": "doDanceTopless", "cost": 2000, "minOpen": 11, "desc": "Autorise la danse seins nus en cabine."},
        {"id": "pose_naked", "name": "Pose nue", "cat": "pose", "consent": "doPoseNaked", "cost": 2000, "minOpen": 17, "desc": "Autorise les poses intégralement nues."},
        {"id": "solo_fingering", "name": "Caresse solo", "cat": "pose", "consent": "doSoloFingering", "cost": 3000, "minOpen": 22, "desc": "Autorise les caresses intimes en solo."},
        {"id": "toys_masturbation", "name": "Accessoires / Jouets", "cat": "pose", "consent": "doToysMasturbation", "cost": 4000, "minOpen": 28, "desc": "Autorise l'utilisation de jouets intimes."},
        {"id": "handjob", "name": "Handjob", "cat": "foreplay", "consent": "doHandjob", "cost": 3000, "minOpen": 33, "desc": "Autorise les préliminaires manuels."},
        {"id": "body_cumshot", "name": "Finition Corps", "cat": "finisher", "consent": "doBodyCumshot", "cost": 4000, "minOpen": 33, "desc": "Débloque le finisher sur le corps."},
        {"id": "footjob", "name": "Footjob", "cat": "foreplay", "consent": "doFootjob", "cost": 4000, "minOpen": 39, "desc": "Autorise les préliminaires avec les pieds."},
        {"id": "titsjob", "name": "Titsjob", "cat": "foreplay", "consent": "doTitsjob", "cost": 5000, "minOpen": 44, "desc": "Autorise les préliminaires avec la poitrine."},
        {"id": "tits_cumshot", "name": "Finition Poitrine", "cat": "finisher", "consent": "doTitsCumshot", "cost": 4000, "minOpen": 44, "desc": "Débloque le finisher sur la poitrine."},
        {"id": "blowjob", "name": "Oral (Fellation)", "cat": "oral", "consent": "doBlowjob", "cost": 4000, "minOpen": 50, "desc": "Autorise les prestations orales en cabine."},
        {"id": "facial", "name": "Finition Visage", "cat": "finisher", "consent": "doFacial", "cost": 3000, "minOpen": 50, "desc": "Débloque le finisher facial."},
        {"id": "deepthroat", "name": "Gorge profonde", "cat": "oral", "consent": "doDeepthroat", "cost": 5000, "minOpen": 55, "desc": "Autorise les prestations orales intenses."},
        {"id": "facefuck", "name": "Oral rythmé", "cat": "oral", "consent": "doFacefuck", "cost": 6000, "minOpen": 61, "desc": "Autorise la variante orale dynamique."},
        {"id": "swallow", "name": "Finition Orale (Swallow)", "cat": "finisher", "consent": "doSwallow", "cost": 4000, "minOpen": 61, "desc": "Débloque le finisher oral complet."},
        {"id": "facing_vaginal", "name": "Vaginal (Face à face)", "cat": "sex", "consent": "doFacingVaginal", "cost": 5000, "minOpen": 66, "desc": "Autorise les rapports de face en cabine."},
        {"id": "back_vaginal", "name": "Vaginal (De dos)", "cat": "sex", "consent": "doBackVaginal", "cost": 6000, "minOpen": 72, "desc": "Autorise les rapports de dos en cabine."},
        {"id": "creampie", "name": "Finition Interne", "cat": "finisher", "consent": "doCreampie", "cost": 5000, "minOpen": 72, "desc": "Débloque le finisher interne (risque grossesse)."},
        {"id": "anal", "name": "Anal", "cat": "sex", "consent": "doAnal", "cost": 6000, "minOpen": 77, "desc": "Autorise les prestations anales en cabine."},
        {"id": "threesome", "name": "Trio (Threesome)", "cat": "group", "consent": "doThreesome", "cost": 6000, "minOpen": 83, "desc": "Autorise les prestations en trio."},
        {"id": "anal_creampie", "name": "Finition Anal Interne", "cat": "finisher", "consent": "doAnalCreampie", "cost": 6000, "minOpen": 83, "desc": "Débloque le finisher anal interne."},
        {"id": "foursome", "name": "Quatuor (Foursome)", "cat": "group", "consent": "doFoursome", "cost": 7000, "minOpen": 89, "desc": "Autorise les séances à 4 en cabine VIP."},
        {"id": "threesome_finish", "name": "Finition Double", "cat": "finisher", "consent": "doThreesomeFinish", "cost": 7000, "minOpen": 89, "desc": "Débloque le finisher spécial trio."},
        {"id": "orgy", "name": "Orgie VIP", "cat": "group", "consent": "doOrgy", "cost": 8000, "minOpen": 94, "desc": "Autorise les événements de groupe complets."},
        {"id": "group_finish", "name": "Finition Groupe", "cat": "finisher", "consent": "doGroupFinish", "cost": 15000, "minOpen": 94, "desc": "Débloque le finisher de groupe."},
    ]

    ## Les 9 vraies Améliorations du Club
    CLUB_IMPROVEMENTS_LIST = [
        {"id": "new_booths", "name": "Nouvelles Cabines", "max": 4, "prices": [500, 2000, 5000, 10000], "subs": ["3e Cabine", "4e Cabine", "5e Cabine", "6e Cabine"], "effect": "+1 cabine active en simultané."},
        {"id": "bar", "name": "Bar & Serveuses", "max": 5, "prices": [300, 2500, 5000, 8000, 15000], "subs": ["Barmaids", "Sexy barmaids", "Naked barmaids", "Slutty barmaids", "Service auto"], "effect": "+15% bonus boissons (niv 5 : service automatique)."},
        {"id": "security", "name": "Sécurité du Club", "max": 4, "prices": [800, 2000, 5000, 10000], "subs": ["Sécurité std", "Sécurité sexy", "Sécurité nue", "Sécurité élite"], "effect": "Protège contre Police & réduit le risque juridique."},
        {"id": "advertisements", "name": "Publicité", "max": 4, "prices": [750, 3000, 6000, 10000], "subs": ["Néon", "Flyers", "Campagne web", "Show live"], "effect": "+12% Réputation & clients plus fortunés."},
        {"id": "lounge", "name": "Salon Privé (Lounge)", "max": 5, "prices": [750, 4000, 8000, 15000, 20000], "subs": ["Salon", "Confort", "Avancé", "VIP", "Ultime"], "effect": "Permet d'entraîner les filles chaque jour."},
        {"id": "dressing_room", "name": "Loges & Repos", "max": 5, "prices": [1000, 2500, 6000, 10000, 15000], "subs": ["Coussins", "Fauteuils", "Canapés", "Suites", "Massages"], "effect": "+10 énergie récupérée par phase de repos."},
        {"id": "maid", "name": "Femmes de chambre", "max": 5, "prices": [750, 3000, 6000, 12000, 20000], "subs": ["Maids", "Sexy maids", "Naked maids", "Service maids", "Maid-sluts"], "effect": "-12% perte d'énergie par client."},
        {"id": "secretary", "name": "Secrétariat Club", "max": 4, "prices": [750, 2500, 5000, 10000], "subs": ["Secrétaire", "Sexy sec.", "Nue", "Experte"], "effect": "+Connexions & Réputation."},
        {"id": "broker", "name": "Réseau Power Broker", "max": 1, "prices": [1500], "subs": ["Accès Broker"], "effect": "Débloque le Power Broker & les placements financiers."},
    ]

    ## Les 6 Postes Back-Office
    BACKOFFICE_ROLES = [
        {"id": "none", "name": "En Cabine (Service)", "desc": "Travaille directement avec les clients en cabine."},
        {"id": "advertising", "name": "Publicité & Promo", "desc": "+Réputation et attire plus de clients VIP chaque jour."},
        {"id": "morale", "name": "Loges & Moral", "desc": "Soigne les tensions et +12 énergie à toute l'équipe."},
        {"id": "bar", "name": "Gestion du Bar", "desc": "+250$/jour de ventes de cocktails + service bar."},
        {"id": "accounting", "name": "Comptabilité VIP", "desc": "+15% sur tous les revenus du Club."},
        {"id": "training", "name": "Entraînement", "desc": "+4 Ouverture & +4 Endurance aux recrues."},
    ]

    ## Costumes Garde-Robe
    CLUB_COSTUMES_LIST = [
        {"id": "costume_earnings", "name": "Bunny / Cosplay VIP", "cost": 1200, "bonus": "+25% gains en cabine"},
        {"id": "costume_rep", "name": "Bikini / Wet Shirt", "cost": 1200, "bonus": "+30% Réputation & Connexions"},
        {"id": "costume_energy", "name": "Hôtesse / Pilote", "cost": 1400, "bonus": "-25% fatigue en cabine"},
        {"id": "costume_skill", "name": "Écolière / Cheerleader", "cost": 1500, "bonus": "+40% progression compétences"},
        {"id": "costume_all", "name": "Tenue Ultime VIP", "cost": 4500, "bonus": "Cumule tous les bonus"},
    ]

    ## Services Crime & Power Broker
    CRIME_SERVICES_LIST = [
        {"id": "auto_drinks", "name": "Livraison Express (Boissons)", "cost": 1200, "fee": 120, "help": "drink", "desc": "Sert automatiquement les verres demandés en cabine."},
        {"id": "auto_cigs", "name": "Livraison Express (Cigarettes)", "cost": 1200, "fee": 100, "help": "cigarettes", "desc": "Fournit automatiquement les cigarettes en cabine."},
        {"id": "auto_condoms", "name": "Distributeur Discret (Préservatifs)", "cost": 1500, "fee": 130, "help": "condoms", "desc": "Répond automatiquement aux demandes de protection."},
        {"id": "auto_drugs", "name": "Stimulants VIP", "cost": 2500, "fee": 220, "help": "drugs", "desc": "Sert automatiquement les stimulants VIP en cabine."},
        {"id": "pta_shield", "name": "Couverture Police & PTA", "cost": 2200, "fee": 180, "help": None, "desc": "Réduit la suspicion PTA de -12/jour (Synergie Académie)."},
        {"id": "patronage", "name": "Parrainage Syndicat Mafia", "cost": 3000, "fee": 250, "help": None, "desc": "+35% gains avec les clients Mafia."},
        {"id": "negotiator", "name": "Négociateur", "cost": 3500, "fee": 200, "help": None, "desc": "Permet aux filles d'accepter des actes un cran au-dessus."},
        {"id": "coach", "name": "Coach Privé", "cost": 4000, "fee": 300, "help": None, "desc": "+20% sur tous les revenus en cabine."},
    ]

    ## Règles & Améliorations Corrupted Academy
    ACADEMY_RULES_LIST = [
        {"id": "rule_max_girls_1", "name": "Capacité d'accueil +3", "cost": 200, "reqPres": 0, "cor": 0, "nat": 0, "pta": 2, "desc": "Agrandit l'accueil de l'académie."},
        {"id": "rule_tuition_1", "name": "Frais de scolarité majorés", "cost": 350, "reqPres": 15, "cor": 0, "nat": 0, "pta": 4, "desc": "+120$/jour par élève inscrite."},
        {"id": "rule_skirt_short", "name": "Uniforme : Jupes courtes", "cost": 400, "reqPres": 10, "cor": 6, "nat": 8, "pta": 8, "desc": "+8 Naturisme & +6 Corruption pour toutes."},
        {"id": "rule_photo_club", "name": "Atelier Photo & Modèle Nu", "cost": 800, "reqPres": 15, "cor": 8, "nat": 12, "pta": 10, "desc": "Booste les shootings et débloque Pose Nue."},
        {"id": "rule_topless_gym", "name": "Sport : Tenue Topless", "cost": 900, "reqPres": 20, "cor": 10, "nat": 14, "pta": 14, "desc": "+14 Naturisme & +10 Corruption pour toutes."},
        {"id": "rule_sex_ed", "name": "Cours pratique : Éducation intime", "cost": 1200, "reqPres": 25, "cor": 15, "nat": 8, "pta": 18, "desc": "+15 Corruption & débloque actions avancées en classe."},
        {"id": "rule_night_classes", "name": "Cours du Soir & Passerelle Club", "cost": 1800, "reqPres": 35, "cor": 12, "nat": 10, "pta": 15, "desc": "Relie directement l'Académie au Venus's Club."},
    ]

    ACADEMY_SPONSORS_LIST = [
        {"id": "sp_bar", "name": "Le Velvet Bar", "pay": 450, "rep": 3, "reqPres": 15, "desc": "Verse 450$/semaine et envoie des clients VIP au Club."},
        {"id": "sp_boutique", "name": "Boutique Lingerie Chic", "pay": 650, "rep": 5, "reqPres": 25, "desc": "Verse 650$/semaine et réduit le coût des costumes."},
        {"id": "sp_studio", "name": "Studio Prestige Media", "pay": 1100, "rep": 8, "reqPres": 40, "desc": "Verse 1100$/semaine et booste la notoriété."},
    ]

    ## 7 vraies Actions d'Examen / Cours en Salle de Classe
    EXAM_ACTIONS_LIST = [
        {"id": "quiz", "name": "💬 Interrogation & Encouragements", "minCor": 0, "minAff": 0, "tol": 8, "arousal": 4, "grades": 10, "cor": 2, "nat": 2, "aff": 8, "obe": 6, "reply": "Merci Directeur, j'ai bien révisé cette leçon !"},
        {"id": "uniform", "name": "👗 Inspection de l'uniforme", "minCor": 0, "minAff": 0, "tol": 12, "arousal": 10, "grades": 6, "cor": 6, "nat": 8, "aff": 2, "obe": 8, "reply": "Vous trouvez que ma tenue est conforme aux règles ?"},
        {"id": "topless_pose", "name": "🔥 Exercice de posture dénudée", "minCor": 15, "minAff": 5, "tol": 18, "arousal": 16, "grades": 4, "cor": 8, "nat": 14, "aff": 3, "obe": 5, "reply": "C'est gênant devant le tableau... mais je m'y habitue."},
        {"id": "massage", "name": "💆 Massage & Relâchement", "minCor": 20, "minAff": 15, "tol": 16, "arousal": 22, "grades": 4, "cor": 10, "nat": 6, "aff": 10, "obe": 4, "reply": "Mmmh... vos mains me détendent vraiment."},
        {"id": "hand_training", "name": "✋ Travaux pratiques : Contact manuel", "minCor": 35, "minAff": 15, "tol": 24, "arousal": 28, "grades": 5, "cor": 14, "nat": 8, "aff": 4, "obe": 6, "reply": "Comme ça ? Dites-moi si je m'améliore..."},
        {"id": "oral_exam", "name": "💋 Examen Oral Spécialisé", "minCor": 50, "minAff": 20, "tol": 30, "arousal": 34, "grades": 6, "cor": 16, "nat": 10, "aff": 5, "obe": 7, "reply": "J'espère mériter une excellente note pour cet oral."},
        {"id": "full_practical", "name": "👑 Évaluation Finale Complète", "minCor": 65, "minAff": 25, "tol": 35, "arousal": 40, "grades": 8, "cor": 18, "nat": 12, "aff": 6, "obe": 8, "reply": "Je suis prête pour le diplôme et pour le Venus's Club !"},
    ]

    ## Missions de Nicole (Assistante)
    NICOLE_MISSIONS_LIST = [
        {"id": "m_clients", "name": "Servir 10 clients en cabine", "target": 10, "stat": "clientsServed", "rewardMoney": 600, "rewardAP": 15},
        {"id": "m_exams", "name": "Donner 5 cours / examens", "target": 5, "stat": "examsDone", "rewardMoney": 450, "rewardAP": 12},
        {"id": "m_grad", "name": "Diplômer 1 élève vers le Club", "target": 1, "stat": "graduatedCount", "rewardMoney": 900, "rewardAP": 20},
        {"id": "m_policies", "name": "Débloquer 5 politiques du Club", "target": 5, "stat": "policiesCount", "rewardMoney": 700, "rewardAP": 18},
    ]

    UBUY_ITEMS_LIST = [
        {"id": "gift_flowers", "name": "Bouquet & Chocolats", "cost": 120, "aff": 12, "cor": 0, "nat": 0, "desc": "+12 Affection sur la fille choisie."},
        {"id": "gift_lingerie", "name": "Coffret Lingerie Fine", "cost": 280, "aff": 6, "cor": 10, "nat": 10, "desc": "+10 Corruption, +10 Naturisme, +6 Affection."},
        {"id": "gift_toy", "name": "Accessoire Privé VIP", "cost": 450, "aff": 4, "cor": 16, "nat": 12, "desc": "+16 Corruption, +12 Naturisme (prépare aux actes avancés)."},
    ]

    ACADEMY_UPGRADES_LIST = [
        {"id": "acad_class", "name": "Rénovation Salle de Classe", "cost": 600, "pres": 8, "desc": "+8 Prestige & cours collectifs plus efficaces."},
        {"id": "acad_gym", "name": "Gymnase & Vestiaires Ouverts", "cost": 900, "pres": 10, "desc": "+10 Prestige & +6 Naturisme pour toutes les élèves."},
        {"id": "acad_studio", "name": "Studio Photo Académique", "cost": 1200, "pres": 12, "desc": "+12 Prestige & shootings rémunérés."},
        {"id": "acad_lounge", "name": "Salon VIP des Mères (PTA)", "cost": 1400, "pres": 10, "desc": "+10 Prestige & -15 suspicion PTA."},
    ]

    PERSONAL_UPGRADES_LIST = [
        {"id": "pers_charisma", "name": "Charisme & Éloquence", "cost": 500, "desc": "+5 Affection bonus lors de chaque interaction."},
        {"id": "pers_stamina", "name": "Endurance du Directeur", "cost": 700, "desc": "Réduit de 20%% le coût en Tolérance lors des examens."},
        {"id": "pers_reputation", "name": "Réseau Mondain", "cost": 1000, "desc": "+10 Prestige Académie & +10 Réputation Club."},
    ]

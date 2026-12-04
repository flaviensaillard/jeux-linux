init -2 python:
    WEEKDAYS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
    PHASES = ["Matin (08:00)", "École / Journée (12:00)", "Après-midi (16:00)", "Soir (20:00)", "Nuit (23:00)"]

    CITY_LOCS = [
        {"id": "home", "name": "Maison (Chambre)", "bg": "academy/bg/bedroom.webp", "px": 1440, "py": 330, "desc": "Dormir jusqu'au lendemain, gérer les appels & visites à domicile."},
        {"id": "beach", "name": "Plage Dorée", "bg": "academy/bg/beach.webp", "px": 240, "py": 250, "desc": "Rencontres estivales à haut Naturisme."},
        {"id": "pier", "name": "La Jetée", "bg": "academy/bg/pier.webp", "px": 190, "py": 490, "desc": "Promenade au bord de l'eau et recrutement."},
        {"id": "park", "name": "Parc Central", "bg": "academy/bg/park.webp", "px": 500, "py": 740, "desc": "Rencontrer de futures élèves ou des mères."},
        {"id": "mall", "name": "Centre Commercial", "bg": "academy/bg/mall.webp", "px": 840, "py": 380, "desc": "Boutique de tenues/cadeaux, Café et rencontres."},
        {"id": "bar", "name": "Le Velvet Bar", "bg": "academy/bg/bar.webp", "px": 1030, "py": 580, "desc": "Verres et recrutement direct pour le Venus's Club."},
        {"id": "shoot_studio", "name": "Studio Photo", "bg": "academy/bg/shoot_studio.webp", "px": 1300, "py": 150, "desc": "Bureau, vestiaire et séances photo/vidéo selon les règles."},
        {"id": "academy", "name": "Corrupted Academy", "bg": "academy/bg/school_outside.webp", "px": 1610, "py": 490, "desc": "Entrer dans le bâtiment de l'Académie (6 salles + PC)."},
    ]

    ## Les 26 vraies Politiques de Venus's Club (avec compétence requise)
    CLUB_POLICIES_LIST = [
        {"id": "dance", "name": "Danse standard", "cat": "dance", "skill": "dancing", "cost": 0, "minOpen": 0, "desc": "Autorise les danses classiques en cabine."},
        {"id": "dance_closer", "name": "Danse rapprochée", "cat": "dance", "skill": "dancing", "cost": 1000, "minOpen": 6, "desc": "Autorise les danses très proches des clients."},
        {"id": "dance_topless", "name": "Danse topless", "cat": "dance", "skill": "dancing", "cost": 2000, "minOpen": 11, "desc": "Autorise la danse seins nus en cabine."},
        {"id": "pose_naked", "name": "Pose nue", "cat": "pose", "skill": "posing", "cost": 2000, "minOpen": 17, "desc": "Autorise les poses intégralement nues."},
        {"id": "solo_fingering", "name": "Caresse solo", "cat": "pose", "skill": "posing", "cost": 3000, "minOpen": 22, "desc": "Autorise les caresses intimes en solo."},
        {"id": "toys_masturbation", "name": "Accessoires / Jouets", "cat": "pose", "skill": "posing", "cost": 4000, "minOpen": 28, "desc": "Autorise l'utilisation de jouets intimes."},
        {"id": "handjob", "name": "Handjob", "cat": "foreplay", "skill": "foreplay", "cost": 3000, "minOpen": 33, "desc": "Autorise les préliminaires manuels."},
        {"id": "body_cumshot", "name": "Finition Corps", "cat": "finisher", "skill": "foreplay", "cost": 4000, "minOpen": 33, "desc": "Débloque le finisher sur le corps."},
        {"id": "footjob", "name": "Footjob", "cat": "foreplay", "skill": "foreplay", "cost": 4000, "minOpen": 39, "desc": "Autorise les préliminaires avec les pieds."},
        {"id": "titsjob", "name": "Titsjob", "cat": "foreplay", "skill": "foreplay", "cost": 5000, "minOpen": 44, "desc": "Autorise les préliminaires avec la poitrine."},
        {"id": "tits_cumshot", "name": "Finition Poitrine", "cat": "finisher", "skill": "foreplay", "cost": 4000, "minOpen": 44, "desc": "Débloque le finisher sur la poitrine."},
        {"id": "blowjob", "name": "Oral (Fellation)", "cat": "oral", "skill": "oral", "cost": 4000, "minOpen": 50, "desc": "Autorise les prestations orales en cabine."},
        {"id": "facial", "name": "Finition Visage", "cat": "finisher", "skill": "oral", "cost": 3000, "minOpen": 50, "desc": "Débloque le finisher facial."},
        {"id": "deepthroat", "name": "Gorge profonde", "cat": "oral", "skill": "oral", "cost": 5000, "minOpen": 55, "desc": "Autorise les prestations orales intenses."},
        {"id": "facefuck", "name": "Oral rythmé", "cat": "oral", "skill": "oral", "cost": 6000, "minOpen": 61, "desc": "Autorise la variante orale dynamique."},
        {"id": "swallow", "name": "Finition Orale (Swallow)", "cat": "finisher", "skill": "oral", "cost": 4000, "minOpen": 61, "desc": "Débloque le finisher oral complet."},
        {"id": "facing_vaginal", "name": "Vaginal (Face à face)", "cat": "sex", "skill": "sex", "cost": 5000, "minOpen": 66, "desc": "Autorise les rapports de face en cabine."},
        {"id": "back_vaginal", "name": "Vaginal (De dos)", "cat": "sex", "skill": "sex", "cost": 6000, "minOpen": 72, "desc": "Autorise les rapports de dos en cabine."},
        {"id": "creampie", "name": "Finition Interne", "cat": "finisher", "skill": "sex", "cost": 5000, "minOpen": 72, "desc": "Débloque le finisher interne (risque grossesse)."},
        {"id": "anal", "name": "Anal", "cat": "sex", "skill": "sex", "cost": 6000, "minOpen": 77, "desc": "Autorise les prestations anales en cabine."},
        {"id": "threesome", "name": "Trio (Threesome)", "cat": "group", "skill": "group", "cost": 6000, "minOpen": 83, "desc": "Autorise les prestations en trio."},
        {"id": "anal_creampie", "name": "Finition Anal Interne", "cat": "finisher", "skill": "group", "cost": 6000, "minOpen": 83, "desc": "Débloque le finisher anal interne."},
        {"id": "foursome", "name": "Quatuor (Foursome)", "cat": "group", "skill": "group", "cost": 7000, "minOpen": 89, "desc": "Autorise les séances à 4 en cabine VIP."},
        {"id": "threesome_finish", "name": "Finition Double", "cat": "finisher", "skill": "group", "cost": 7000, "minOpen": 89, "desc": "Débloque le finisher spécial trio."},
        {"id": "orgy", "name": "Orgie VIP", "cat": "group", "skill": "group", "cost": 8000, "minOpen": 94, "desc": "Autorise les événements de groupe complets."},
        {"id": "group_finish", "name": "Finition Groupe", "cat": "finisher", "skill": "group", "cost": 15000, "minOpen": 94, "desc": "Débloque le finisher de groupe."},
    ]

    ## Les 16 vraies Améliorations de Venus's Club (/tmp/club_data.json)
    CLUB_IMPROVEMENTS_LIST = [
        {"id": "new_booths", "name": "Nouvelles Cabines", "max": 4, "prices": [500, 2000, 5000, 10000], "subs": ["3e Cabine", "4e Cabine", "5e Cabine", "6e Cabine"], "effect": "+1 cabine active & durée étendue."},
        {"id": "bar", "name": "Bar & Boissons", "max": 5, "prices": [300, 2500, 5000, 8000, 15000], "subs": ["Bar basique", "Cocktails", "Barmaids sexy", "Bar VIP", "Service Auto"], "effect": "Débloque service Boissons en cabine (+15%%/niv)."},
        {"id": "condom_dispenser", "name": "Distributeur Préservatifs", "max": 4, "prices": [400, 1800, 4000, 8000], "subs": ["Distributeur", "Pro", "Premium", "Illimité"], "effect": "Débloque service Préservatifs & protège contre MST."},
        {"id": "pharmacy", "name": "Pharmacie / Stimulants", "max": 4, "prices": [800, 2500, 6000, 12000], "subs": ["Placard", "Pharmacie", "Labo VIP", "Ultra"], "effect": "Débloque service Stimulants en cabine & bonus bonheur."},
        {"id": "security", "name": "Sécurité du Club", "max": 4, "prices": [800, 2000, 5000, 10000], "subs": ["Videurs", "Sécurité sexy", "Sécurité nue", "Sécurité élite"], "effect": "Protège des plaintes & accélère l'arrivée clients."},
        {"id": "advertisements", "name": "Publicité", "max": 4, "prices": [750, 3000, 6000, 10000], "subs": ["Néon", "Flyers", "Campagne web", "Show live"], "effect": "+Réputation & débloque poste Publicitaire."},
        {"id": "lounge", "name": "Salon Privé (Lounge)", "max": 5, "prices": [750, 4000, 8000, 15000, 20000], "subs": ["Salon", "Confort", "Avancé", "VIP", "Ultime"], "effect": "Débloque les leçons privées quotidiennes (6 compétences)."},
        {"id": "dressing_room", "name": "Loges & Repos", "max": 5, "prices": [1000, 2500, 6000, 10000, 15000], "subs": ["Coussins", "Fauteuils", "Canapés", "Suites", "Massages"], "effect": "+8 énergie récupérée par phase/nuit."},
        {"id": "maid", "name": "Femmes de chambre", "max": 5, "prices": [750, 3000, 6000, 12000, 20000], "subs": ["Maids", "Sexy maids", "Naked maids", "Service maids", "Maid-sluts"], "effect": "-10%% fatigue par client en cabine."},
        {"id": "wardrobe", "name": "Garde-Robe du Club", "max": 3, "prices": [600, 2500, 6000], "subs": ["Vestiaire Base", "Paliers 2", "Paliers 3"], "effect": "Débloque les 9 costumes et leurs paliers 1 à 3."},
        {"id": "secretary", "name": "Secrétariat Club", "max": 4, "prices": [750, 2500, 5000, 10000], "subs": ["Secrétaire", "Sexy sec.", "Nue", "Experte"], "effect": "+Influence & +Connexions quotidiennes."},
        {"id": "personal_study", "name": "Bureau d'Étude Perso", "max": 3, "prices": [600, 2000, 5000], "subs": ["+1 Interaction", "+2 Interactions", "+3 Interactions"], "effect": "Augmente le nombre d'interactions / leçons par jour."},
        {"id": "personal_coach", "name": "Coach Personnel (Dates)", "max": 3, "prices": [800, 2400, 5500], "subs": ["Boutique Dates", "Niv 2", "Niv 3"], "effect": "Débloque la boutique de compétences pour Dates avec Nicole."},
        {"id": "waitresses_costumes", "name": "Tenues des Serveuses", "max": 4, "prices": [1500, 3500, 6500, 10000], "subs": ["Tenues Sexy", "Topless", "Lingerie", "Nues"], "effect": "+Influence & +Bonheur des clients dans la salle."},
        {"id": "level_up", "name": "Licence Club Premium", "max": 3, "prices": [2000, 6000, 12000], "subs": ["Club Rang 2", "Club Rang 3", "Club Rang 4"], "effect": "Multiplie les pourboires de tous les clients VIP."},
        {"id": "broker", "name": "Réseau Power Broker", "max": 1, "prices": [1500], "subs": ["Accès Broker"], "effect": "Débloque le Power Broker (Réputation <-> Connexions) & Placements."},
    ]

    BACKOFFICE_ROLES = [
        {"id": "none", "name": "En Cabine (Service)", "desc": "Travaille en cabine."},
        {"id": "advertising", "name": "Publicité & Promo", "desc": "+Réputation & +Influence/jour."},
        {"id": "morale", "name": "Loges & Moral", "desc": "Soigne les conflits & +12 énergie à l'équipe."},
        {"id": "bar", "name": "Gestion du Bar", "desc": "+280$/jour de ventes de cocktails."},
        {"id": "accounting", "name": "Comptabilité VIP", "desc": "+15%% sur tous les gains en cabine."},
        {"id": "training", "name": "Entraînement Salon", "desc": "+4 Compétences & +4 Ouverture aux recrues."},
        {"id": "security", "name": "Sécurité Interne", "desc": "Réduit fortement le risque d'inspecteurs & plaintes."},
    ]

    ## Les 9 vrais Costumes à 3 paliers de Venus's Club
    CLUB_COSTUMES_LIST = [
        {"id": "costume_earnings", "name": "Gains Cabine", "subs": ["Dirndl", "Bunny", "Cosplay"], "costs": [800, 1800, 3500], "bonus": "+10/20/35%% gains en cabine."},
        {"id": "costume_rep", "name": "Réputation & Influence", "subs": ["Maillot", "Bikini", "T-shirt mouillé"], "costs": [800, 1800, 3500], "bonus": "+15/30/50%% Rép, Influence & Connexions."},
        {"id": "costume_energy", "name": "Endurance", "subs": ["Hôtesse", "Pilote", "Soldate"], "costs": [900, 2000, 3800], "bonus": "-15/25/40%% perte d'énergie."},
        {"id": "costume_skill", "name": "Progression Compétences", "subs": ["Écolière", "Pom-pom", "Professeure"], "costs": [1000, 2200, 4000], "bonus": "+50/100/150%% gain de compétences."},
        {"id": "costume_helps", "name": "Bonus Services Annexes", "subs": ["Justaucorps", "Latex", "Cordes"], "costs": [1000, 2200, 4000], "bonus": "+50/100/150%% bonus boissons/cadeaux."},
        {"id": "costume_fast", "name": "Rythme Rapide", "subs": ["Platformer", "Speedrunner", "Catgirl"], "costs": [900, 2000, 3600], "bonus": "+1 client supplémentaire servi / phase."},
        {"id": "costume_long", "name": "Prestation Prolongée", "subs": ["Lingerie", "Corset", "Burlesque"], "costs": [900, 2000, 3600], "bonus": "+25%% pourboire bonheur client."},
        {"id": "costume_events", "name": "Shows & Événements", "subs": ["Nonne", "Ange", "Déesse"], "costs": [1100, 2500, 4500], "bonus": "Double les chances de bonus VIP / Influence."},
        {"id": "costume_all", "name": "Tenue Ultime VIP", "subs": ["Sexy", "Topless", "Nue"], "costs": [2500, 5000, 9000], "bonus": "Cumule tous les bonus (+gains, +rép, -fatigue, +compétences)."},
    ]

    ## Les 11 Services Crime (/tmp/club_data.json + PTA Shield)
    CRIME_SERVICES_LIST = [
        {"id": "influencers", "name": "Influenceurs VIP", "cost": 1500, "fee": 140, "desc": "Améliore la qualité et la générosité des clients."},
        {"id": "auto_drinks", "name": "Livraison (Boissons)", "cost": 1200, "fee": 110, "desc": "Sert automatiquement les boissons en cabine."},
        {"id": "auto_cigs", "name": "Livraison (Cigarettes)", "cost": 1200, "fee": 100, "desc": "Fournit automatiquement les cigarettes en cabine."},
        {"id": "auto_condoms", "name": "Livraison (Préservatifs)", "cost": 1400, "fee": 120, "desc": "Fournit automatiquement les préservatifs en cabine."},
        {"id": "auto_drugs", "name": "Livraison (Stimulants)", "cost": 2200, "fee": 200, "desc": "Fournit automatiquement les stimulants en cabine."},
        {"id": "patronage", "name": "Parrainage Syndicat", "cost": 2800, "fee": 220, "desc": "+40%% clients Mafia très fortunés."},
        {"id": "negotiator", "name": "Négociateur", "cost": 3200, "fee": 180, "desc": "+15 d'ouverture effective lors des négociations en cabine."},
        {"id": "masseur", "name": "Masseur Privé", "cost": 2400, "fee": 160, "desc": "Réduit de 20%% la perte d'énergie entre deux clients."},
        {"id": "coach", "name": "Coach Privé", "cost": 3600, "fee": 260, "desc": "+25%% revenus nets sur chaque cabine."},
        {"id": "pta_shield", "name": "Couverture Police & PTA", "cost": 2000, "fee": 160, "desc": "Réduit la suspicion PTA de -12/jour & freine les poursuites."},
    ]

    ## Les 15 AssistantItems de Nicole (/tmp/club_data.json)
    NICOLE_UNLOCKS_LIST = [
        {"id": "nic_dance", "name": "Nicole : Danse (3 niv)", "max": 3, "costs": [20, 10, 10], "desc": "Débloque danse base, rapprochée, topless pour Nicole."},
        {"id": "nic_pose", "name": "Nicole : Poses (3 niv)", "max": 3, "costs": [40, 20, 20], "desc": "Débloque pose nue, caresses solo, jouets pour Nicole."},
        {"id": "nic_foreplay", "name": "Nicole : Préliminaires (3 niv)", "max": 3, "costs": [80, 40, 40], "desc": "Débloque handjob, footjob, titsjob pour Nicole."},
        {"id": "nic_oral", "name": "Nicole : Oral (3 niv)", "max": 3, "costs": [120, 60, 60], "desc": "Débloque oral, gorge profonde, oral rythmé pour Nicole."},
        {"id": "nic_sex", "name": "Nicole : Sexe (3 niv)", "max": 3, "costs": [160, 80, 80], "desc": "Débloque vaginal, dos, anal pour Nicole."},
        {"id": "nic_group", "name": "Nicole : Groupe (3 niv)", "max": 3, "costs": [160, 80, 80], "desc": "Débloque trio, quatuor, orgie pour Nicole."},
        {"id": "nic_date_tennis", "name": "Débloquer Date Tennis", "max": 1, "costs": [30], "desc": "Débloque le rendez-vous Tennis avec Nicole."},
        {"id": "nic_date_baseball", "name": "Débloquer Date Baseball/Sport", "max": 1, "costs": [45], "desc": "Débloque le rendez-vous Sport avec Nicole."},
        {"id": "nic_outfit_maid", "name": "Tenue Nicole : Maid", "max": 3, "costs": [15, 20, 25], "desc": "Débloque et allège la tenue Maid pour Nicole."},
        {"id": "nic_outfit_bikini", "name": "Tenue Nicole : Bikini", "max": 3, "costs": [20, 30, 40], "desc": "Débloque la tenue Bikini pour Nicole."},
        {"id": "nic_outfit_teacher", "name": "Tenue Nicole : Professeure", "max": 3, "costs": [20, 30, 40], "desc": "Débloque la tenue Professeure pour Nicole."},
        {"id": "nic_outfit_doctor", "name": "Tenue Nicole : Docteure", "max": 3, "costs": [20, 30, 40], "desc": "Débloque la tenue Docteure pour Nicole."},
        {"id": "nic_outfit_cosplay", "name": "Tenue Nicole : Cosplay SF", "max": 3, "costs": [25, 35, 45], "desc": "Débloque la tenue Cosplay pour Nicole."},
    ]

    ## Les 6 PersonalImprovements (Boutique Coach pour Dates)
    PERSONAL_DATE_IMPS = [
        {"id": "p_shades", "name": "Lunettes Noires", "cost": 400, "desc": "+2 tolérance aux regards pendant les Dates avec Nicole."},
        {"id": "p_eye", "name": "Contact Visuel", "cost": 500, "desc": "+5 points bonus sur chaque bonne réplique en Date."},
        {"id": "p_focus", "name": "Concentration", "cost": 600, "desc": "Réduit la pénalité d'erreur en Date."},
        {"id": "p_listen", "name": "Écoute Active", "cost": 700, "desc": "+50%% gain de PA Nicole à la fin d'un Date."},
    ]

    ## Les Règles réelles de Corrupted Academy
    ACADEMY_RULES_LIST = [
        {"id": "rule_max_girls_1", "name": "Capacité Élèves +3 (Niv 1)", "cost": 200, "reqPres": 0, "diff": 10, "cor": 0, "nat": 0, "desc": "Augmente la capacité de l'académie de +3 élèves."},
        {"id": "rule_max_girls_2", "name": "Capacité Élèves +3 (Niv 2)", "cost": 350, "reqPres": 15, "diff": 15, "cor": 0, "nat": 0, "desc": "Augmente encore la capacité de +3 élèves."},
        {"id": "rule_tuition_1", "name": "Frais de scolarité majorés I", "cost": 300, "reqPres": 10, "diff": 12, "cor": 0, "nat": 0, "desc": "+100$/jour en caisse École par élève."},
        {"id": "rule_tuition_2", "name": "Frais de scolarité majorés II", "cost": 700, "reqPres": 25, "diff": 18, "cor": 0, "nat": 0, "desc": "+160$/jour supplémentaires par élève."},
        {"id": "rule_dress_code", "name": "Assouplissement Code Vestimentaire", "cost": 250, "reqPres": 5, "diff": 10, "cor": 4, "nat": 6, "desc": "Premier assouplissement des uniformes."},
        {"id": "rule_uniform_1", "name": "Uniforme : Jupes courtes", "cost": 400, "reqPres": 10, "diff": 15, "cor": 6, "nat": 8, "desc": "+8 Naturisme & +6 Corruption pour toutes."},
        {"id": "rule_uniform_2", "name": "Uniforme : Sans soutien-gorge", "cost": 750, "reqPres": 20, "diff": 22, "cor": 10, "nat": 12, "desc": "Débloque le niveau d'audace supérieur en classe."},
        {"id": "rule_underwear_insp", "name": "Inspection des sous-vêtements", "cost": 650, "reqPres": 20, "diff": 20, "cor": 8, "nat": 10, "desc": "Autorise le contrôle d'uniforme intime."},
        {"id": "rule_uniform_3", "name": "Uniforme : Tenue Topless", "cost": 1100, "reqPres": 30, "diff": 28, "cor": 12, "nat": 16, "desc": "Autorise les cours et examens topless."},
        {"id": "rule_uniform_4", "name": "Uniforme : Nudité libre", "cost": 1800, "reqPres": 45, "diff": 38, "cor": 16, "nat": 22, "desc": "Supprime toute obligation vestimentaire à l'école."},
        {"id": "rule_additional_subjects", "name": "Matières d'examen étendues", "cost": 400, "reqPres": 12, "diff": 12, "cor": 2, "nat": 2, "desc": "Débloque des matières bonus aux examens."},
        {"id": "rule_sex_ed", "name": "Cours d'Éducation Sexuelle", "cost": 900, "reqPres": 20, "diff": 24, "cor": 14, "nat": 8, "desc": "Ajoute la matière Éducation Sexuelle aux examens."},
        {"id": "rule_photo_club", "name": "Club Photo Académique", "cost": 500, "reqPres": 15, "diff": 12, "cor": 5, "nat": 8, "desc": "Ouvre l'atelier photo au Studio."},
        {"id": "rule_photo_nudity", "name": "Club Photo : Modèle Nu", "cost": 1000, "reqPres": 25, "diff": 22, "cor": 10, "nat": 14, "desc": "Autorise les shootings nus pour les élèves."},
        {"id": "rule_photo_hardcore", "name": "Club Photo : Hardcore & Vidéo", "cost": 1600, "reqPres": 40, "diff": 32, "cor": 16, "nat": 18, "desc": "Autorise shootings et vidéos explicites au Studio."},
        {"id": "rule_free_use_1", "name": "Loi Libre-Disposition (Campus)", "cost": 1500, "reqPres": 35, "diff": 30, "cor": 14, "nat": 12, "desc": "Permet des interactions libres dans les couloirs & salles."},
        {"id": "rule_night_classes", "name": "Cours du Soir & Passerelle Club", "cost": 1800, "reqPres": 35, "diff": 24, "cor": 12, "nat": 10, "desc": "Relie officiellement l'Académie au Venus's Club."},
        {"id": "rule_mother_escorts", "name": "Programme Participation des Mères", "cost": 1400, "reqPres": 30, "diff": 25, "cor": 10, "nat": 10, "desc": "Les mères participent aux shootings et requêtes VIP."},
    ]

    ## Salles & Travaux de Corrupted Academy
    ACADEMY_UPGRADES_LIST = [
        {"id": "secretary_office", "name": "Bureau de la Secrétaire", "cost": 350, "pres": 5, "desc": "Permet d'assigner une diplômée au secrétariat (+Prestige/jour)."},
        {"id": "teaching_assistant", "name": "Poste d'Assistante de Classe", "cost": 550, "pres": 6, "desc": "Permet à une diplômée d'aider durant vos examens."},
        {"id": "music_class", "name": "Rénover Salle de Musique", "cost": 1400, "pres": 8, "desc": "+5 Capacité élèves, +8 Prestige, poste Prof de Musique."},
        {"id": "art_class", "name": "Rénover Salle d'Art", "cost": 1000, "pres": 6, "desc": "+5 Capacité élèves, +6 Prestige, poste Prof d'Art."},
        {"id": "computer_lab", "name": "Rénover Labo Informatique", "cost": 1800, "pres": 8, "desc": "+5 Capacité élèves, +8 Prestige, poste Prof d'Info."},
        {"id": "bathroom_gloryhole", "name": "Aménagement Toilettes (Gloryhole)", "cost": 850, "pres": 4, "desc": "Débloque les rencontres secrètes aux toilettes de l'école."},
        {"id": "clinic_renovation", "name": "Rénover l'Infirmerie", "cost": 900, "pres": 6, "desc": "Soins médicaux intégrés, poste Infirmière & bilans gratuits."},
        {"id": "campus_park", "name": "Parc & Façade du Campus", "cost": 1200, "pres": 12, "desc": "+12 Prestige & réduit de -12 la suspicion PTA."},
    ]

    ACADEMY_SPONSORS_LIST = [
        {"id": "sp_bar", "name": "Le Velvet Bar", "pay": 450, "reqPres": 15, "desc": "Verse 450$/semaine (Caisse École) et attire des clientes."},
        {"id": "sp_boutique", "name": "Boutique Lingerie Chic", "pay": 650, "reqPres": 25, "desc": "Verse 650$/semaine et -20%% sur les tenues."},
        {"id": "sp_studio", "name": "Studio Prestige Media", "pay": 1100, "reqPres": 40, "desc": "Verse 1100$/semaine et booste les revenus de shooting."},
    ]

    ## Matières d'examen & Devoirs de Corrupted Academy
    EXAM_SUBJECTS_LIST = [
        {"id": "literature", "name": "Littérature", "grades": 8, "int": 4, "aff": 6, "cor": 3, "nat": 4, "reqRule": None},
        {"id": "pop_culture", "name": "Culture Pop", "grades": 6, "int": 4, "aff": 4, "cor": 6, "nat": 8, "reqRule": None},
        {"id": "math", "name": "Mathématiques", "grades": 11, "int": 8, "aff": 2, "cor": 0, "nat": 0, "reqRule": None},
        {"id": "chemistry", "name": "Chimie", "grades": 9, "int": 6, "aff": 3, "cor": 4, "nat": 3, "reqRule": "rule_additional_subjects"},
        {"id": "sex_ed", "name": "Éducation Sexuelle", "grades": 7, "int": 2, "aff": 5, "cor": 12, "nat": 10, "reqRule": "rule_sex_ed"},
    ]

    HOMEWORK_SUBJECTS_LIST = [
        {"id": "maths", "name": "Devoirs : Maths (+Notes, +Intellect)"},
        {"id": "social_studies", "name": "Devoirs : Études Sociales (+Corruption, +Naturisme)"},
        {"id": "history", "name": "Devoirs : Histoire (+Notes, +Équilibre)"},
        {"id": "photography", "name": "Devoirs : Photographie (+Naturisme, +Notoriété)"},
        {"id": "slut_studies", "name": "Devoirs : Séduction Libre (+Corruption++, +Ouverture)"},
    ]

    ## Actions d'examen classées par zones du corps (/tmp/games/CorruptedSchool/game/scripts/exam_actions/)
    EXAM_ACTIONS_LIST = [
        {"id": "quiz", "zone": "Général", "name": "💬 Interrogation orale & Encouragements", "minCor": 0, "minAff": 0, "tol": 8, "arousal": 4, "grades": 10, "cor": 2, "nat": 2, "aff": 8, "obe": 6, "fear": -4, "reply": "Merci Directeur, j'ai bien révisé cette matière !"},
        {"id": "uniform", "zone": "Tenue", "name": "👗 Inspection complète de l'uniforme", "minCor": 0, "minAff": 0, "tol": 12, "arousal": 10, "grades": 6, "cor": 6, "nat": 8, "aff": 2, "obe": 8, "fear": 2, "reply": "Vous vérifiez vraiment chaque détail du règlement ?"},
        {"id": "strip_top", "zone": "Poitrine", "name": "👙 Exercice de posture Topless", "minCor": 15, "minAff": 5, "tol": 18, "arousal": 16, "grades": 4, "cor": 8, "nat": 14, "aff": 3, "obe": 5, "fear": 2, "reply": "C'est gênant devant le tableau... mais je m'y habitue."},
        {"id": "spank_ass", "zone": "Fesses", "name": "🍑 Correction & Contact Fesses / Jambes", "minCor": 20, "minAff": 10, "tol": 16, "arousal": 20, "grades": 4, "cor": 9, "nat": 8, "aff": 4, "obe": 10, "fear": 4, "reply": "Ah ! Promis, je serai plus attentive la prochaine fois..."},
        {"id": "massage", "zone": "Jambes", "name": "💆 Massage cuisses & épaules", "minCor": 20, "minAff": 15, "tol": 15, "arousal": 22, "grades": 4, "cor": 10, "nat": 6, "aff": 10, "obe": 4, "fear": -6, "reply": "Mmmh... vos mains me détendent vraiment."},
        {"id": "pussy_touch", "zone": "Intime", "name": "🔥 Caresse intime / Contrôle", "minCor": 30, "minAff": 15, "tol": 22, "arousal": 28, "grades": 4, "cor": 13, "nat": 10, "aff": 6, "obe": 6, "fear": 0, "reply": "Directeur... quelqu'un pourrait entrer dans la salle..."},
        {"id": "hand_training", "zone": "Visage/Mains", "name": "✋ Travaux pratiques : Contact manuel", "minCor": 35, "minAff": 15, "tol": 24, "arousal": 28, "grades": 5, "cor": 14, "nat": 8, "aff": 4, "obe": 6, "fear": 0, "reply": "Comme ça ? Dites-moi si mon rythme vous convient..."},
        {"id": "oral_exam", "zone": "Visage/Mains", "name": "💋 Examen Oral Spécialisé", "minCor": 50, "minAff": 20, "tol": 30, "arousal": 34, "grades": 6, "cor": 16, "nat": 10, "aff": 5, "obe": 7, "fear": 0, "reply": "J'espère mériter un A+ pour cet examen oral."},
        {"id": "full_practical", "zone": "Intime", "name": "👑 Évaluation Finale Complète", "minCor": 65, "minAff": 25, "tol": 35, "arousal": 40, "grades": 8, "cor": 18, "nat": 12, "aff": 6, "obe": 8, "fear": 0, "reply": "Je suis prête pour le diplôme et pour le Venus's Club !"},
    ]

    PUNISHMENTS_LIST = [
        {"id": "forced_uniform", "name": "Uniforme provocant imposé (3 jours)", "desc": "+6 Naturisme/jour en classe."},
        {"id": "force_tolerate", "name": "Tolérance forcée (3 jours)", "desc": "Accepte toutes les actions d'examen pendant 3 jours."},
        {"id": "force_pta_vote", "name": "Forcer le Vote PTA de sa Mère", "desc": "Sa mère votera OUI à la prochaine réunion PTA !"},
    ]

    UBUY_ITEMS_LIST = [
        {"id": "gift_flowers", "name": "Bouquet & Chocolats", "cost": 120, "aff": 12, "cor": 0, "nat": 0, "fear": -6, "desc": "+12 Affection, -6 Peur."},
        {"id": "gift_maid", "name": "Tenue Maid Sexy (Garde-robe)", "cost": 260, "aff": 6, "cor": 10, "nat": 10, "fear": -3, "desc": "+10 Corruption, +10 Naturisme, +6 Affection."},
        {"id": "gift_nurse", "name": "Tenue Infirmière Sexy", "cost": 280, "aff": 6, "cor": 10, "nat": 10, "fear": -3, "desc": "Idéal pour la clinique ou les examens."},
        {"id": "gift_bikini", "name": "Bikini Minimaliste", "cost": 220, "aff": 5, "cor": 6, "nat": 14, "fear": 0, "desc": "+14 Naturisme, +6 Corruption."},
        {"id": "gift_toy", "name": "Accessoire Privé / Plug VIP", "cost": 450, "aff": 4, "cor": 16, "nat": 12, "fear": 0, "desc": "+16 Corruption, +12 Naturisme (prépare aux actes avancés)."},
    ]

    NICOLE_MISSIONS_LIST = [
        {"id": "m_clients", "name": "Servir 10 clients en cabine", "target": 10, "stat": "clientsServed", "rewardMoney": 600, "rewardAP": 15},
        {"id": "m_exams", "name": "Donner 5 examens à l'Académie", "target": 5, "stat": "examsDone", "rewardMoney": 450, "rewardAP": 12},
        {"id": "m_grad", "name": "Diplômer 1 élève vers le Club", "target": 1, "stat": "graduatedCount", "rewardMoney": 900, "rewardAP": 20},
        {"id": "m_policies", "name": "Débloquer 5 politiques du Club", "target": 5, "stat": "policiesCount", "rewardMoney": 700, "rewardAP": 18},
    ]

    ACHIEVEMENTS_LIST = [
        {"id": "ach_first_exam", "name": "Premier Examen", "desc": "Terminer un examen à Corrupted Academy."},
        {"id": "ach_first_grad", "name": "Diplôme & Passerelle", "desc": "Diplômer une élève vers le Venus's Club."},
        {"id": "ach_pta_win", "name": "Maître du Conseil PTA", "desc": "Faire voter une règle en réunion PTA."},
        {"id": "ach_booths_10", "name": "Roi de la Nuit", "desc": "Servir 10 clients en cabine au Club."},
        {"id": "ach_nicole_date", "name": "Rendez-vous Parfait", "desc": "Réussir un Date avec Nicole Aniston."},
        {"id": "ach_broker", "name": "Pouvoir de l'Ombre", "desc": "Débloquer le Power Broker et investir."},
    ]

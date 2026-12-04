default club_pick_id = ""
default club_recruit_tab = "street"
default mystery_candidate_id = ""
default lottery_winner_id = ""

screen club_nav_bar():
    frame:
        xpos 36 ypos 142 xsize 1848 ysize 56
        background "#2e1065ee" padding (12, 8)
        hbox:
            spacing 10
            text "🥂 VENUS'S CLUB" size 21 bold True color "#f472b6" yalign 0.5
            textbutton "🔥 Cabines" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 16
            textbutton "✨ Recrutement" action [SetVariable("current_screen_name", "club_recruitment_screen"), Return()] text_size 16
            textbutton "📜 Politiques (26)" action [SetVariable("current_screen_name", "club_policies_screen"), Return()] text_size 16
            textbutton "🏗 Travaux (9)" action [SetVariable("current_screen_name", "club_improvements_screen"), Return()] text_size 16
            textbutton "📋 Planning & BO" action [SetVariable("current_screen_name", "club_planning_screen"), Return()] text_size 16
            textbutton "👗 Garde-Robe" action [SetVariable("current_screen_name", "club_wardrobe_screen"), Return()] text_size 16
            textbutton "💜 Nicole & Dates" action [SetVariable("current_screen_name", "club_nicole_screen"), Return()] text_size 16
            textbutton "🕶 Crime & Broker" action [SetVariable("current_screen_name", "club_crime_screen"), Return()] text_size 16

screen club_hub_screen():
    add "club/bg/main_club.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840
        background "#0f172ae6" padding (20, 16)
        hbox:
            spacing 24
            vbox:
                spacing 12 xsize 430
                if "nicole_aniston" in girls_db:
                    add Transform(get_girl_portrait("nicole_aniston", "club"), xysize=(380, 480), fit="contain") xalign 0.5
                text "Nicole Aniston — Co-gérante" size 22 bold True color "#f472b6" xalign 0.5
                text ("Affection %d · Ouverture %d · PA %d" % (nicole_affection, nicole_openness, nicole_ap)) size 17 color "#cbd5e1" xalign 0.5
                text ("Cabines actives : %d · Politiques : %d/26 · Placements : %d$" % (2 + club_improvements.get("new_booths", 0), len(unlocked_policies), club_investments)) size 16 color "#e2e8f0" xalign 0.5
                textbutton "💜 Bureau de Nicole & Rendez-vous" action [SetVariable("current_screen_name", "club_nicole_screen"), Return()] text_size 17 xalign 0.5
            vbox:
                spacing 10 xsize 1340
                text ("Équipe actuelle du Venus's Club (%d)" % len(club_roster)) size 23 bold True color "#f8fafc"
                viewport:
                    scrollbars "vertical" mousewheel True ysize 720
                    vbox:
                        spacing 8
                        for g in club_roster:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    add Transform(get_girl_portrait(g["id"], "club"), xysize=(90, 90), fit="contain")
                                    vbox:
                                        spacing 3 xsize 840
                                        text (g["name"] + (" · [" + g["costume"] + "]" if g.get("costume") else "")) size 20 bold True color "#ffffff"
                                        text ("Énergie %d%% · Ouverture %d · Notoriété %d · Poste : %s" % (g["energy"], g["openness"], g["fame"], g["backOfficeRole"])) size 16 color "#cbd5e1"
                                        text ("Aff %d · Cor %d · Nat %d" % (g["affection"], g["corruption"], g["naturism"])) size 15 color "#94a3b8"
                                    vbox:
                                        spacing 4 yalign 0.5
                                        textbutton "💬 Parler" action [SetVariable("active_girl_id", g["id"]), Return("run_chat")] text_size 16
                                        textbutton "🔥 Envoyer en Cabine" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 16 text_color "#f472b6"

screen club_booths_screen():
    add "club/bg/booth_area.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    if not club_pick_id and club_roster:
        $ club_pick_id = club_roster[0]["id"]

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840
        background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 12
                text "🔥 Cabines du Club — Service en Direct" size 24 bold True color "#f472b6"
                textbutton "🔄 Nouveaux Clients" action Function(spawn_booth_clients) text_size 17
            hbox:
                spacing 10
                text "Fille sélectionnée :" size 17 color "#cbd5e1" yalign 0.5
                for g in club_roster:
                    textbutton ("%s (%d%%⚡|Ouv %d)" % (g["name"], g["energy"], g["openness"])) action SetVariable("club_pick_id", g["id"]) text_size 15 text_color ("#f472b6" if g["id"] == club_pick_id else "#94a3b8")

            viewport:
                scrollbars "vertical" mousewheel True ysize 680
                vbox:
                    spacing 10
                    for b_idx in sorted(booth_clients.keys()):
                        $ cl = booth_clients[b_idx]
                        frame:
                            background "#1e293bee" xfill True padding (14, 12)
                            hbox:
                                spacing 14
                                vbox:
                                    xsize 980 spacing 4
                                    text ("Cabine #%d — Client %s | Acte demandé : %s" % (b_idx, cl["type"], cl["act"])) size 20 bold True color "#ffffff"
                                    text ("Paiement base : %d$ · Réputation +%d" % (cl["pay"], cl["repGain"])) size 16 color "#4ade80"
                                    if cl.get("helpType"):
                                        $ hstatus = "✅ Servi" if cl.get("helpResolved") else ("❗ Demande : " + cl["helpType"])
                                        text ("Service Annexe : " + hstatus) size 16 color ("#4ade80" if cl.get("helpResolved") else "#fbbf24")
                                vbox:
                                    spacing 6 yalign 0.5
                                    if cl.get("helpType") and not cl.get("helpResolved"):
                                        textbutton ("🍸 Servir (" + cl["helpType"] + " +45$)") action Function(resolve_booth_help, b_idx) text_size 16 text_color "#fbbf24"
                                    if club_pick_id:
                                        textbutton "💃 Assigner en Cabine" action Function(start_booth_service, b_idx, club_pick_id) text_size 17 text_color "#f472b6"

    if pending_finisher_booth != -1 and pending_finisher_booth in booth_clients:
        $ fcl = booth_clients[pending_finisher_booth]
        $ fg = get_girl(fcl.get("assigned_gid"))
        frame:
            xalign 0.5 yalign 0.5 xsize 880 background "#1e1b4bf5" padding (28, 22)
            vbox:
                spacing 10
                text ("🎯 Finisher — Cabine #%d (%s)" % (pending_finisher_booth, fg["name"] if fg else "")) size 24 bold True color "#f472b6"
                text ("Prestation : %s. Choisissez la conclusion selon vos politiques débloquées :" % fcl["act"]) size 17 color "#e2e8f0"
                for fin in available_finishers():
                    $ ok_f, rsn = girl_consents_to_act(fg, fin["id"]) if (fg and fin["id"] != "none_finish") else (True, "")
                    if ok_f:
                        textbutton ("✅ " + fin["name"] + (" (⚠ Risque grossesse)" if fin["id"] in ("creampie", "group_finish") and fg and not fg["contraception"] else "")) action Function(complete_booth_service, pending_finisher_booth, fin["id"]) text_size 18 text_color "#4ade80"
                    else:
                        text ("🔒 %s — %s" % (fin["name"], rsn)) size 16 color "#94a3b8"
                textbutton "Annuler" action SetVariable("pending_finisher_booth", -1) text_size 16

screen club_recruitment_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 12
                text "✨ Recrutement — 4 Modes" size 24 bold True color "#f472b6"
                textbutton "🌃 Club & Rue" action SetVariable("club_recruit_tab", "street") text_size 17
                textbutton "🎓 Diplômées Académie (Rabais)" action SetVariable("club_recruit_tab", "alumni") text_size 17
                textbutton "❓ Mode Mystère" action SetVariable("club_recruit_tab", "mystery") text_size 17
                textbutton "🎰 Loterie GirlPacks (250$)" action SetVariable("club_recruit_tab", "lottery") text_size 17

            if club_recruit_tab == "street":
                $ cands = stage_girls(["street"])
                viewport:
                    scrollbars "vertical" mousewheel True ysize 710
                    vbox:
                        spacing 8
                        for g in cands:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    add Transform(get_girl_portrait(g["id"]), xysize=(90, 90), fit="contain")
                                    vbox:
                                        xsize 1050
                                        text g["name"] size 20 bold True color "#ffffff"
                                        text g["bio"] size 16 color "#cbd5e1"
                                    textbutton "🎓 Inscrire Académie (Gratuit)" action Function(recruit_girl, g["id"], "academy", 0) text_size 16
                                    textbutton "🥂 Embaucher au Club (450$)" action Function(recruit_girl, g["id"], "club", 450) text_size 16 text_color "#f472b6"

            elif club_recruit_tab == "alumni":
                $ alum = stage_girls(["academy"])
                viewport:
                    scrollbars "vertical" mousewheel True ysize 710
                    vbox:
                        spacing 8
                        for g in alum:
                            $ disc = max(100, 400 - g["corruption"] * 3)
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    add Transform(get_girl_portrait(g["id"]), xysize=(90, 90), fit="contain")
                                    vbox:
                                        xsize 1050
                                        text ("%s (Notes %d · Corruption %d)" % (g["name"], g["grades"], g["corruption"])) size 20 bold True color "#ffffff"
                                        text ("Tarif préférentiel élève : %d$ (ou gratuit après diplôme)" % disc) size 16 color "#38bdf8"
                                    textbutton ("Transférer au Club (%d$)" % disc) action Function(recruit_girl, g["id"], "club", disc) text_size 16 text_color "#4ade80"

            elif club_recruit_tab == "mystery":
                $ pool = stage_girls(["street", "academy"])
                text "Recrutement à l'aveugle : profil brouillé à tarif réduit (300$)." size 18 color "#cbd5e1"
                textbutton "🎲 Tirer un dossier Mystère (300$)" action Function(mystery_recruit_action) text_size 20 text_color "#fde047"

            elif club_recruit_tab == "lottery":
                text "Loterie du Club : tentez de recruter immédiatement une candidate ou de gagner un bonus de Connexions (250$)." size 18 color "#cbd5e1"
                textbutton "🎰 Lancer la Loterie (250$)" action Function(lottery_recruit_action) text_size 20 text_color "#f472b6"

screen club_policies_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 10
                text ("📜 Les 26 Politiques du Club (%d/26)" % len(unlocked_policies)) size 23 bold True color "#f472b6"
                for cid, clab in [("all", "Toutes"), ("dance", "Danse"), ("pose", "Pose"), ("foreplay", "Préliminaires"), ("oral", "Oral"), ("sex", "Sexe"), ("group", "Groupe"), ("finisher", "Finishers")]:
                    textbutton clab action SetVariable("policy_filter_cat", cid) text_size 15 text_color ("#fde047" if policy_filter_cat == cid else "#cbd5e1")
            viewport:
                scrollbars "vertical" mousewheel True ysize 715
                vbox:
                    spacing 8
                    for pol in CLUB_POLICIES_LIST:
                        if policy_filter_cat == "all" or pol["cat"] == policy_filter_cat:
                            $ active = pol["id"] in unlocked_policies
                            frame:
                                background ("#064e3b88" if active else "#1e293bee") xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    vbox:
                                        xsize 1280
                                        text ("%s [%s]" % (pol["name"], pol["cat"].upper())) size 19 bold True color "#ffffff"
                                        text ("%s (Ouverture min requise : %d)" % (pol["desc"], pol["minOpen"])) size 16 color "#cbd5e1"
                                    if active:
                                        text "✅ ACTIVE" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Débloquer (%d$)" % pol["cost"]) action Function(buy_policy, pol["id"]) text_size 17 yalign 0.5

screen club_improvements_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text "🏗 Travaux & 9 Améliorations du Venus's Club" size 24 bold True color "#38bdf8"
            viewport:
                scrollbars "vertical" mousewheel True ysize 730
                vbox:
                    spacing 8
                    for imp in CLUB_IMPROVEMENTS_LIST:
                        $ lvl = club_improvements.get(imp["id"], 0)
                        $ maxed = lvl >= imp["max"]
                        frame:
                            background ("#064e3b88" if maxed else "#1e293bee") xfill True padding (12, 10)
                            hbox:
                                spacing 14
                                vbox:
                                    xsize 1260
                                    text ("%s (Niveau %d / %d)" % (imp["name"], lvl, imp["max"])) size 20 bold True color "#ffffff"
                                    text imp["effect"] size 16 color "#cbd5e1"
                                    if not maxed:
                                        text ("Prochain palier : %s" % imp["subs"][lvl]) size 15 color "#fde047"
                                if maxed:
                                    text "✅ MAX" color "#4ade80" bold True yalign 0.5
                                else:
                                    textbutton ("Construire (%d$)" % imp["prices"][lvl]) action Function(buy_club_improvement, imp["id"]) text_size 17 yalign 0.5

screen club_planning_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text "📋 Planning & 6 Postes Back-Office" size 24 bold True color "#c084fc"
            viewport:
                scrollbars "vertical" mousewheel True ysize 730
                vbox:
                    spacing 10
                    for g in club_roster:
                        frame:
                            background "#1e293bee" xfill True padding (12, 10)
                            vbox:
                                spacing 6
                                text ("%s — Énergie %d%% — Poste actuel : %s" % (g["name"], g["energy"], g["backOfficeRole"])) size 19 bold True color "#ffffff"
                                hbox:
                                    spacing 8
                                    for r in BACKOFFICE_ROLES:
                                        textbutton r["name"] action Function(set_girl_bo_role, g["id"], r["id"]) text_size 15 text_color ("#4ade80" if g["backOfficeRole"] == r["id"] else "#cbd5e1")

screen club_wardrobe_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    if not club_pick_id and club_roster:
        $ club_pick_id = club_roster[0]["id"]

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text "👗 Garde-Robe & Tenues de Service" size 24 bold True color "#f472b6"
            hbox:
                spacing 10
                text "Équiper sur :" size 17 color "#cbd5e1" yalign 0.5
                for g in club_roster:
                    textbutton g["name"] action SetVariable("club_pick_id", g["id"]) text_size 16 text_color ("#f472b6" if g["id"] == club_pick_id else "#94a3b8")
            vbox:
                spacing 8
                for cos in CLUB_COSTUMES_LIST:
                    $ owned = cos["id"] in owned_costumes
                    $ fg = get_girl(club_pick_id)
                    $ eq = fg and fg.get("costume") == cos["id"]
                    frame:
                        background ("#064e3b88" if eq else "#1e293bee") xfill True padding (14, 12)
                        hbox:
                            spacing 14
                            vbox:
                                xsize 1180
                                text cos["name"] size 20 bold True color "#ffffff"
                                text cos["bonus"] size 16 color "#4ade80"
                            if not owned:
                                textbutton ("Acheter (%d$)" % cos["cost"]) action Function(buy_costume, cos["id"]) text_size 17
                            elif club_pick_id:
                                textbutton ("Retirer" if eq else "Équiper") action Function(equip_costume, club_pick_id, cos["id"]) text_size 17 text_color ("#fde047" if eq else "#38bdf8")

screen club_nicole_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        hbox:
            spacing 24
            vbox:
                spacing 10 xsize 900
                text ("💜 Missions & Boutique PA de Nicole (PA : %d)" % nicole_ap) size 23 bold True color "#f472b6"
                for m in NICOLE_MISSIONS_LIST:
                    $ done = m["id"] in claimed_missions
                    frame:
                        background ("#064e3b88" if done else "#1e293bee") xfill True padding (12, 10)
                        hbox:
                            spacing 10
                            vbox:
                                xsize 620
                                text m["name"] size 18 bold True color "#ffffff"
                                text ("Récompense : +%d$ & +%d PA" % (m["rewardMoney"], m["rewardAP"])) size 15 color "#cbd5e1"
                            if done:
                                text "✅ REÇU" color "#4ade80" bold True
                            else:
                                textbutton "Réclamer" action Function(claim_nicole_mission, m["id"]) text_size 16
                text "🎁 Échanger vos PA :" size 20 bold True color "#fde047"
                hbox:
                    spacing 10
                    textbutton "Prime 10 PA -> +500$" action Function(spend_nicole_ap, "cash") text_size 16
                    textbutton "Promo 12 PA -> +8 Réputation" action Function(spend_nicole_ap, "rep") text_size 16
                    textbutton "Coaching 15 PA -> +8 Ouverture équipe" action Function(spend_nicole_ap, "open") text_size 16
            vbox:
                spacing 12 xsize 860
                text "💕 Rendez-vous avec Nicole Aniston" size 23 bold True color "#f472b6"
                text ("Affection : %d · Ouverture : %d" % (nicole_affection, nicole_openness)) size 18 color "#cbd5e1"
                textbutton "🎾 Match de Tennis (+8 Affection, +8 PA)" action [SetVariable("nicole_date_type", "tennis"), Return("run_nicole_date")] text_size 19
                textbutton "🏋 Séance Fitness (+8 Ouverture, +8 PA)" action [SetVariable("nicole_date_type", "workout"), Return("run_nicole_date")] text_size 19
                textbutton "🍷 Dîner & Suite VIP (+12 Aff, +12 Ouv, +12 PA)" action [SetVariable("nicole_date_type", "vip"), Return("run_nicole_date")] text_size 19

screen club_crime_screen():
    add "club/bg/crime_office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        hbox:
            spacing 24
            vbox:
                spacing 8 xsize 1120
                text "🕶 Crime Services (Livraisons Auto, Mafia, Couverture PTA)" size 23 bold True color "#f87171"
                viewport:
                    scrollbars "vertical" mousewheel True ysize 735
                    vbox:
                        spacing 8
                        for srv in CRIME_SERVICES_LIST:
                            $ active = srv["id"] in active_crime_services
                            frame:
                                background ("#064e3b88" if active else "#1e293bee") xfill True padding (12, 10)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 820
                                        text srv["name"] size 19 bold True color "#ffffff"
                                        text ("%s (Frais : %d$/jour)" % (srv["desc"], srv["fee"])) size 15 color "#cbd5e1"
                                    if active:
                                        text "✅ ACTIF" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Activer (%d$)" % srv["cost"]) action Function(buy_crime_service, srv["id"]) text_size 16 yalign 0.5
            vbox:
                spacing 12 xsize 640
                frame:
                    background "#1e293bee" xfill True padding (16, 14)
                    vbox:
                        spacing 8
                        text "🎩 Power Broker & Placements" size 22 bold True color "#c084fc"
                        text ("Connexions : %d · Placements actifs : %d$ (+8%%/jour)" % (connections, club_investments)) size 17 color "#e2e8f0"
                        if club_improvements.get("broker", 0) == 0:
                            text "Débloquez « Réseau Power Broker » dans Travaux (1500$) pour investir !" size 16 color "#fbbf24"
                        else:
                            textbutton "📈 Investir 1000$" action Function(invest_club_money, 1000) text_size 17
                            textbutton "📉 Retirer 1000$" action Function(withdraw_club_money, 1000) text_size 17
                        textbutton "🎩 Acheter 10 Connexions (500$)" action Function(buy_connections_pack) text_size 17 text_color "#c084fc"

init python:
    nicole_date_type = "tennis"

    def set_girl_bo_role(gid, role_id):
        global last_event_msg
        g = get_girl(gid)
        if g:
            g["backOfficeRole"] = role_id
            last_event_msg = "📋 %s affectée au poste : %s." % (g["name"], role_id)

    def mystery_recruit_action():
        global money, last_event_msg
        if money < 300:
            last_event_msg = "300$ requis."
            return
        pool = stage_girls(["street", "academy"])
        if not pool:
            last_event_msg = "Plus aucune candidate disponible !"
            return
        g = random.choice(pool)
        money -= 300
        g["stage"] = "club"
        g["energy"] = 100
        last_event_msg = "❓ Surprise ! %s vient d'être recrutée au Club !" % g["name"]

    def lottery_recruit_action():
        global money, connections, last_event_msg
        if money < 250:
            last_event_msg = "250$ requis."
            return
        money -= 250
        pool = stage_girls(["street"])
        if pool and random.random() < 0.65:
            g = random.choice(pool)
            g["stage"] = "club"
            g["energy"] = 100
            last_event_msg = "🎰 JACKPOT Loterie ! %s rejoint le Venus's Club !" % g["name"]
        else:
            connections += 8
            last_event_msg = "🎰 Loterie : +8 Connexions Power Broker gagnées !"

    def spend_nicole_ap(kind):
        global nicole_ap, money, club_rep, last_event_msg
        if kind == "cash" and nicole_ap >= 10:
            nicole_ap -= 10
            money += 500
            last_event_msg = "💜 Nicole vous verse +500$."
        elif kind == "rep" and nicole_ap >= 12:
            nicole_ap -= 12
            club_rep = min(100, club_rep + 8)
            last_event_msg = "💜 Nicole booste la Réputation (+8)."
        elif kind == "open" and nicole_ap >= 15:
            nicole_ap -= 15
            for g in stage_girls(["club"]):
                g["openness"] = min(100, g["openness"] + 8)
            last_event_msg = "💜 Coaching Nicole : +8 Ouverture pour toute l'équipe !"
        else:
            last_event_msg = "PA Nicole insuffisants."

    def invest_club_money(amt):
        global money, club_investments, last_event_msg
        if money < amt:
            last_event_msg = "Fonds insuffisants."
            return
        money -= amt
        club_investments += amt
        last_event_msg = "📈 +%d$ investis au Power Broker (+8%%/jour)." % amt

    def withdraw_club_money(amt):
        global money, club_investments, last_event_msg
        take = min(amt, club_investments)
        club_investments -= take
        money += take
        last_event_msg = "📉 %d$ retirés des placements." % take

    def buy_connections_pack():
        global money, connections, last_event_msg
        if money < 500:
            last_event_msg = "500$ requis."
            return
        money -= 500
        connections += 10
        last_event_msg = "🎩 +10 Connexions Power Broker obtenues."

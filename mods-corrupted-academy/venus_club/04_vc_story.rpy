# Scénario officiel, dialogues Nicole & Nicolette Shea (Mafia Gespote) et Dates interactives

default vc_active_story = None
default vc_story_step = 0

init -1 python:
    VC_STORIES = {
        "nicole_intro": {
            "title": "Introduction — Bienvenue au Venus's Club",
            "bg": "Office",
            "portrait": "Nicole-portrait_small_02",
            "steps": [
                ("Nicole", "Hey boss ! Je suis votre nouvelle assistante, Nicole. Vous voici propriétaire d'un club très spécial."),
                ("Nicole", "Vous devez recruter des filles, améliorer l'équipement (bar, pharmacie, distributeurs, nouvelles cabines) et voter des politiques pour élargir les prestations."),
                ("Nicole", "La Réputation attire des clients plus riches. L'Influence et les Connexions ouvrent les portes de la Mafia Gespote, des Politiciens et des Power Brokers."),
                ("Nicole", "Commencez par recruter 3 filles et lancer votre première soirée en cabine. Je m'occupe des dossiers dans mon bureau !"),
            ],
            "reward_flag": "intro_seen",
            "reward_ap": 15,
        },
        "gespote_meeting": {
            "title": "La visiteuse du parking — Nicolette Shea (Mafia Gespote)",
            "bg": "Crime_Office",
            "portrait": "mafia_icon_1",
            "steps": [
                ("Nicole", "Euh, boss ? Nous avons une visiteuse assez... intimidante sur le parking. Elle porte un bandana sur le visage."),
                ("Nicolette Shea", "Hmmmph hmphmmh hmmphph ! ... Pardon, j'oublie toujours que je ne peux pas parler avec ce bandana. Le nom c'est Nicolette Shea."),
                ("Nicolette Shea", "Le Parrain Gespote a remarqué la montée de votre club. Pas de taxe de protection, rassurez-vous : il vous offre un partenariat."),
                ("Nicolette Shea", "Vous avez désormais accès à notre Bureau (Power Broker & Services Criminels) : livraison automatique de boissons, cigarettes, drogues, préservatifs, Coach, Masseur et Négociateur !"),
                ("Nicole", "Bon... on dirait qu'on a de nouveaux partenaires commerciaux. Servez bien leurs hommes en cabine pour gagner leur Influence !"),
            ],
            "reward_flag": "gespote_met",
            "reward_inf": 10,
        },
        "nicole_late_night": {
            "title": "Tard le soir dans le bureau de Nicole",
            "bg": "Door_To_Office_Late_At_Night",
            "portrait": "Nicole-portrait_small_12",
            "steps": [
                ("Narrateur", "Après la soirée, vous faites un dernier tour du club. Une fine raie de lumière filtre sous la porte du bureau de Nicole."),
                ("Boss", "Salut Nicole ! Tu travailles encore tard ce soir ?"),
                ("Nicole", "Oh, hey boss... Oui, une grosse journée. Tu sais, je pourrais presque être un robot du futur programmé pour gérer ce club."),
                ("Boss", "Le Sexminator ? Écoute, arrête un peu les dossiers et viens boire un verre avec moi un soir !"),
                ("Nicole", "... Avec plaisir ! Passe me voir au Bureau quand tu veux pour nos Dates, ou jette un œil à mes tenues et déblocages."),
            ],
            "reward_flag": "nicole_dates_unlocked",
            "reward_ap": 30,
        },
        "nicole_date_bar": {
            "title": "Date avec Nicole — Bar du quartier",
            "bg": "Office",
            "portrait": "Nicole-portrait_small_20",
            "steps": [
                ("Nicole", "C'est agréable de sortir un peu du bureau... Tu sais que les clients arrêtent pas de me regarder dans cette robe ?"),
                ("Boss", "Tu es aussi séduisante que toutes les filles du club, Nicole. Peut-être même plus grâce au mystère."),
                ("Nicole", "Flatteur ! Bon... puisque tu as été adorable ce soir, je vais réfléchir à t'aider un peu en cabine quand le club est débordé..."),
            ],
            "reward_flag": "nicole_bar_date",
            "reward_ap": 25,
            "reward_openness": 12,
        },
        "nicole_date_tennis": {
            "title": "Date avec Nicole — Match de Tennis",
            "bg": "Tennis_date_1",
            "portrait": "Nicole-portrait_small_28",
            "steps": [
                ("Nicole", "Le tennis ? J'y ai joué quelques fois. Prêt à te faire écraser sur le court, boss ?"),
                ("Narrateur", "Après un match acharné sous le soleil, Nicole s'approche essoufflée dans sa tenue de tennis."),
                ("Nicole", "J'ai adoré cette journée ! Tu sais... je commence vraiment à apprécier travailler pour toi, même pour des shows un peu plus osés."),
            ],
            "reward_flag": "nicole_tennis_date",
            "reward_ap": 35,
            "reward_openness": 15,
        },
    }

    def vc_start_story(story_id):
        if story_id in VC_STORIES:
            renpy.store.vc_active_story = story_id
            renpy.store.vc_story_step = 0

    def vc_story_next():
        sid = renpy.store.vc_active_story
        st_data = VC_STORIES.get(sid)
        if not st_data:
            renpy.store.vc_active_story = None
            return
        if renpy.store.vc_story_step + 1 < len(st_data["steps"]):
            renpy.store.vc_story_step += 1
        else:
            st = vc_ensure_state()
            flag = st_data.get("reward_flag")
            first_time = flag and (flag not in st.story_flags)
            if flag:
                st.story_flags.add(flag)
            if first_time or sid.startswith("nicole_date_"):
                ap = int(st_data.get("reward_ap", 0))
                inf = int(st_data.get("reward_inf", 0))
                op = int(st_data.get("reward_openness", 0))
                st.assistant_points += ap
                st.influence += inf
                st.assistant_openness = min(100, st.assistant_openness + op)
                st.nicole_portrait_idx = min(35, st.nicole_portrait_idx + 3)
                if sid.startswith("nicole_date_"):
                    st.nicole_dates_count += 1
                vc_set_msg((True, f"Scène terminée ! +{ap} Pts Nicole" + (f", +{inf} Inf" if inf else "") + (f", +{op} Openness" if op else "")))
            renpy.store.vc_active_story = None
            renpy.store.vc_story_step = 0

    def vc_story_close():
        renpy.store.vc_active_story = None
        renpy.store.vc_story_step = 0

screen vc_story_overlay():
    $ sid = vc_active_story
    $ sdata = VC_STORIES.get(sid)
    if sdata:
        $ steps = sdata["steps"]
        $ idx = min(vc_story_step, len(steps) - 1)
        $ speaker, line = steps[idx]
        $ sbg = vc_ui(sdata.get("bg", "Office"))
        $ sport = vc_ui(sdata.get("portrait", "Nicole-portrait_small_02"))
        frame:
            background Solid("#05020AE8")
            xpos 0
            ypos 0
            xsize 1920
            ysize 1080
            padding (60, 40)
            vbox:
                xalign 0.5
                spacing 16
                hbox:
                    xsize 1500
                    text "[vc_safe_txt(sdata['title'])]" size 28 bold True color "#ffd166"
                    textbutton "Fermer":
                        xalign 1.0
                        background Solid("#7f1d1d")
                        hover_background Solid("#dc2626")
                        padding (16, 8)
                        text_size 18
                        text_color "#ffffff"
                        action Function(vc_story_close)

                frame:
                    background Solid("#120820")
                    xsize 1500
                    ysize 580
                    padding (20, 20)
                    hbox:
                        spacing 24
                        if sbg:
                            add Transform(sbg, xysize=(920, 520), fit="cover") yalign 0.5
                        if sport:
                            add Transform(sport, xysize=(440, 520), fit="contain") yalign 0.5

                frame:
                    background Solid("#1a0d2eF0")
                    xsize 1500
                    ysize 240
                    padding (28, 22)
                    vbox:
                        spacing 12
                        text "[vc_safe_txt(speaker)]" size 26 bold True color "#ff5fb2"
                        text "[vc_safe_txt(line)]" size 22 color "#ffffff"
                        hbox:
                            xalign 1.0
                            spacing 12
                            text "([idx + 1] / [len(steps)])" size 17 color "#94a3b8" yalign 0.5
                            textbutton ("Terminer" if idx + 1 >= len(steps) else "Suivant >"):
                                background Solid("#16a34a")
                                hover_background Solid("#22c55e")
                                padding (24, 12)
                                text_size 20
                                text_bold True
                                text_color "#ffffff"
                                action Function(vc_story_next)

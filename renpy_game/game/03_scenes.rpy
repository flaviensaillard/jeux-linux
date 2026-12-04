define narrator = Character(None)
define gspeaker = Character("[_speaker_name]", color="#ffffff")
define nicole = Character("Nicole Aniston", color="#ffffff")

default _speaker_name = "Élève"
default _current_girl = None

transform vn_bg_pos:
    xalign 0.5
    yalign 0.5
    xysize (1920, 1080)
    fit "cover"

transform vn_girl_pos:
    xalign 0.5
    ypos 800
    yanchor 1.0
    ysize 760
    fit "contain"

label start:
    $ sync_girls_from_disk()
    $ current_screen_name = "city_map_screen"
    scene black
    show expression "academy/bg/city_map.webp" as bg at vn_bg_pos
    show expression "club/girls/nicole_aniston/portrait.webp" as char at vn_girl_pos with dissolve
    nicole "Bienvenue dans la version Ren'Py unifiée de Corrupted Academy & Venus's Club !"
    nicole "Tes GirlPacks, les cours en classe, les cabines, l'infirmerie et ton Ollama local fonctionnent directement ici."
    hide char with dissolve
    jump hub_loop

label hub_loop:
    while True:
        $ renpy.call_screen(current_screen_name)
    return

label vn_group_lesson:
    $ _cls = [x for x in girls if x["stage"] in ("academy", "mother", "street")]
    $ if not _cls: _cls = list(girls)
    $ _lead = _cls[0]
    $ _speaker_name = _lead["fullName"]
    $ _pimg = get_girl_portrait(_lead, "academy")
    scene black
    show expression "academy/bg/classroom.webp" as bg at vn_bg_pos
    show expression _pimg as char at vn_girl_pos with dissolve

    narrator "Toutes les élèves ([len(_cls)] présentes) s'installent dans la salle de classe. Quel cours veux-tu donner aujourd'hui ?"

    menu:
        "📚 Cours académique classique (+8 Notes, +4 Affection à toute la classe)":
            python:
                for g in _cls:
                    g["grades"] = min(100, g["grades"] + 8)
                    g["affection"] = min(100, g["affection"] + 4)
                    g["examsTaken"] += 1
                store.prestige += 4
            gspeaker "Tout le monde a pris des notes, c'était super clair Monsieur le Directeur !"
        "🔥 Cours d'émancipation & confiance (+10 Corruption, +8 Naturisme à toutes)":
            python:
                for g in _cls:
                    g["corruption"] = min(100, g["corruption"] + 10)
                    g["naturism"] = min(100, g["naturism"] + 8)
                    g["openness"] = min(100, g["openness"] + 6)
                    g["examsTaken"] += 1
                store.reputation += 3
            gspeaker "On dirait que toute la classe se sent déjà beaucoup plus à l'aise avec vous..."
        "⚡ Exercice de discipline (+10 Obéissance, +5 Notes à toutes)":
            python:
                for g in _cls:
                    g["obedience"] = min(100, g["obedience"] + 10)
                    g["grades"] = min(100, g["grades"] + 5)
                    g["examsTaken"] += 1
                store.prestige += 3
            gspeaker "Oui Directeur ! Nous ferons tout ce que vous demanderez."

    hide char with dissolve
    $ current_screen_name = "classroom_screen"
    jump hub_loop

label vn_explore_location:
    $ _loc = next((l for l in CITY_LOCS if l["id"] == current_loc_id), CITY_LOCS[0])
    if _loc["id"] == "academy":
        $ current_screen_name = "academy_office_screen"
        jump hub_loop
    if _loc["id"] == "shoot_studio":
        jump vn_studio_shoot

    $ _street_g = generate_street_girl(_loc)
    $ _speaker_name = _street_g["fullName"]
    $ _pimg = get_girl_portrait(_street_g, "academy")
    scene black
    show expression _loc["bg"] as bg at vn_bg_pos
    show expression _pimg as char at vn_girl_pos with dissolve

    narrator "Tu croises [_street_g['fullName']] près de [_loc['name']]."
    gspeaker "Salut ! On se connaît ? Vous travaillez dans le coin ?"

    menu:
        "Lui proposer d'intégrer Corrupted Academy":
            $ _street_g["stage"] = "academy"
            $ girls.append(_street_g)
            $ prestige += 4
            gspeaker "Une bourse à Corrupted Academy ? Carrément, je m'inscris dès aujourd'hui !"
            narrator "[_street_g['fullName']] a rejoint Corrupted Academy."
        "Lui proposer directement une place au Venus's Club (-300$)":
            if money >= 300:
                $ money -= 300
                $ _street_g["stage"] = "club"
                $ _street_g["openness"] = max(40, _street_g["openness"])
                $ girls.append(_street_g)
                $ reputation += 4
                gspeaker "Le Venus's Club ? J'ai entendu dire que les pourboires y sont incroyables. J'accepte !"
            else:
                narrator "Tu n'as pas 300$ sur toi. Tu gardes son numéro pour plus tard."
                $ girls.append(_street_g)
        "Prendre juste son contact et continuer la promenade":
            $ girls.append(_street_g)
            gspeaker "À bientôt peut-être !"

    hide char with dissolve
    jump hub_loop

label vn_studio_shoot:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _pimg = get_girl_portrait_stage(_g, "bikini")
    scene black
    show expression "academy/bg/shoot_studio.webp" as bg at vn_bg_pos
    show expression _pimg as char at vn_girl_pos with dissolve
    narrator "Séance photo au Studio Prestige avec [_g['fullName']]."
    $ _g["naturism"] = min(100, _g["naturism"] + 8)
    $ _g["openness"] = min(100, _g["openness"] + 6)
    $ prestige += 5
    $ reputation += 3
    $ _speaker_name = _g["fullName"]
    gspeaker "Merci pour la séance ! Ces photos vont faire un carton."
    hide char with dissolve
    $ current_screen_name = "academy_office_screen"
    jump hub_loop

label vn_exam_scene:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _speaker_name = _g["fullName"]
    $ _stage_key = "clothed"

    while True:
        $ _pimg = get_girl_portrait_stage(_g, _stage_key)
        $ _vids = find_local_videos(_g, "academy")
        scene black
        show expression "academy/bg/classroom.webp" as bg at vn_bg_pos
        show expression _pimg as char at vn_girl_pos with dissolve

        narrator "Salle de Classe avec [_g['fullName']] — Notes : [_g['grades']]/100 | Corruption : [_g['corruption']]/100 | Affection : [_g['affection']]/100 | Obéissance : [_g['obedience']]/100"

        menu:
            "💬 Cours individuel (+Notes, +Affection)":
                $ _g["grades"] = min(100, _g["grades"] + 10)
                $ _g["affection"] = min(100, _g["affection"] + 8)
                $ _g["examsTaken"] += 1
                gspeaker "Merci Directeur, j'ai bien compris ce que vous attendez de moi."
            "🔥 Exercice d'audace (+Corruption, +Naturisme)":
                $ _g["corruption"] = min(100, _g["corruption"] + 12)
                $ _g["naturism"] = min(100, _g["naturism"] + 10)
                $ _g["openness"] = min(100, _g["openness"] + 8)
                $ _g["examsTaken"] += 1
                gspeaker "C'est un peu osé... mais j'aime bien vous faire plaisir."
            "⚡ Test d'obéissance (+Obéissance, +Notes)":
                $ _g["obedience"] = min(100, _g["obedience"] + 12)
                $ _g["grades"] = min(100, _g["grades"] + 6)
                $ _g["examsTaken"] += 1
                gspeaker "Bien sûr, je ferai exactement ce que vous demandez."
            "👗 Changer la tenue du cours ([_stage_key])":
                menu:
                    "Tenue normale":
                        $ _stage_key = "clothed"
                    "Bikini":
                        $ _stage_key = "bikini"
                    "Lingerie":
                        $ _stage_key = "underwear"
                    "Topless":
                        $ _stage_key = "topless"
                    "Complètement nue":
                        $ _stage_key = "bare"
            "🎬 Lire une vidéo locale de [_g['firstName']] ([len(_vids)] trouvée(s))" if len(_vids) > 0:
                $ _vpath = _vids[0]
                $ renpy.movie_cutscene(_vpath)
            "🎓 Décerner son diplôme maintenant" if is_eligible_graduation(_g):
                jump vn_graduate_now
            "← Retour en Salle de Classe":
                hide char with dissolve
                $ current_screen_name = "classroom_screen"
                jump hub_loop
            "← Retour au Bureau":
                hide char with dissolve
                $ current_screen_name = "academy_office_screen"
                jump hub_loop

    return

label vn_graduation_list:
    $ _elig = [x for x in girls if is_eligible_graduation(x)]
    scene black
    show expression "academy/bg/graduation.webp" as bg at vn_bg_pos
    if len(_elig) == 0:
        narrator "Aucune élève n'est encore éligible au diplôme (il faut : Notes >= 55/100, Corruption >= 35/100 et 2+ examens)."
        $ current_screen_name = "academy_office_screen"
        jump hub_loop
    $ selected_girl_id = _elig[0]["id"]
    jump vn_graduate_now

label vn_graduate_now:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _speaker_name = _g["fullName"]
    $ _pimg = get_girl_portrait(_g, "academy")
    scene black
    show expression "academy/bg/graduation.webp" as bg at vn_bg_pos
    show expression _pimg as char at vn_girl_pos with dissolve

    narrator "Cérémonie de remise des diplômes pour [_g['fullName']] !"
    gspeaker "Je suis prête pour la suite... Le Venus's Club m'attire beaucoup !"

    menu:
        "L'envoyer directement dans l'équipe active du Venus's Club":
            $ graduate_girl_to(_g, "club")
            narrator "[_g['fullName']] rejoint directement les cabines du Venus's Club avec ses stats converties !"
            hide char with dissolve
            $ current_screen_name = "club_hub_screen"
            jump hub_loop
        "La placer dans le vivier des Diplômées (recrutable avec rabais)":
            $ graduate_girl_to(_g, "alumni")
            narrator "[_g['fullName']] attend maintenant dans le Recrutement du Club avec un gros rabais Alumni."
            hide char with dissolve
            $ current_screen_name = "academy_office_screen"
            jump hub_loop

label vn_booth_clip:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _vids = find_local_videos(_g, "club")
    if len(_vids) > 0:
        $ renpy.movie_cutscene(_vids[0])
    $ current_screen_name = "club_booths_screen"
    jump hub_loop

label vn_ai_chat_pick:
    $ current_screen_name = "ai_chat_picker_screen"
    jump hub_loop

label vn_ai_chat:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _speaker_name = _g["fullName"]
    $ _pimg = get_girl_portrait(_g, "auto")
    $ _bg = "club/bg/office.webp" if _g["stage"] == "club" else "academy/bg/bedroom.webp"

    scene black
    show expression _bg as bg at vn_bg_pos
    show expression _pimg as char at vn_girl_pos with dissolve
    gspeaker "Tu voulais me voir en privé ? De quoi veux-tu parler ?"

    while True:
        $ _msg = renpy.input("Écris librement à %s (laisse vide + Entrée pour quitter) :" % _g["firstName"], length=220).strip()
        if not _msg:
            hide char with dissolve
            jump hub_loop
        $ _reply = ask_ollama_girl(_g, _msg)
        gspeaker "[_reply]"

    return

label vn_birth_choice:
    $ _bgirl = next((x for x in girls if x["id"] == pending_birth_girl_id), girls[0])
    $ _speaker_name = _bgirl["fullName"]
    $ _pimg = get_girl_portrait(_bgirl, "auto")
    scene black
    show expression "academy/bg/bedroom.webp" as bg at vn_bg_pos
    show expression _pimg as char at vn_girl_pos with dissolve

    narrator "[_bgirl['fullName']] vient d'accoucher ! Elle est en congé post-partum (2 jours) et passe en mode Lactation."
    gspeaker "Comment veux-tu qu'on organise la garde du bébé ?"

    menu:
        "Nurserie VIP du Venus's Club":
            $ babies_in_club += 1
            $ _bgirl["lifeEvents"].append("Bébé accueilli à la Nurserie du Club")
        "Crèche des Mères de Corrupted Academy":
            $ babies_in_academy += 1
            $ _bgirl["lifeEvents"].append("Bébé confié à la Crèche de l'Académie")
        "Adoption VIP discrète (+800$)":
            $ babies_adopted += 1
            $ money += 800
            $ _bgirl["lifeEvents"].append("Adoption VIP organisée")

    $ pending_birth_girl_id = None
    hide char with dissolve
    jump hub_loop

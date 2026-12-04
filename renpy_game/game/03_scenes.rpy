define narrator = Character(None)
define gspeaker = Character("[_speaker_name]", color="#fb7185")
define nicole = Character("Nicole Aniston", color="#f472b6")

default _speaker_name = "Élève"
default _current_girl = None

label start:
    scene expression "academy/bg/city_map.webp" with dissolve
    show expression "club/girls/nicole_aniston/portrait.webp" at right with dissolve
    nicole "Bienvenue dans la version Ren'Py unifiée de Corrupted Academy & Venus's Club !"
    nicole "Tes GirlPacks, les stats croisées, les cabines, l'infirmerie et même ton Ollama local fonctionnent directement ici."
    hide expression "club/girls/nicole_aniston/portrait.webp" with dissolve
    jump hub_loop

label hub_loop:
    while True:
        call screen city_map_screen
    return

label vn_explore_location:
    $ _loc = next((l for l in CITY_LOCS if l["id"] == current_loc_id), CITY_LOCS[0])
    if _loc["id"] == "academy":
        call screen academy_office_screen
        jump hub_loop
    if _loc["id"] == "shoot_studio":
        jump vn_studio_shoot

    $ _street_g = generate_street_girl(_loc)
    $ _speaker_name = _street_g["fullName"]
    $ _pimg = get_girl_portrait(_street_g, "academy")
    scene expression _loc["bg"] with dissolve
    show expression _pimg at center with dissolve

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

    hide expression _pimg with dissolve
    jump hub_loop

label vn_studio_shoot:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _pimg = get_girl_portrait_stage(_g, "bikini")
    scene expression "academy/bg/shoot_studio.webp" with dissolve
    show expression _pimg at center with dissolve
    narrator "Séance photo au Studio Prestige avec [_g['fullName']]."
    $ _g["naturism"] = min(100, _g["naturism"] + 8)
    $ _g["openness"] = min(100, _g["openness"] + 6)
    $ prestige += 5
    $ reputation += 3
    $ _speaker_name = _g["fullName"]
    gspeaker "Merci pour la séance ! Ces photos vont faire un carton."
    hide expression _pimg with dissolve
    call screen academy_office_screen
    jump hub_loop

label vn_exam_scene:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _speaker_name = _g["fullName"]
    $ _stage_key = "clothed"

    while True:
        $ _pimg = get_girl_portrait_stage(_g, _stage_key)
        $ _vids = find_local_videos(_g, "academy")
        scene expression "academy/bg/classroom.webp" with dissolve
        show expression _pimg at center with dissolve

        narrator "Examen privé avec [_g['fullName']] — Notes : [_g['grades']]/100 | Corruption : [_g['corruption']]/100 | Affection : [_g['affection']]/100 | Obéissance : [_g['obedience']]/100"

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
            "👗 Changer la tenue de l'examen ([_stage_key])":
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
            "← Retour au Bureau":
                hide expression _pimg with dissolve
                call screen academy_office_screen
                jump hub_loop

    return

label vn_graduation_list:
    $ _elig = [x for x in girls if is_eligible_graduation(x)]
    scene expression "academy/bg/graduation.webp" with dissolve
    if len(_elig) == 0:
        narrator "Aucune élève n'est encore éligible au diplôme (il faut : Notes >= 55/100, Corruption >= 35/100 et 2+ examens)."
        call screen academy_office_screen
        jump hub_loop
    $ selected_girl_id = _elig[0]["id"]
    jump vn_graduate_now

label vn_graduate_now:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _speaker_name = _g["fullName"]
    $ _pimg = get_girl_portrait(_g, "academy")
    scene expression "academy/bg/graduation.webp" with dissolve
    show expression _pimg at center with dissolve

    narrator "Cérémonie de remise des diplômes pour [_g['fullName']] !"
    gspeaker "Je suis prête pour la suite... Le Venus's Club m'attire beaucoup !"

    menu:
        "L'envoyer directement dans l'équipe active du Venus's Club":
            $ graduate_girl_to(_g, "club")
            narrator "[_g['fullName']] rejoint directement les cabines du Venus's Club avec ses stats converties !"
            hide expression _pimg with dissolve
            call screen club_hub_screen
        "La placer dans le vivier des Diplômées (recrutable avec rabais)":
            $ graduate_girl_to(_g, "alumni")
            narrator "[_g['fullName']] attend maintenant dans le Recrutement du Club avec un gros rabais Alumni."
            hide expression _pimg with dissolve
            call screen academy_office_screen

    jump hub_loop

label vn_booth_clip:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _vids = find_local_videos(_g, "club")
    if len(_vids) > 0:
        $ renpy.movie_cutscene(_vids[0])
    call screen club_booths_screen
    jump hub_loop

label vn_ai_chat_pick:
    scene expression "academy/bg/bedroom.webp" with dissolve
    menu:
        "Parler avec Elsa Jean":
            $ selected_girl_id = "elsa_jean"
        "Parler avec Nicole Aniston (Club)":
            $ selected_girl_id = "nicole_aniston" if any(x["id"] == "nicole_aniston" for x in girls) else girls[0]["id"]
        "Parler avec Alexa Flexy":
            $ selected_girl_id = "alexa_flexy" if any(x["id"] == "alexa_flexy" for x in girls) else girls[0]["id"]
        "Parler avec Piper Perri":
            $ selected_girl_id = "piper_perri" if any(x["id"] == "piper_perri" for x in girls) else girls[0]["id"]
        "← Retour":
            jump hub_loop
    jump vn_ai_chat

label vn_ai_chat:
    $ _g = next((x for x in girls if x["id"] == selected_girl_id), girls[0])
    $ _speaker_name = _g["fullName"]
    $ _pimg = get_girl_portrait(_g, "auto")
    $ _bg = "club/bg/office.webp" if _g["stage"] == "club" else "academy/bg/bedroom.webp"

    scene expression _bg with dissolve
    show expression _pimg at center with dissolve
    gspeaker "Tu voulais me voir en privé ? De quoi veux-tu parler ?"

    while True:
        $ _msg = renpy.input("Écris librement à %s (laisse vide pour quitter) :" % _g["firstName"], length=220).strip()
        if not _msg:
            hide expression _pimg with dissolve
            jump hub_loop
        $ _reply = ask_ollama_girl(_g, _msg)
        gspeaker "[_reply]"

    return

label vn_birth_choice:
    $ _bgirl = next((x for x in girls if x["id"] == pending_birth_girl_id), girls[0])
    $ _speaker_name = _bgirl["fullName"]
    $ _pimg = get_girl_portrait(_bgirl, "auto")
    scene expression "academy/bg/bedroom.webp" with dissolve
    show expression _pimg at center with dissolve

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
    hide expression _pimg with dissolve
    jump hub_loop

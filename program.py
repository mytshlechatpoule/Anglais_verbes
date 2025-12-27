#les lignes sont trop longues mais nique pep 8
#imports
import sys
import random as rd
import os
import json

#lecture du fichier
print("Lecture des fichiers...")
file_path = os.path.join(os.getcwd(), "verbs.json")
with open(file_path, "r") as file:
    dictionnaire = json.load(file)

#fonctions logiques pour le minijeu "tour". Le but est que les verbes maîtrisés aient une plus faible probabilité d'être demandés.
#normalisation des poids
def poids_normalises(poids):
    total = sum(poids)
    return [p / total for p in poids]

#calcul des nouveaux poids à la fin d'une question
def nouveaux_poids(rs, result, alpha=0.1, beta=0.15, min_poids=0.0052, max_poids=0.96):
    global poids
    ancien_poids = poids[verbes.index(result)]
    if rs == False:
        nouveau_poids = ancien_poids * (1 + beta)
    elif rs == True:
        nouveau_poids = ancien_poids * (1 - alpha)
    else:
        print("Erreur lors de la mise à jour des poids.")
        nouveau_poids = ancien_poids
    nouveau_poids = min(max_poids, max(min_poids, nouveau_poids))
    poids[verbes.index(result)] = nouveau_poids
    poids = poids_normalises(poids)

#initialisation de listes, plus faciles à utiliser que le dictionnaire
verbes = [cle for cle, valeur in dictionnaire.items()]
#normalisation des poids, au cas où ils ne sont pas valides dans le dictionnaire importé
poids = poids_normalises([dictionnaire[x]["poids"] for x in verbes])

#gestionnaire de commandes dynamique
#commandes accessibles depuis le menu home (pour + de détails lire le contenu de la commande help)
def cmd_help():
    print("Ensemble des commandes disponibles (enlever les guillemets) : \n"
          " 1. Commandes accessibles depuis le menu home : \n"
          "  '!newtour' : Lancer un quiz classique. \n"
          "  '!newtest' : Lancer un test. Vous serez testé sur 20 verbes et obtiendrez une note. \n"
          "  '!close' : Fermer le programme. \n"
          " 2. Commandes accessibles depuis un quiz classique ou un test : \n"
          "  '!exit' : Retour au menu home. Vos données pourront être sauvegardées si vous vous trouvez dans un quiz classique. \n"
          "  '!stx' : Afficher les détails de la syntaxe à utiliser pendant la partie. \n"
          "  '!info' : Donner plus de détails sur la partie en cours.")

def cmd_newtour():
    tour()
def cmd_newtest():
    test()

def cmd_save():
    global file
    for x in range(len(poids)) :
        dictionnaire[verbes[x]]["poids"] = poids[x]
    with open(file_path, "w+") as file:
        json.dump(dictionnaire, file, indent=4, ensure_ascii=False)
    print("Progression sauvegardée !")

def cmd_close():
    print("Fermeture du programme...")
    sys.exit()


#commandes accessibles depuis les minijeux
def cmd_exit(contexte=""):
    global verif_boucle1, verif_boucle2, exit_forced
    if contexte == "tour":
        close = input("Voulez-vous sauvegarder ? [o/n]")
        if close == "o":
            cmd_save()
    verif_boucle1 = False
    verif_boucle2 = False
    exit_forced = True

def cmd_stx():
    print("La syntaxe à adopter lorse que vous interagissez avec un quiz est : base verbale, preterit, participe")

def cmd_info(contexte):
    if contexte == "tour":
        print("En savoir plus sur le quiz classique : le quiz classique est un minijeu qui a pour but de vous aider à apprendre les verbes irréguliers."
              " Le but du jeu est de savoir traduire correctement les différentes formes des verbes demandés. Un algorithme de probabilités pondérées permet que moins vous connaîtrez un verbe,"
              " plus il vous sera demandé. Cela vous permet de travailler vos lacunes tout en restant au point sur vos points forts.")
    elif contexte == "test":
        print("En savoir plus sur le test : le test est une épreuve similaire à un contrôle écrit sur les verbes irréguliers. Vous aurez 20 verbes irréguliers"
              " aléatoires à traduire sous leurs différentes formes (base, prétérit, participe). Chaque forme correctement traduite vous rapportera un point."
              " Au final, la note / 60 est ramenée sur 20 et vous donne une idée de ce que vous pourriez obtenir en contrôle.")

#dictionnaire pour mapper les commandes et définir où elles sont accessibles
cmd_dict = {
    "home" : {
        "cmd_list": ["!newtour", "!close", "!help", "!newtest"],
        "!newtour": cmd_newtour,
        "!newtest": cmd_newtest,
        "!close": cmd_close,
        "!help": cmd_help
    },
    "tour": {
        "cmd_list": ["!exit", "!stx", "!help", "!info"],
        "!exit": lambda : cmd_exit("tour"),
        "!stx": cmd_stx,
        "!help": cmd_help,
        "!info": lambda : cmd_info("tour")
    },
    "test": {
        "cmd_list": ["!exit", "!help", "!stx", "!info"],
        "!exit": cmd_exit,
        "!help": cmd_help,
        "!stx": cmd_stx,
        "!info": lambda : cmd_info("test")
    }
}

#module permettant d'effectuer une commande
def cmd(message, contexte, erreur):
    cmd = input(message)
    if cmd in cmd_dict[contexte]["cmd_list"]:
        cmd_dict[contexte][cmd]()
        return "Cmd_effect"
    elif cmd not in cmd_dict[contexte]["cmd_list"]:
        print(erreur)
        return cmd

#logique du menu home
def home():
    while True:
        cmd("Menu home >>> ", "home", "Commande inconnue. Entrez !help pour afficher la liste des commandes.")

#logique du quiz classique
def tour():
    global verif_boucle1, verif_boucle2
    verif_boucle1 = True
    verif_boucle2 = True
    while verif_boucle1:
        resultat = rd.choices(verbes, weights=poids, k=1)[0]
        while verif_boucle2:
            choix = cmd(f"Entrez commande ou verbe {resultat} >>> ", "tour", "")
            if choix != "Cmd_effect":
                choix = choix == ", ".join(dictionnaire[resultat]["conjugaison"])
                if choix :
                    print("Bonne réponse !")
                else:
                    print(f"Mauvaise réponse. La bonne réponse était : {', '.join(dictionnaire[resultat]["conjugaison"])}")
                nouveaux_poids(choix, resultat)
                break
    home()

#logique du test
def test():
    note = 0
    global verif_boucle1, exit_forced
    exit_forced = False
    verif_boucle1 = True
    for x in range(20):
        note_exo = 0
        resultat = rd.choice(verbes)
        while verif_boucle1:
            choix = cmd(f"({x+1}). Quelle est la traduction du verbe {resultat} ? >>> ", "test", "")
            if choix != "Cmd_effect":
                choix = choix.replace(" ", "")
                choix = choix.split(",")
                if len(choix) == len(dictionnaire[resultat]["conjugaison"]):
                    for y in range(len(choix)):
                        if choix[y] == dictionnaire[resultat]["conjugaison"][y]:
                            note_exo += 1
                note += note_exo
                break
    if not exit_forced:
        note = (note / 60) * 20
        if note < 10 :
            print (f"Bien tenté ! Vous avez obtenu {note} / 20. Il vous reste encore un peu de travail pour avoir la moyenne.")
        elif 10 < note < 16:
            print(f"Pas mal ! Vous avez obtenu {note} / 20. Encore un peu de travail et vous serez au point pour les verbes irréguliers.")
        elif 16 < note < 20:
            print(f"Excellent ! Vous avez obtenu {note} / 20. Vous êtes désormais un fin connaisseur des verbes irréguliers !")
        elif note == 20:
            print(f"Incroyable ! Vous avez obtenu {note} / 20 ! Vous êtes un expert des verbes irréguliers et pouvez vous attendre à une bonne note au contrôle.")
        else :
            print("Erreur lors du calcul des points.")
    home()

#appel de home pour initialiser le programme
home()
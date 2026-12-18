import builtins
from time import sleep
import enum
import pymongo
import os
import random

from rich.console import Console
from rich.panel import Panel
from rich.columns import Columns
from rich.align import Align


TEAM_SIZE = 3

TOP_SCORES_COUNT = 3

# _print = builtins.print


# def print(*args, **kwargs):
# _print(*args, **kwargs)
# sleep(0.5)


# Ouvrir DB

# BOUCLE INFINI
# 	Faire choisir utilisateur
# 		recuperer un choix valide (message, options, erreur)
# 			tant que INFINI
# 				Afficher les options
# 				demander un choix
# 				si choix est valid
# 					renvoyer le choix
# 				erreur()
# 			Validite:
# 				verifier que le choix est un entier
# 				verifier que le choix est dans un interval

class Joueur:
	def __init__(self, name):
		self.name = name
		self.waves = 0
		self.actual_wave = 0

	def to_db_score(self):
		return {"player_name": self.name, "waves": self.waves}


def afficher_score(joueur):
	print(f"Score de {joueur.name}: {joueur.waves}")


def creer_joueur(db):
	nom_joueur = recuperer_nom_valide(db)

	return Joueur(nom_joueur)


def recuperer_nom_valide(db):
	while True:
		nom = input("Entrez le nom du joueur: ")
		nom = nom.strip()
		if est_nom_valide(nom, db):
			return nom
		print("Nom invalide ou déjà utilisé, veuillez réessayer.")


def est_nom_valide(nom, db):
	if len(nom) < 3 or len(nom) > 20:
		return False
	if not est_nom_unique(nom, db):
		return False
	return True


def est_nom_unique(nom, db):
	if db["scores"].find_one({"player_name": nom}):
		return False
	return True


# 				Creer une equipe
# 					recuperer perso depuis la DB
# 					Boucle tant que l'equipe n'est pas complete
# 						Afficher equipe
# 						creer la liste des persos dispo (persos, team)
# 						recuperer un choix valide (persos dispos)
# 						Ajouter le perso choisi a l'equipe
def creer_equipe(db):
	persos_db = recuperer_persos_db(db)
	equipe = []
	while not est_equipe_complete(equipe):
		# afficher_equipe(equipe)
		persos_dispo = creer_liste_persos_dispo(persos_db, equipe)
		choix = get_perso_choice(persos_dispo)
		equipe.append(persos_dispo[choix - 1])
	return equipe


def creer_liste_persos_dispo(persos_db, equipe):
	persos_dispo = persos_db.copy()
	for perso in equipe:
		if perso in persos_dispo:
			persos_dispo.remove(perso)
	return persos_dispo


def afficher_equipe(equipe):
	for i in range(TEAM_SIZE):
		if i < len(equipe):
			print(f"{i + 1}. {create_perso_message(equipe[i])}")
		else:
			print(f"{i + 1}. [Vide]")


def est_equipe_complete(equipe):
	return len(equipe) >= TEAM_SIZE


def recuperer_persos_db(db):
	return list(db["characters"].find())


def create_perso_message(perso):
	return f"{perso['name']} - ATK : {perso['attack']} - HP : {perso['hp']} - DEF : {perso['defense']}"


def create_persos_message(persos):
	message = "Choisissez un perso parmi les suivants:"
	return message


def get_perso_choice(persos):
	message = create_persos_message(persos)
	persos_choice = [create_perso_message(perso) for perso in persos]
	choice = get_valid_choice(message, persos_choice, error_message_choice)
	return choice


# ==================== Equipements et objets ====================

# Collection items (DB)
# 	Creer une collection items dans la DB
# 	Chaque item a
# 		name : nom de l'item
# 		type : arme, armure ou consommable
# 		bonus_attack : bonus d'attaque
# 		bonus_hp : bonus de vie
# 		bonus_defense : bonus de defense
# 		soin : points de vie rendus (consommables seulement)
# 	Chaque perso de l'equipe a une liste equipements (vide au debut)
# 	Le joueur a un inventaire : liste des items possedes (vide au debut)

# recuperer items db (db)
# 	recuperer tous les documents de la collection items

# create item message (item)
# 	construire le texte d'un item : nom, type, bonus attaque, bonus vie, bonus defense

# get item choice (items)
# 	creer le message de la question
# 	creer la liste des textes de chaque item
# 	recuperer un choix valide (message, options, erreur)
# 	renvoyer le choix (numero a partir de 1)

# equiper item (perso, item)
# 	si le type de l'item est consommable
# 		renvoyer faux (un consommable ne s'equipe pas)
# 	si le perso a deja un equipement de ce type
# 		le retirer d'abord
# 	ajouter l'item a la liste equipements du perso
# 	renvoyer vrai

# retirer item (perso, type)
# 	Pour chaque equipement du perso
# 		si son type correspond
# 			le retirer de la liste
# 			renvoyer l'item retire
# 	renvoyer rien

# calculer stats finales (perso)
# 	copier les stats de base du perso (attaque, hp, defense)
# 	Pour chaque equipement du perso
# 		ajouter le bonus d'attaque
# 		ajouter le bonus de vie
# 		ajouter le bonus de defense
# 	renvoyer les stats finales

# utiliser objet (membre, objet)
# 	si l'objet n'est pas un consommable
# 		renvoyer faux
# 	si le membre est mort
# 		renvoyer faux
# 	rendre les HP du membre (maximum = HP max)
# 	retirer l'objet de l'inventaire du joueur
# 	renvoyer le message : membre utilise objet

# afficher inventaire (joueur)
# 	Pour chaque item de l'inventaire
# 		afficher le texte de l'item
# 	si l'inventaire est vide
# 		afficher [Vide]

# gagner item apres vague (db, joueur)
# 	recuperer les items depuis la DB
# 	selectionner un item au hasard
# 	ajouter l'item a l'inventaire du joueur
# 	afficher le message : objet obtenu

# equiper l'equipe (joueur, equipe)
# 	Boucle tant que le joueur veut equiper
# 		afficher inventaire
# 		recuperer un choix valide (items + Terminer)
# 		si Terminer
# 			sortir de la boucle
# 		recuperer un choix valide (membre de l'equipe)
# 		equiper l'item choisi sur le membre

# Integration dans le jeu
# 	lancer combat a mort
# 		apres chaque vague gagnee
# 			gagner item apres vague
# 			equiper l'equipe
# 	infliger degats
# 		utiliser les stats finales (avec equipements) au lieu des stats de base
# 	lancer vague
# 		au tour du joueur, proposer : Attaquer / Utiliser un objet


def recuperer_monstres_db(db):
	return list(db["monsters"].find())


def est_entite_en_vie(entite):
	return entite["hp"] > 0


def est_equipe_en_vie(equipe):
	for membre in equipe:
		if est_entite_en_vie(membre):
			return True
	return False


def selectionner_monstre_aleatoire(monstres):
	import random
	return random.choice(monstres)


# ==================== Choisir une cible quand on attaque ====================

# Aujourd'hui un seul monstre apparait par vague
# Pour que le choix de cible ait un sens, une vague doit contenir plusieurs monstres

# creer groupe monstres (monstres, vague)
# 	calculer le nombre de monstres selon la vague (ex : 1 + vague // 3)
# 	creer une liste vide
# 	Boucle pour chaque monstre a creer
# 		selectionner un monstre aleatoire
# 		le copier (copy entity)
# 		l'ajouter a la liste
# 	renvoyer la liste

# recuperer monstres en vie (monstres)
# 	creer une liste vide
# 	Pour chaque monstre
# 		si le monstre est en vie
# 			l'ajouter a la liste
# 	renvoyer la liste

# est groupe en vie (monstres)
# 	Pour chaque monstre
# 		si le monstre est en vie
# 			renvoyer vrai
# 	renvoyer faux

# create monstre message (monstre)
# 	construire le texte d'un monstre : nom, HP, defense

# get cible choice (monstres_en_vie)
# 	si un seul monstre est en vie
# 		renvoyer ce monstre sans poser de question
# 	creer le message : Choisissez une cible
# 	creer la liste des textes de chaque monstre en vie
# 	recuperer un choix valide (message, options, erreur)
# 	renvoyer le monstre correspondant au choix

# membre attaque cible (membre, monstres)
# 	recuperer les monstres en vie
# 	si aucun monstre en vie
# 		renvoyer aucun evenement
# 	recuperer la cible choisie par le joueur
# 	infliger degats (membre, cible)
# 	enregistrer l'evenement (message, copie equipe, copie monstres)
# 	renvoyer l'evenement

# equipe attaque monstres (membres_en_vie, monstres)   (remplace equipe attaque monstre)
# 	creer la liste des evenements
# 	Pour chaque membre en vie
# 		si le groupe de monstres est encore en vie
# 			afficher quel membre attaque
# 			le membre attaque la cible choisie
# 			enregistrer l'evenement
# 	renvoyer les evenements

# monstres attaquent equipe (monstres, equipe)   (la cible du monstre reste aleatoire)
# 	Pour chaque monstre en vie
# 		si l'equipe est encore en vie
# 			recuperer les membres en vie
# 			selectionner une cible au hasard
# 			attaquer la cible
# 			enregistrer l'evenement
# 	renvoyer les evenements

# lancer vague (equipe, monstres)   (modifiee)
# 	Boucle tant que le groupe de monstres et l'equipe sont en vie
# 		recuperer liste des membres de l'equipe en vie
# 		equipe attaque monstres
# 			Pour chaque membre de l'equipe en vie
# 				choisir une cible
# 				attaque la cible
# 		monstres attaquent equipe
# 		afficher les evenements du tour
# 			Afficher Etat des entites
# 				Afficher equipe
# 				Afficher tous les monstres
# 			Affiche les evenements
# 	retourner est equipe en vie ?

# creer monstres panel (monstres)   (remplace creer monstre panel)
# 	Pour chaque monstre
# 		creer une ligne : nom - HP
# 	assembler les lignes avec un retour a la ligne
# 	les mettre dans un panneau rouge Monstres
# 	renvoyer le panneau


# lancer vague (equipe, monstre)
# 	Boucle tant que monstre et equipe sont en vie
# 		recuperer liste des membres de l'equipe en vie
# 		equipe attaque monstre
# 			Pour chaque membre de l'equipe en vie
# 				attaque monstre
# 		monstre attaque equipe
# 			selectionner une cible
# 			attaquer cible
# 		afficher les evenements du tour
# 			Afficher Etat des entites
# 				Afficher equipe
# 				Afficher Monstre
# 			Affiche les evenements
# 			Afficher Etat des entites
# 	retourner est equipe en vie ?

def recuperer_membres_en_vie(equipe):
	membres_en_vie = []
	for membre in equipe:
		if est_entite_en_vie(membre):
			membres_en_vie.append(membre)
	return membres_en_vie


def equipe_attaque_monstre(membres_en_vie, monstre):
	evenements = []
	for membre in membres_en_vie:
		if est_entite_en_vie(monstre):
			evenements.append({"message": infliger_degats(membre, monstre),
			                  "team": copy_team(membres_en_vie), "monster": copy_entity(monstre)})
	return evenements


def choose_target_in_team(equipe):
	return random.choice(equipe)


def infliger_degats(atk, defn):
	degats = max(atk["attack"] - defn["defense"], 1)
	defn["hp"] = max(defn["hp"] - degats, 0)
	return f"{atk['name']} inflige {degats} degats a {defn['name']}"


def copy_entity(entite):
	import copy
	return copy.deepcopy(entite)


def copy_team(equipe):
	return [copy_entity(membre) for membre in equipe]


def monstre_attaque_equipe(monstre, equipe):
	evenements = []
	if not est_entite_en_vie(monstre):
		return []
	membres_en_vie = recuperer_membres_en_vie(equipe)
	target = choose_target_in_team(membres_en_vie)
	evenements.append({"message": infliger_degats(monstre, target),
	                  "monster": copy_entity(monstre), "team": copy_team(equipe)})
	return evenements


def lancer_vague(joueur, equipe, monstre):
	while est_entite_en_vie(monstre) and est_equipe_en_vie(equipe):
		# TODO: Affichage RICH
		evenements = []

		membres_en_vie = recuperer_membres_en_vie(equipe)

		evenements += equipe_attaque_monstre(membres_en_vie, monstre)
		evenements += monstre_attaque_equipe(monstre, equipe)

		afficher_evenements(joueur, evenements)

		# input("")

	return est_equipe_en_vie(equipe)


def creer_titre_tour(player):
	Title = f"Tour de {player.name} - Vague {player.actual_wave}"
	en_tete = Panel(
		Align.center(Title, style=f"bold blue"),
		border_style="blue"
	)
	return en_tete


def creer_text_equipe(equipe):
	return "\n".join([f"{membre['name']} - HP: {membre['hp']}" for membre in equipe])


def creer_team_panel(equipe):
	text_equipe = creer_text_equipe(equipe)
	col_team = Panel(text_equipe, title="🟢 Equipe",
	                 border_style="green", expand=True)
	return col_team


def creer_text_monstre(monstre):
	return f"{monstre['name']} - HP: {monstre['hp']}"


def creer_monstre_panel(monstre):
	text_monstre = creer_text_monstre(monstre)
	col_monstre = Panel(text_monstre, title="🔴 Monstre",
	                    border_style="red", expand=True)
	return col_monstre


console = Console()


def creer_infos_panel(evenement):
	message = evenement["message"]
	panel = Panel(message, title="Infos", border_style="yellow", expand=True)
	return panel


def afficher_evenements(player, evenements):
	titre_tour = creer_titre_tour(player)
	for evenement in evenements:
		clear_console()

		team = creer_team_panel(evenement["team"])
		monster = creer_monstre_panel(evenement["monster"])
		infos = creer_infos_panel(evenement)
		console.print(titre_tour)
		console.print(Columns([team, infos, monster]))

		sleep(2)


def lancer_combat_a_mort(db, joueur, equipe):
	monstres = recuperer_monstres_db(db)
	joueur.actual_wave = 1
	while est_equipe_en_vie(equipe):
		monstre = selectionner_monstre_aleatoire(monstres)
		victoire = lancer_vague(joueur, equipe, monstre)
		if victoire:
			joueur.actual_wave += 1
	return joueur.actual_wave


def enregistrer_score(db, score):
	db.scores.insert_one(score)


# ==================== Sauvegarde et reprise de partie (saves) ====================

# Collection saves (DB)
# 	Creer une collection saves dans la DB
# 	Chaque sauvegarde a
# 		player_name : nom du joueur (unique)
# 		actual_wave : vague atteinte
# 		team : liste des persos avec leurs HP actuels et equipements
# 		inventory : liste des items du joueur
# 		date : date et heure de la sauvegarde
# 	Un index unique sur player_name (une seule save par joueur)

# creer sauvegarde (joueur, equipe)
# 	creer un dictionnaire
# 		player_name : nom du joueur
# 		actual_wave : vague en cours
# 		team : copie de l'equipe (copy team)
# 		inventory : copie de l'inventaire du joueur
# 		date : date et heure actuelles
# 	renvoyer le dictionnaire

# enregistrer sauvegarde (db, save)
# 	chercher la save du joueur dans la collection saves
# 		si elle existe
# 			la remplacer par la nouvelle save
# 		sinon
# 			inserer la nouvelle save

# sauvegarder partie (db, joueur, equipe)
# 	creer la sauvegarde (joueur, equipe)
# 	enregistrer la sauvegarde dans la DB
# 	afficher le message : partie sauvegardee

# Quand sauvegarder
# 	lancer combat a mort
# 		apres chaque vague gagnee
# 			sauvegarder partie (sauvegarde automatique)
# 	menu de pause (optionnel)
# 		proposer : Reprendre / Sauvegarder et quitter

# recuperer saves db (db)
# 	recuperer tous les documents de la collection saves
# 	trier par date, du plus recent au plus ancien

# recuperer save joueur (db, nom)
# 	chercher dans la collection saves un joueur avec ce nom
# 	renvoyer la save ou rien si elle n'existe pas

# create save message (save)
# 	construire le texte d'une save : nom du joueur, vague, date

# get save choice (saves)
# 	si la liste de saves est vide
# 		renvoyer rien
# 	creer le message : Choisissez une partie
# 	creer la liste des textes de chaque save
# 	recuperer un choix valide (message, options, erreur)
# 	renvoyer la save correspondante

# restaurer joueur (save)
# 	creer un joueur avec le nom de la save
# 	mettre actual_wave avec la vague de la save
# 	mettre l'inventaire avec celui de la save
# 	renvoyer le joueur

# restaurer equipe (save)
# 	renvoyer une copie de la liste team de la save
# 	(les HP et les equipements sont deja dans les persos)

# reprendre partie (db)
# 	recuperer les saves depuis la DB
# 	recuperer un choix de save
# 	si aucune save
# 		afficher : aucune sauvegarde
# 		revenir au menu
# 	restaurer le joueur
# 	restaurer l'equipe
# 	lancer combat a mort (db, joueur, equipe) en repartant de la vague sauvegardee
# 	recuperer les vagues atteintes
# 	si l'equipe est morte
# 		supprimer la save (partie terminee)
# 	enregistrer le score dans la DB

# supprimer save (db, nom)
# 	supprimer le document de la collection saves avec ce nom

# Modifications du menu et du jeu
# 	MENU
# 		ajouter l'option : Reprendre Partie
# 	lancer processus
# 		si choix = Reprendre Partie
# 			reprendre partie
# 	lancer combat a mort
# 		ne plus remettre la vague a 1 si le joueur reprend une partie
# 	est nom unique
# 		ne pas appliquer la verification pour un joueur qui reprend sa save


def lancer_jeu(db):
	joueur = creer_joueur(db)

	while True:
		equipe = creer_equipe(db)
		waves = lancer_combat_a_mort(db, joueur, equipe)
		joueur.waves = waves
		afficher_score(joueur)
		afficher_leaderboard_joueur(db, joueur.to_db_score())
		if not replay():
			break
	enregistrer_score(db, joueur.to_db_score())


def replay():
	choice = get_valid_choice("Voulez-vous rejouer ?\n1. Oui\n2. Non\nEntrez votre choix: ",
                           ["1. Oui", "2. Non"], error_message_choice)
	return choice == 1


def clear_console():
    # 'nt' correspond à Windows, 'posix' correspond à Linux et macOS
    os.system('cls' if os.name == 'nt' else 'clear')


MENU = [
	"Lancer Jeu",
	"Afficher LeaderBoard",
	"Quitter"
]


def error_message_choice():
	print("Choix invalide, veuillez choisir une option valide")


def create_menu_message():
	message = "Entrez votre choix: "
	return message


def get_valid_choice(message, options, error_message):
	clear_console()
	from InquirerPy import inquirer
	choice = inquirer.select(
		message=message,
		choices=options,
	).execute()
	return options.index(choice) + 1


def is_valid(choice, options):

	if not choice.isdigit():
		return False

	choice = int(choice)

	if choice < 1 or choice > len(options):
		return False

	return True


def get_menu_choice():
	message = create_menu_message()
	choice = get_valid_choice(message, MENU, error_message_choice)
	return choice


client = pymongo.MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017/"))


def connect_db():
	db = client["game_db"]
	return db


def main():
	db = connect_db()
	while True:
		choice = get_menu_choice()
		lancer_processus(choice, db)


def close_db():
	client.close()


def lancer_processus(choice, db):
	if choice == 1:
		lancer_jeu(db)
	elif choice == 2:
		afficher_leaderboard(db)
	elif choice == 3:
		close_db()
		print("Fermeture du programme")
		exit()
	else:
		print("Choix invalide")


# 		2 : Afficher LeaderBoard (DB)
# 			Recuperer les scores
# 			Trier les scores
# 			Recuperer les 3 plus grands scores [-3:-1]
# 			Afficher les scores
# 				pour score dans scores
# 					Afficher score


def get_sorted_scores(list_scores):
	scores = sorted(list_scores, key=lambda x: x["waves"], reverse=True)
	return scores


def afficher_scores(scores):
	for score in scores:
		print(f"{score['player_name']} : {score['waves']}")
	sleep(0.5)


def get_top_scores(list_scores):
	scores = get_sorted_scores(list_scores)
	return scores[:TOP_SCORES_COUNT]


def get_score_db(db):
	return list(db.scores.find())


def afficher_leaderboard(db):
	scores_db = get_score_db(db)
	scores = get_top_scores(scores_db)
	afficher_scores(scores)


def afficher_leaderboard_joueur(db, player):
	scores_db = get_score_db(db)
	scores_db.append(player)
	scores = get_top_scores(scores_db)
	afficher_scores(scores)

main()

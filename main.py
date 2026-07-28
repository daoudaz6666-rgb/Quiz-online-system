import json  # module pour sérialiser/désérialiser JSON
import csv  # module pour lire/écrire des fichiers CSV
import os  # module pour interagir avec le système de fichiers
import sys  # module pour accéder aux variables et fonctions système
import time  # module pour les fonctions liées au temps
from datetime import datetime  # import pour générer des horodatages

try:
    import msvcrt  # module Windows pour lecture clavier non bloquante
except ImportError:
    msvcrt = None  # si non disponible (Unix), on lève pas d'erreur

QUESTIONS_FILE = "questions.json"  # fichier où sont stockées les questions
HISTORY_FILE = "history.csv"  # fichier où seront enregistrés les scores
ADMIN_PASSWORD = "admin"  # mot de passe admin par défaut (à changer)
TIME_LIMIT_SECONDS = 15  # temps limite en secondes par question


def clear_console() -> None:
    if os.name == "nt":  # si Windows
        os.system("cls")  # commande pour effacer la console sous Windows
    else:
        os.system("clear")  # commande pour effacer la console sous Unix


def load_questions() -> list[dict]:
    if not os.path.exists(QUESTIONS_FILE):  # si le fichier n'existe pas
        return []  # retourner liste vide

    with open(QUESTIONS_FILE, "r", encoding="utf-8") as file:  # ouvrir le fichier JSON en lecture
        return json.load(file)  # charger et retourner la liste de questions


def save_questions(questions: list[dict]) -> None:
    with open(QUESTIONS_FILE, "w", encoding="utf-8") as file:  # ouvrir en écriture
        json.dump(questions, file, indent=2, ensure_ascii=False)  # sauvegarder joliment en UTF-8


def save_result(pseudo: str, score: float, total_questions: int) -> None:
    first_write = not os.path.exists(HISTORY_FILE)  # vrai si le fichier n'existe pas encore
    percent = round(score / 20 * 100, 1)  # calcul du pourcentage arrondi à 1 décimale
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # horodatage lisible

    with open(HISTORY_FILE, "a", newline="", encoding="utf-8") as csvfile:  # ouvrir en ajout
        writer = csv.writer(csvfile)  # créer un writer CSV
        if first_write:  # si première écriture
            writer.writerow(["pseudo", "score_sur_20", "questions", "pourcentage", "date"])  # entête
        writer.writerow([pseudo, f"{score:.1f}", total_questions, f"{percent}%", timestamp])  # écrire la ligne


def input_with_timeout(prompt: str, timeout: int) -> str | None:
    """Lit une entrée utilisateur avec un timeout simple et affiche le temps imparti."""
    if msvcrt:  # si on est sous Windows et que msvcrt est disponible
        sys.stdout.write(prompt)  # afficher le prompt sans saut de ligne
        sys.stdout.flush()  # forcer l'affichage
        # Affichage simple du temps imparti (non blockant)
        sys.stdout.write(f" (Temps imparti : {timeout}s)\n")  # informer de la durée
        sys.stdout.flush()  # forcer l'affichage
        start = time.time()  # temps de départ
        buffer = ""  # tampon pour stocker la saisie

        while True:  # boucle de lecture non bloquante
            if msvcrt.kbhit():  # s'il y a une touche disponible
                char = msvcrt.getwch()  # lire le caractère (Unicode)
                if char in "\r\n":  # si entrée validée
                    print("")  # sauter une ligne
                    return buffer.strip()  # retourner la saisie nettoyée
                if char == "\x08":  # backspace
                    buffer = buffer[:-1]  # retirer dernier caractère
                    sys.stdout.write("\b \b")  # effacer visuellement
                    sys.stdout.flush()
                else:
                    buffer += char  # ajouter au tampon
                    sys.stdout.write(char)  # afficher le caractère saisi
                    sys.stdout.flush()
            if (time.time() - start) >= timeout:  # si le temps est écoulé
                print("")  # nouvelle ligne
                return None  # retour None pour indiquer timeout
            time.sleep(0.05)  # petite pause pour réduire l'utilisation CPU
    else:
        import select  # import pour la sélection non bloquante sous Unix

        sys.stdout.write(prompt)  # afficher le prompt
        sys.stdout.write(f" (Temps imparti : {timeout}s)\n")  # afficher le temps imparti
        sys.stdout.flush()  # forcer l'affichage
        ready, _, _ = select.select([sys.stdin], [], [], timeout)  # attente avec timeout
        if ready:  # si l'entrée est prête
            return sys.stdin.readline().strip()  # lire la ligne et la nettoyer
        print("")  # nouvelle ligne
        return None  # retour None si timeout


def ask_question(question: dict, index: int, total: int) -> bool:
    print(f"Question {index}/{total}")  # afficher numéro de question
    print(question["question"])  # afficher le texte de la question
    for choice in ["A", "B", "C", "D"]:  # itérer sur les choix
        print(f"  {choice}) {question['choices'][choice]}")  # afficher chaque choix

    answer = input_with_timeout(f"Votre réponse (A/B/C/D) [{TIME_LIMIT_SECONDS}s] : ", TIME_LIMIT_SECONDS)  # lire la réponse avec timeout
    if answer is None:  # si timeout
        print("Temps écoulé ! Réponse manquante.")  # informer l'utilisateur
        return False  # réponse considérée incorrecte

    answer = answer.strip().upper()  # normaliser la saisie
    if answer not in ["A", "B", "C", "D"]:  # validation de la saisie
        print("Réponse invalide. Veuillez saisir A, B, C ou D.")  # message d'erreur
        return False  # considérer comme incorrecte

    if answer == question["answer"]:  # comparer avec la bonne réponse
        print("Bonne réponse !\n")  # feedback positif
        return True  # retourner vrai si correct

    print(f"Mauvaise réponse. La bonne réponse était {question['answer']}.")  # feedback négatif + bonne réponse
    print("\n")  # ligne vide pour lisibilité
    return False  # retourner faux


def quiz_session(questions: list[dict]) -> None:
    if not questions:  # si aucune question chargée
        print("Aucune question disponible. Utilisez le mode admin pour ajouter des questions.")  # informer
        return  # sortir de la session

    pseudo = input("Entrez votre nom ou pseudo : ").strip() or "Invité"  # demander pseudo
    correct_count = 0  # compteur de bonnes réponses

    for index, question in enumerate(questions, start=1):  # itérer les questions
        if ask_question(question, index, len(questions)):  # poser la question
            correct_count += 1  # incrémenter si correct

    score = round((correct_count / len(questions)) * 20, 1)  # calculer score sur 20
    print("=== Résultat ===")  # entête résultat
    print(f"{pseudo}, vous avez obtenu {score}/20.")  # afficher score
    print(f"Réponses correctes : {correct_count}/{len(questions)}")  # afficher nombre correct
    print(get_message_for_score(score))  # afficher message personnalisé
    save_result(pseudo, score, len(questions))  # sauvegarder dans l'historique
    print(f"Votre score a été enregistré dans '{HISTORY_FILE}'.")  # confirmation


def get_message_for_score(score: float) -> str:
    if score <= 5:  # seuil bas
        return "Courage ! Reprenez le quiz et travaillez encore un peu."  # message pour faibles scores
    if score <= 10:  # seuil moyen
        return "Pas mal, mais il y a de la place pour progresser."  # encouragement
    if score <= 15:  # seuil bon
        return "Bien joué ! Vous maîtrisez déjà une bonne partie."  # félicitations
    return "Excellent ! Bravo pour cette belle performance."  # excellente note


def display_history() -> None:
    if not os.path.exists(HISTORY_FILE):  # si pas d'historique
        print("Aucun historique n'est disponible pour le moment.")  # informer
        return  # sortir

    print("=== Historique des scores ===")  # entête
    with open(HISTORY_FILE, "r", encoding="utf-8") as csvfile:  # ouvrir le fichier historique
        reader = csv.reader(csvfile)  # créer un reader CSV
        for row in reader:  # pour chaque ligne
            print(" | ".join(row))  # afficher les colonnes séparées
    print("")  # ligne vide


def add_question(questions: list[dict]) -> None:
    question_text = input("Texte de la question : ").strip()  # demander le texte
    if not question_text:  # validation
        print("Le texte de la question ne peut pas être vide.")  # message d'erreur
        return  # annuler

    choices = {}  # dictionnaire pour stocker les choix
    for choice in ["A", "B", "C", "D"]:  # pour chaque option
        value = input(f"Choix {choice} : ").strip()  # demander le texte du choix
        if not value:  # validation
            print("Chaque choix doit contenir du texte.")  # message d'erreur
            return  # annuler l'ajout
        choices[choice] = value  # stocker le choix

    answer = input("Réponse correcte (A/B/C/D) : ").strip().upper()  # demander la bonne réponse
    if answer not in ["A", "B", "C", "D"]:  # valider
        print("Réponse invalide.")  # message d'erreur
        return  # annuler

    questions.append({  # ajouter la question à la liste
        "question": question_text,  # texte
        "choices": choices,  # choix
        "answer": answer,  # bonne réponse
    })
    save_questions(questions)  # sauvegarder dans le fichier JSON
    print("Question ajoutée avec succès.\n")  # confirmation


def modify_question(questions: list[dict]) -> None:
    if not questions:  # si aucune question
        print("Aucune question à modifier.")  # informer
        return  # quitter

    for index, question in enumerate(questions, start=1):  # afficher la liste numérotée
        print(f"{index}. {question['question']}")  # ligne par question

    choice = input("Numéro de la question à modifier : ").strip()  # demander numéro
    if not choice.isdigit() or not (1 <= int(choice) <= len(questions)):  # valider
        print("Sélection invalide.")  # message
        return  # annuler

    idx = int(choice) - 1  # index 0-based
    question = questions[idx]  # récupérer la question choisie
    print("Laissez vide pour conserver la valeur actuelle.")  # instruction
    new_text = input(f"Nouveau texte [{question['question']}]: ").strip()  # demander nouveau texte
    if new_text:  # si fourni
        question["question"] = new_text  # mettre à jour

    for key in ["A", "B", "C", "D"]:  # pour chaque choix
        new_choice = input(f"Nouveau choix {key} [{question['choices'][key]}]: ").strip()  # demander nouveau choix
        if new_choice:  # si fourni
            question["choices"][key] = new_choice  # mettre à jour

    new_answer = input(f"Nouvelle réponse correcte [{question['answer']}]: ").strip().upper()  # demander nouvelle réponse
    if new_answer in ["A", "B", "C", "D"]:  # valider
        question["answer"] = new_answer  # mettre à jour

    save_questions(questions)  # sauvegarder les modifications
    print("Question modifiée avec succès.\n")  # confirmation


def delete_question(questions: list[dict]) -> None:
    if not questions:  # si aucune question
        print("Aucune question à supprimer.")  # informer
        return  # quitter

    for index, question in enumerate(questions, start=1):  # afficher liste numérotée
        print(f"{index}. {question['question']}")  # afficher chaque question

    choice = input("Numéro de la question à supprimer : ").strip()  # demander numéro
    if not choice.isdigit() or not (1 <= int(choice) <= len(questions)):  # valider
        print("Sélection invalide.")  # message
        return  # annuler

    removed = questions.pop(int(choice) - 1)  # retirer la question
    save_questions(questions)  # sauvegarder
    print(f"Question supprimée : {removed['question']}\n")  # confirmation


def admin_menu(questions: list[dict]) -> None:
    password = input("Mot de passe admin : ").strip()  # demander mot de passe
    if password != ADMIN_PASSWORD:  # vérifier
        print("Mot de passe incorrect.")  # message
        return  # annuler

    while True:  # boucle du menu admin
        print("=== Mode Admin ===")  # titre
        print("1) Ajouter une question")  # option 1
        print("2) Modifier une question")  # option 2
        print("3) Supprimer une question")  # option 3
        print("4) Voir le questionnaire")  # option 4
        print("5) Quitter le mode admin")  # option 5
        choice = input("Choix : ").strip()  # lire choix

        if choice == "1":  # ajouter
            add_question(questions)  # appel fonction
        elif choice == "2":  # modifier
            modify_question(questions)  # appel fonction
        elif choice == "3":  # supprimer
            delete_question(questions)  # appel fonction
        elif choice == "4":  # afficher
            print(json.dumps(questions, indent=2, ensure_ascii=False))  # dump JSON lisible
        elif choice == "5":  # quitter
            break  # sortir de la boucle
        else:
            print("Choix invalide.")  # message d'erreur
        print("")  # ligne vide pour lisibilité


def main() -> None:
    questions = load_questions()  # charger les questions au démarrage

    while True:  # boucle principale du menu
        clear_console()  # effacer la console
        print("=== Système de Quiz en Ligne ===")  # titre
        print("1) Commencer le quiz")  # option: démarrer
        print("2) Historique des scores")  # option: historique
        print("3) Mode Admin")  # option: admin
        print("4) Quitter")  # option: quitter
        choice = input("Sélection : ").strip()  # lire le choix utilisateur

        if choice == "1":  # démarrer le quiz
            clear_console()  # effacer avant le quiz
            quiz_session(questions)  # lancer la session
            input("Appuyez sur Entrée pour revenir au menu.")  # pause avant retour
        elif choice == "2":  # afficher historique
            clear_console()  # effacer
            display_history()  # afficher l'historique
            input("Appuyez sur Entrée pour revenir au menu.")  # pause
        elif choice == "3":  # mode admin
            clear_console()  # effacer
            admin_menu(questions)  # ouvrir menu admin
            questions = load_questions()  # recharger questions (au cas où modifiées)
            input("Appuyez sur Entrée pour revenir au menu.")  # pause
        elif choice == "4":  # quitter
            print("À bientôt !")  # message d'au revoir
            break  # sortir boucle principale
        else:
            print("Choix invalide. Essayez encore.")  # message d'erreur
            time.sleep(1)  # courte pause pour lisibilité


if __name__ == "__main__":
    main()  # point d'entrée du script

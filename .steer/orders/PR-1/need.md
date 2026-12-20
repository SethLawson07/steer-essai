# Besoin

## Pour qui
Les personnes qui utilisent le gestionnaire de tâches en mémoire (`todo.TaskList`). Pour l'instant, ce sont des développeurs qui l'appellent via l'API Python, car le dépôt ne contient ni CLI ni interface. La demande vient de @SethLawson07 (PR-1, 2026-12-20). Les profils d'utilisateurs finaux et leur nombre sont [À PRÉCISER].

## Problème
Aujourd'hui, une `Task` n'a que trois attributs : `id`, `title` et `done` (`todo/tasks.py`). `TaskList.pending()` renvoie les tâches non terminées dans leur ordre d'ajout. Il n'existe aucun moyen de signaler qu'une tâche est plus importante que les autres. Quand la liste s'allonge, les tâches urgentes se perdent parmi les autres et il faut les chercher à la main.

Le besoin est double :
- pouvoir **marquer une tâche comme prioritaire** ;
- obtenir une **liste où les tâches prioritaires apparaissent en premier**.

## Pourquoi maintenant
- La demande est explicite (PR-1) et figure en tête des idées de commandes dans le `README.md`.
- Le code est encore très petit (une dataclass, trois méthodes, trois tests). C'est le bon moment pour faire évoluer le modèle `Task` avant que d'autres fonctionnalités en dépendent, comme la date d'échéance, l'autre idée citée dans le README.
- Contraintes de calendrier ou d'utilisateurs : [À PRÉCISER].

## Critères de succès
1. On peut marquer comme prioritaire une tâche existante identifiée par son `id`. Une fois marquée, la tâche est reconnaissable comme prioritaire. Un test automatisé le vérifie.
2. Marquer un `id` inexistant lève une `KeyError`, comme `complete()` aujourd'hui. Un test automatisé le vérifie.
3. Dans la liste des tâches non terminées, 100 % des tâches prioritaires apparaissent avant toutes les tâches non prioritaires. Un test automatisé le vérifie sur un jeu d'au moins une tâche prioritaire et une non prioritaire, ajoutées dans l'ordre inverse.
4. Dans chaque groupe (prioritaires d'un côté, non prioritaires de l'autre), l'ordre d'ajout est conservé : le tri est stable. Un test automatisé le vérifie.
5. Rien ne casse : les 3 tests existants de `tests/test_tasks.py` passent sans modification (`python -m pytest -q`), et une tâche créée par `add(title)` reste non prioritaire par défaut.

## Hors périmètre
- Plusieurs niveaux de priorité (haute, moyenne, basse, scores numériques). Seul un statut binaire prioritaire / non prioritaire est prévu, sauf décision contraire.
- La date d'échéance et le listage des tâches en retard (autre commande du README).
- La persistance (fichier, base de données) : le gestionnaire reste en mémoire.
- Une interface utilisateur (CLI, web).
- Le réordonnancement manuel des tâches entre elles.

## Questions ouvertes
- **Retrait de la priorité** : faut-il pouvoir retirer la priorité d'une tâche (démarquer) en plus de la marquer ?
- **Priorité à la création** : faut-il pouvoir déclarer une tâche prioritaire dès sa création, par exemple avec un paramètre de `add()` ?
- **Liste concernée** : « lister les prioritaires en premier » doit-il modifier le comportement de `pending()` ou passer par une nouvelle méthode ? Modifier `pending()` change l'ordre renvoyé aux appelants actuels.
- **Tâches terminées** : une tâche terminée et prioritaire doit-elle encore apparaître dans une liste ? Faut-il une liste de toutes les tâches, terminées comprises, triée par priorité ?
- **Tâche déjà terminée** : marquer comme prioritaire une tâche déjà terminée est-il autorisé, ignoré ou refusé ?
- Faut-il aussi une méthode qui renvoie uniquement les tâches prioritaires ?
- Volume de tâches attendu et contraintes de performance : [À PRÉCISER].

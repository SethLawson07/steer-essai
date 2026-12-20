# Spec

## Solution

On ajoute à `Task` un statut binaire `priority`, à `False` par défaut. Trois méthodes rejoignent `TaskList` :

| Méthode | Comportement |
|---|---|
| `prioritize(task_id: int) -> Task` | Passe `priority` à `True` et renvoie la tâche. Lève `KeyError(task_id)` si l'id n'existe pas, comme `complete()`. |
| `unprioritize(task_id: int) -> Task` | Passe `priority` à `False` et renvoie la tâche. Lève `KeyError(task_id)` si l'id n'existe pas. |
| `pending_prioritized() -> list[Task]` | Renvoie les tâches non terminées. Les prioritaires viennent d'abord, puis les autres. Dans chaque groupe, l'ordre d'ajout est conservé. |

Le besoin laissait des questions ouvertes. Voici les décisions proposées, à valider par l'ingénieur :

- **Liste concernée** : `pending()` ne change pas. Son ordre reste l'ordre d'ajout, ce qui ne casse rien chez les appelants actuels. Le tri par priorité passe par la nouvelle méthode `pending_prioritized()`.
- **Retrait de la priorité** : on l'inclut avec `unprioritize()`. C'est symétrique, quelques lignes suffisent, et cela évite une seconde commande juste après.
- **Priorité à la création** : pas de paramètre dans `add()` pour l'instant. On écrit `tl.prioritize(tl.add("x").id)`. Un paramètre nommé `priority=False` pourra s'ajouter plus tard sans rien casser.
- **Tâche déjà terminée** : marquer ou démarquer est autorisé. Seul le statut change, sans erreur. Une tâche terminée reste exclue de `pending_prioritized()`.
- **Opérations répétées** : `prioritize` et `unprioritize` sont idempotentes. Marquer deux fois une tâche ne lève pas d'erreur.
- **Hors périmètre, pas implémenté** : une liste de toutes les tâches triée par priorité, une méthode qui renvoie seulement les prioritaires, plusieurs niveaux de priorité.

Pour le tri, on utilise `sorted(self.pending(), key=lambda t: not t.priority)`. `sorted` est stable en Python, donc l'ordre d'ajout est conservé dans chaque groupe. Le coût est en O(n log n), ce qui suffit pour une liste en mémoire. Le volume attendu reste [À PRÉCISER] dans le besoin.

## Architecture et fichiers touchés

- `todo/tasks.py`
  - `Task` : on ajoute le champ `priority: bool = False` **après** `done`. Les constructions par position `Task(id, title)` et `Task(id, title, done)` restent valides.
  - `TaskList` : on ajoute une méthode privée `_get(task_id) -> Task`, qui renvoie la tâche ou lève `KeyError(task_id)`. Les méthodes `prioritize`, `unprioritize` et `pending_prioritized` s'appuient dessus. `complete()` peut utiliser `_get` sans changer de comportement. Cette refactorisation est facultative : on peut aussi laisser `complete()` intacte pour réduire le diff.
- `todo/__init__.py` : aucun changement. `Task` et `TaskList` sont déjà exportées.
- `tests/test_tasks.py` : on ajoute de nouveaux tests sans toucher aux 3 tests existants. On peut aussi les mettre dans un nouveau fichier `tests/test_priority.py`, au choix du Build.
- `README.md` : facultatif. On peut y ajouter une ligne d'exemple d'usage de `prioritize` et `pending_prioritized`.

Le projet n'ajoute aucune dépendance, aucune CLI et aucune interface.

## Données

- Le modèle `Task` passe de `id, title, done` à `id, title, done, priority`. `priority` est un `bool` à `False` par défaut.
- Il n'y a pas de persistance, donc pas de migration. Les données vivent en mémoire, le temps de l'instance `TaskList`.
- Effets de bord du `@dataclass` :
  - `repr(Task)` affiche maintenant `priority=...` ;
  - l'égalité `==` entre deux `Task` tient compte de `priority`.

  Aucun code du dépôt ne dépend de ces deux points.
- `pending_prioritized()` renvoie une **nouvelle liste** qui contient les **mêmes objets** `Task`. Modifier une tâche reçue modifie donc la tâche dans la `TaskList`, comme avec `pending()` aujourd'hui.

## Sécurité, conformité, accessibilité

- **Sécurité** : aucune entrée externe, aucun réseau, aucun fichier, aucune donnée sensible. Le seul paramètre ajouté est un `task_id` entier, déjà traité comme dans `complete()`. Un id inconnu lève `KeyError`.
- **Conformité (RGPD, etc.)** : pas concernée. Le titre d'une tâche n'est jamais persisté et rien de nouveau n'est collecté.
- **Accessibilité** : pas concernée, car il n'y a pas d'interface utilisateur. Le jour où une UI existera, la priorité ne devra pas reposer uniquement sur la couleur.

## Critères d'acceptation

- **CA-1** : `Task(id=1, title="x")` a `priority == False`. Une tâche créée par `TaskList.add("x")` a aussi `priority == False`.
- **CA-2** : après `tl.prioritize(t.id)`, `t.priority == True`. La valeur renvoyée est la tâche elle-même : `tl.prioritize(t.id) is t`.
- **CA-3** : `TaskList().prioritize(42)` lève `KeyError`.
- **CA-4** : après `prioritize` puis `unprioritize` sur un même id, `priority == False`. `TaskList().unprioritize(42)` lève `KeyError`.
- **CA-5** : appeler deux fois `prioritize` sur le même id ne lève pas d'erreur, et `priority` reste `True`.
- **CA-6** : on ajoute « A » (non prioritaire) puis « B » (prioritaire), dans cet ordre. `[t.title for t in tl.pending_prioritized()]` vaut alors `["B", "A"]`.
- **CA-7 (tri stable)** : on ajoute « A », « B », « C », « D », puis on marque « B » et « D ». `pending_prioritized()` renvoie alors `["B", "D", "A", "C"]`.
- **CA-8** : une tâche prioritaire **et** terminée n'apparaît pas dans `pending_prioritized()`. Marquer une tâche terminée ne lève pas d'erreur.
- **CA-9** : `pending()` garde l'ordre d'ajout. Sur le jeu de CA-7, elle renvoie `["A", "B", "C", "D"]`.
- **CA-10** : les 3 tests existants de `tests/test_tasks.py` passent sans modification, et `python -m pytest -q` réussit entièrement.

## Plan de test

Tests unitaires pytest :

| Test | CA couverts |
|---|---|
| `test_new_task_not_priority` | CA-1 |
| `test_prioritize_marks_task` | CA-2 |
| `test_prioritize_unknown_raises_keyerror` | CA-3 |
| `test_unprioritize` (retrait + id inconnu) | CA-4 |
| `test_prioritize_idempotent` | CA-5 |
| `test_pending_prioritized_puts_priority_first` | CA-6 (ordre d'ajout inverse) |
| `test_pending_prioritized_is_stable` | CA-7 |
| `test_done_priority_task_excluded` | CA-8 |
| `test_pending_order_unchanged` | CA-9 |

Vérification de non-régression (CA-10) :

- lancer `python -m pytest -q` ;
- vérifier avec `git diff` que les 3 tests existants sont inchangés.

Pas de test de performance, puisque le volume attendu est [À PRÉCISER].

## Risque

Risque : faible
Le changement est additif et local à une dataclass en mémoire, sans persistance, sécurité, données sensibles, facturation ni migration. Le seul effet de bord (l'égalité et le `repr` de `Task`) n'est utilisé nulle part dans le dépôt.

# Revue automatique

> **Constat principal :** le diff soumis ne contient **aucun changement de code produit**. Il ajoute seulement 5 fichiers de pilotage sous `.steer/orders/PR-1/` (`ai.jsonl`, `critique.md`, `need.md`, `order.md`, `spec.md`). Il ne touche ni `todo/tasks.py` ni `tests/`.
>
> Le worktree contient pourtant une implémentation, dans `todo/tasks.py` et `tests/test_priority.py`. Elle n'apparaît pas dans le diff : elle n'a sans doute pas été commitée, ou le diff a été pris sur la mauvaise base. Ce qui suit juge donc **le diff tel qu'il est soumis**. J'indique aussi, pour information, ce que montre le code du worktree.

## Conformité à la spec (critère par critère)

| CA | Dans le diff soumis | Dans le worktree (hors diff, pour information) |
|---|---|---|
| CA-1 : `priority` vaut `False` par défaut | ❌ Absent : `Task` n'est pas modifiée | ✅ `priority: bool = False` est placé après `done` (`todo/tasks.py:9`). Testé par `test_new_task_not_priority`. |
| CA-2 : `prioritize` renvoie la tâche elle-même | ❌ Absent | ✅ `prioritize` passe par `_get` puis renvoie `task`. Le test vérifie `is t`. |
| CA-3 : `prioritize(42)` lève `KeyError` | ❌ Absent | ✅ `_get` lève `KeyError(task_id)`. Testé. |
| CA-4 : `unprioritize`, avec retrait et id inconnu | ❌ Absent | ✅ Implémenté et testé (`test_unprioritize`). |
| CA-5 : idempotence | ❌ Absent | ✅ Testé pour `prioritize`. |
| CA-6 : prioritaires en premier | ❌ Absent | ✅ `sorted(self.pending(), key=lambda t: not t.priority)`. Le test attend `["B", "A"]`. |
| CA-7 : tri stable | ❌ Absent | ✅ Le test attend `["B", "D", "A", "C"]`. |
| CA-8 : tâche terminée exclue, marquage sans erreur | ❌ Absent | ✅ Les deux ordres sont couverts : terminer puis marquer, marquer puis terminer. |
| CA-9 : `pending()` inchangée | ❌ Absent | ✅ `pending()` n'est pas modifiée. Testé. |
| CA-10 : non-régression | ⚠️ Rien ne casse, mais rien n'est livré | ✅ `tests/test_tasks.py` n'est pas modifié. `complete()` n'est pas refactorisée, ce qui est permis. |

Bilan : **aucun des critères CA-1 à CA-9 n'est satisfait par le diff soumis.** L'implémentation visible dans le worktree semble conforme à la spec, mais elle ne fait pas partie du changement à revoir.

## Défauts et risques

1. **Bloquant : le livrable manque dans le diff.** `todo/tasks.py` et `tests/test_priority.py` doivent faire partie du changement. Il faut vérifier que le Build a bien commité ses fichiers, ou que le diff est calculé contre la bonne base. Sinon, la fusion de cette PR ne livre aucune fonctionnalité.
2. **Spec non validée.** La critique jointe (`critique.md`) conclut « Avis : à reprendre ». Or la `spec.md` du diff est identique à la version critiquée. Aucune de ses suggestions n'a été intégrée :
   - les décisions restent « à valider par l'ingénieur », sans indiquer qui les a validées ni quand ;
   - la spec affirme toujours, à tort, que `pending_prioritized` s'appuie sur `_get` ;
   - CA-4 et CA-8 ne sont pas découpés ;
   - l'idempotence de `unprioritize` n'est couverte par aucun critère.

   Le processus a donc continué sans traiter un avis défavorable.
3. **Écart mineur dans le code du worktree.** `complete()` duplique la boucle de recherche de `_get`. La spec l'autorise, mais il reste ainsi deux implémentations de la même recherche à maintenir.
4. **Écart mineur dans le code du worktree.** Rien ne garantit que `priority` reste un `bool`. Ce choix est cohérent avec `done` et la critique l'a déjà relevé. Ce n'est pas bloquant.
5. **Contenu de `.steer/`.** `ai.jsonl` est versionné avec des coûts et des identifiants d'auteur. Il n'y a pas de risque de sécurité, mais il faut confirmer que ces artefacts de pilotage doivent bien être commités dans le dépôt produit.

## Tests

- **Diff soumis :** aucun test ajouté. Les 9 tests du plan de test sont absents du changement.
- **Worktree, hors diff :** `tests/test_priority.py` contient les 9 tests prévus, avec les noms de la spec, et couvre CA-1 à CA-9. Les 3 tests de `tests/test_tasks.py` sont intacts.
  - **Lacune :** aucun test ne vérifie que `unprioritize` est idempotent, ni que `pending_prioritized()` renvoie les mêmes objets (`is`). Les deux points figurent pourtant dans la spec (sections « Opérations répétées » et « Données ») et ont été relevés par la critique.
  - **Lacune :** CA-4 regroupe deux vérifications dans un seul test, ce qui rend un échec moins facile à diagnostiquer.
- **Exécution :** je n'ai pas lancé `python -m pytest -q` ; la revue est en lecture seule. CA-10 doit encore être confirmé par une exécution réelle sur le diff corrigé.

**Pour corriger :**
1. Inclure `todo/tasks.py` et `tests/test_priority.py` dans le changement.
2. Traiter la critique : mettre à jour la spec ou consigner la validation des décisions.
3. Ajouter si possible un test d'idempotence pour `unprioritize` et un test d'identité des objets.

Verdict : changements demandés

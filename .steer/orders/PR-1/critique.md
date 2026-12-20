# Critique de la spec

## Manques par rapport au besoin
- **Arbitrages présentés comme « à valider » mais jamais validés.** La spec tranche les questions ouvertes du besoin : nouvelle méthode plutôt que modifier `pending()`, `unprioritize()` inclus, pas de paramètre dans `add()`. Mais elle laisse la validation à « l'ingénieur ». Le Build ne doit pas démarrer sur des hypothèses. Il faut indiquer qui a validé et quand, ou faire relire ces points par @SethLawson07, l'auteur de PR-1.
- **Le critère de succès 3 du besoin peut se lire autrement.** Il parle de « la liste des tâches non terminées », ce qui désigne naturellement `pending()`. Choisir `pending_prioritized()` est défendable. Il faut cependant écrire noir sur blanc que ce critère porte sur la nouvelle méthode, et non sur `pending()`, pour que l'Évaluation ne le juge pas raté.
- **Aucune méthode de lecture.** Le besoin demande qu'une tâche soit « reconnaissable comme prioritaire ». L'attribut public `task.priority` y répond, mais la spec ne le dit pas. Il faut préciser que c'est l'interface de lecture prévue.
- **Une dépendance mal décrite.** La spec dit que `pending_prioritized()` « s'appuie sur `_get` ». C'est faux : elle s'appuie sur `pending()`. Seules `prioritize` et `unprioritize` ont besoin de `_get`.

## Critères d'acceptation non vérifiables
- **CA-8 regroupe deux vérifications.** Il teste l'exclusion d'une tâche terminée et prioritaire, et l'absence d'erreur au marquage d'une tâche terminée. Il ne dit rien de `unprioritize` sur une tâche terminée, alors que la décision « marquer ou démarquer est autorisé » le couvre. L'ordre des opérations n'est pas fixé non plus : marquer puis terminer, ou terminer puis marquer. Il faut le découper et préciser.
- **CA-10 et le `git diff`.** La commande n'est pas précisée. Proposition : `git diff main -- tests/test_tasks.py` ne doit montrer **aucune** ligne retirée ni modifiée dans les 3 tests existants. Les ajouts restent autorisés si on choisit d'écrire les nouveaux tests dans ce fichier.
- **CA-4 regroupe aussi deux vérifications** (retrait de la priorité, id inconnu). Le plan de test les met dans un seul test. Si ce test échoue, on ne sait pas laquelle est en cause. Il vaut mieux deux tests.
- **CA-5 ne couvre pas `unprioritize`.** La spec dit que les deux méthodes sont idempotentes, mais le critère ne teste que `prioritize` appelé deux fois. Il manque `unprioritize` appelé sur une tâche déjà non prioritaire.
- **Les ids ne sont pas vérifiés.** CA-6 et CA-7 comparent des titres. Rien ne vérifie que `pending_prioritized()` renvoie les mêmes objets (`is`), ce que la section Données annonce pourtant.

## Risques sous-estimés
- **Le nom `pending_prioritized` engage l'API.** Si l'ingénieur ou le demandeur préfère finalement que `pending()` trie par priorité, on se retrouve avec deux méthodes redondantes à garder. Le risque reste faible, mais c'est une décision d'API publique, pas un détail.
- **Le modèle `Task` va s'étendre.** La date d'échéance est l'idée suivante du README. Elle ajoutera un champ après `priority` et probablement un autre critère de tri. Une clé de tri `not t.priority` codée en dur dans une lambda vieillira mal. C'est acceptable pour l'instant, mais il faut le noter.
- **Rien n'empêche d'écrire n'importe quoi dans `priority`.** Comme `done`, le champ est public. On peut écrire `task.priority = "oui"` sans erreur, et le tri par `not t.priority` l'acceptera. Le risque est cohérent avec l'existant, mais la spec devrait le mentionner.
- Le niveau « faible » est justifié. Je ne vois pas de risque caché lié à la persistance ou à la sécurité.

## Suggestions
1. Ajouter une section « Décisions validées » : qui a validé, et la date. Sinon, repasser par What pour clore les questions ouvertes.
2. Préciser que le critère de succès 3 du besoin porte sur `pending_prioritized()`.
3. Découper CA-4 et CA-8. Ajouter un cas d'idempotence pour `unprioritize`. Ajouter un CA d'identité des objets : `tl.pending_prioritized()[0] is b`.
4. Corriger l'affirmation selon laquelle `pending_prioritized` utilise `_get`.
5. Trancher les options laissées au choix du Build : refactoriser `complete()` ou non, `test_tasks.py` ou `test_priority.py`, modifier le README ou non. Sinon le diff devient imprévisible pour l'Évaluation. Je recommande de ne pas toucher à `complete()`, d'écrire les tests dans `tests/test_priority.py` et d'ajouter une ligne au README.

Avis : à reprendre

# Deeper Dark recorre todas las entidades ~69 veces por tick: entero si alguien esta en su dimension, si no cada 10 ticks (2026-11-30)
execute if entity @a[predicate=deeper_dark:in_deeper_dark] run function deeper_dark:main
execute unless entity @a[predicate=deeper_dark:in_deeper_dark] run scoreboard players add #t vegeta_opt 1
execute unless entity @a[predicate=deeper_dark:in_deeper_dark] if score #t vegeta_opt matches 10.. run function vegeta_opt:dd_lento

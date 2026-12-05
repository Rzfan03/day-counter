# Ambil total waktu dunia, bagi dengan 24000, tampilkan di action bar.
execute store result score #daycounter_day daycounter run time query time
scoreboard players operation #daycounter_day daycounter /= #daycounter_ticks daycounter
title @a actionbar [{"text":"DAY ","color":"white"},{"score":{"name":"#daycounter_day","objective":"daycounter"}}]

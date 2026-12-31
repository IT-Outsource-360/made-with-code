# IT Outsource 360, New Year 2027
from berlin import Night, Shell

YEAR = 2027
night = Night(city="Berlin", seconds=15.5)

night.skyline("TV Tower", "Brandenburg Gate",
              "Cathedral", "Reichstag")
night.countdown([3, 2, 1], fuse="TV Tower")

for shell in Shell.midnight(stars=520):
    night.burst(shell, glow=True)

night.sparks_become("Happy New Year", YEAR)
night.play("Ode to Joy")
night.render("berlin_2027.mp4")

"""Deploy at Midnight. Everyone counts down to the new year. So do we.

This file is the story: what happens, when, and what it says.
Run it to make the video:  python deploy.py
"""

SECONDS = 20
MIDNIGHT = 12.0                   # the countdown reaches zero and Enter is pressed

#        starts at, camera
SHOTS = ((0.0, "street"),         # the crowd, then up to the only busy window
         (5.5, "shoulder"),       # inside, behind the programmer
         (8.0, "side"),           # hands and face in the light of the monitor
         (10.0, "enter"),         # close to the screen
         (11.2, "press"),         # the finger over the key
         (12.12, "launch"),       # the code flies out of the window
         (13.6, "party"))         # fireworks

#        from  to    lines
TITLES = ((0.3, 3.3, "Everyone is", "counting down."),
          (3.9, 5.5, "So are we.", ""),
          (13.9, 16.0, "Deployed.", "0 errors."))
#        from  text              result     when it is done
STEPS = ((5.7, "Tests", "passed", 6.6),
         (7.6, "Backup", "saved", 8.4),
         (9.2, "Build", "ready", 9.8),
         (10.5, "Deploy to production?", "", 99.))
GREETING = "Happy New Year"
WEBSITE = "itoutsource360.com"
ENDING = 16.2

if __name__ == "__main__":
    from film import render
    render(SECONDS)

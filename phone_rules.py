"""Which node values send a phone or Alexa alert."""
TITLE = 'Earthquake Watch'
QUIET = ('quake',)
TEXT = {'quake': 'ST'}
# (nodedef, driver, label, bad values or 'count' or 'new', words, good values)
RULES = [
    ('latest', 'ST', 'quake', {1, 2, 3, 4, 5, 6, 7}, {}, (0,)),
]

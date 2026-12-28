"""Which node values send a phone or Alexa alert."""
TITLE = 'Earthquake Watch'
QUIET = ('quake', 'world quake')
TEXT = {'quake': 'ST', 'world quake': 'ST'}
ONLY = {'world quake': ('world',)}      # label: addresses of the only nodes this rule reads
AGE = {'world quake': ('GV4', 1440)}    # label: (driver with minutes ago, newest allowed): older quakes are not news
# (nodedef, driver, label, bad values or 'count' or 'new', words, good values)
RULES = [
    ('latest', 'ST', 'quake', {1, 2, 3, 4, 5, 6, 7}, {}, (0,)),
    ('quake', 'ST', 'world quake', {5, 6, 7}, {}, (0, 1, 2, 3, 4)),
    ('controller', 'ST', 'quake feed', {0}, {0: 'Not Answering', 1: 'Answering'}, {1}),
]
PHRASE = {'world quake': {'any': 'big earthquake in the world'}, 'quake feed': {'any': 'earthquake data not answering'}}


def report(nodes, text, number):
    """The daily report: quakes near you, the closest one, and the biggest in the world this week."""
    by = {n.address: n for n in nodes}
    latest, near, world = by.get('latest'), by.get('near'), by.get('world')
    if latest is None:
        return ''
    day, week = number(latest, 'GV7'), number(latest, 'GV8')
    parts = ['Quakes near you: %s in the last 24 hours, %s in the last 7 days' % (day if day is not None else '?', week if week is not None else '?')]
    if near is not None and (number(near, 'ST') or 0) > 0 and text(near, 'ST'):
        parts.append('Closest: %s' % text(near, 'ST'))
    if world is not None and (number(world, 'ST') or 0) > 0 and text(world, 'ST'):
        parts.append('Biggest in the world this week: %s' % text(world, 'ST'))
    return '. '.join(parts)

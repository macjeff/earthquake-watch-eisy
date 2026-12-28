"""Earthquake Watch: USGS reader and nodes."""
import json
import math
import os
import re
import threading
import time
import urllib.parse
import urllib.request

import udi_interface

import wordbook

LOGGER = udi_interface.LOGGER
QUERY = 'https://earthquake.usgs.gov/fdsnws/event/1/query?'
# every quake of 2.5 and up in the world, past 7 days
WORLD_URL = 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_week.geojson'
ZIP_URL = 'https://api.zippopotam.us/us/%s'
AGENT = 'eisy-earthquake-watch'
NONE_MILES = 15000
NONE_MINUTES = 100000
WEEK = 7 * 86400
NEW_FOR = 1800
LATE_LIMIT = 7200
SIZE_WORD = ['No Quake', 'Very Small', 'Small', 'Light', 'Moderate', 'Strong', 'Major', 'Great']
DIR_WORD = ['None', 'North', 'Northeast', 'East', 'Southeast', 'South', 'Southwest', 'West', 'Northwest']
DIR_SHORT = ['', 'N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']
LOCK = threading.RLock()


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers={'User-Agent': AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(4000000).decode('utf-8', 'replace')


def miles(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 3958.8 * 2 * math.asin(min(1.0, math.sqrt(h)))


def compass(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    y = math.sin(lon2 - lon1) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(lon2 - lon1)
    return int((math.degrees(math.atan2(y, x)) % 360 + 22.5) // 45) % 8 + 1


def size_of(mag):
    for limit, size in ((8, 7), (7, 6), (6, 5), (5, 4), (4, 3), (3, 2)):
        if mag >= limit:
            return size
    return 1


def parse(text, here):
    out = []
    for f in json.loads(text)['features']:
        try:
            p = f['properties']
            lon, lat, depth = f['geometry']['coordinates'][:3]
            mag = max(0.0, round(float(p['mag']), 1))
            ids = [i for i in str(p.get('ids') or '').split(',') if i] or [str(f['id'])]
            out.append({'ids': ids, 'mag': mag, 'time': p['time'] / 1000.0, 'place': str(p.get('place') or '')[:60],
                        'dist': int(round(miles(here, (lat, lon)))) if here else None,
                        'dir': compass(here, (lat, lon)) if here else 0,
                        'depth': max(0, int(round(float(depth or 0) * 0.621371)))})
        except (KeyError, TypeError, ValueError) as ex:
            LOGGER.warning('Earthquake Watch: skipped a record: %s', ex)
    return out


def mark_seen(seen, quakes, now, first_run):
    """Record when each quake was first seen; 0 means it is not news."""
    for q in quakes:
        known = [seen[i] for i in q['ids'] if i in seen]
        if known:
            stamp = max(s[0] for s in known)
        else:
            stamp = 0 if first_run or now - q['time'] > LATE_LIMIT else now
        for i in q['ids']:
            seen[i] = [stamp, q['time']]
        q['first'] = stamp
    for i in [i for i, s in seen.items() if now - s[1] > WEEK + 86400]:
        del seen[i]


class Quake(udi_interface.Node):
    id = 'quake'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Size'},
        {'driver': 'GV1', 'value': 0, 'uom': 56, 'name': 'Magnitude'},
        {'driver': 'GV2', 'value': NONE_MILES, 'uom': 116, 'name': 'Distance'},
        {'driver': 'GV3', 'value': 0, 'uom': 25, 'name': 'Direction From You'},
        {'driver': 'GV4', 'value': NONE_MINUTES, 'uom': 45, 'name': 'Minutes Ago'},
        {'driver': 'GV5', 'value': 0, 'uom': 116, 'name': 'Depth'},
        {'driver': 'GV6', 'value': 0, 'uom': 25, 'name': 'Place'},
    ]
    commands = {}


class Latest(udi_interface.Node):
    id = 'latest'
    drivers = Quake.drivers + [
        {'driver': 'GV7', 'value': 0, 'uom': 56, 'name': 'Quakes Last 24 Hours'},
        {'driver': 'GV8', 'value': 0, 'uom': 56, 'name': 'Quakes Last 7 Days'},
    ]
    commands = {}


def show(node, q, now, label=''):
    if q is None:
        node.setDriver('ST', 0, text=SIZE_WORD[0])
        node.setDriver('GV1', 0)
        node.setDriver('GV2', NONE_MILES, text='None')
        node.setDriver('GV3', 0, text=DIR_WORD[0])
        node.setDriver('GV4', NONE_MINUTES, text='None')
        node.setDriver('GV5', 0)
        wordbook.show(node, 'GV6', 'eq_place', '')
        return
    size = size_of(q['mag'])
    known = q['dist'] is not None
    words = '%s%s M%.1f' % (label, SIZE_WORD[size], q['mag'])
    if known:
        words += ', %d mi %s' % (q['dist'], DIR_SHORT[q['dir']])
    node.setDriver('ST', size, text=words)
    node.setDriver('GV1', q['mag'])
    node.setDriver('GV2', q['dist'] if known else NONE_MILES, text='%d mi' % q['dist'] if known else 'None')
    node.setDriver('GV3', q['dir'], text=DIR_WORD[q['dir']])
    node.setDriver('GV4', max(0, min(NONE_MINUTES - 1, int((now - q['time']) // 60))))
    node.setDriver('GV5', q['depth'], text='%d mi' % q['depth'])
    wordbook.show(node, 'GV6', 'eq_place', label + q['place'])


def draw_world(ctl, now):
    world = [q for q in ctl._world or [] if now - q['time'] <= WEEK]
    if ctl._world is None:
        return
    show(ctl._nodes['world'], max(world, key=lambda q: (q['mag'], q['time'])) if world else None, now)
    near = [q for q in world if q['dist'] is not None]
    show(ctl._nodes['near'], min(near, key=lambda q: (q['dist'], -q['mag'])) if near else None, now)


def draw(ctl):
    if not getattr(ctl, '_ready', False):
        return
    with LOCK:
        now = time.time()
        draw_world(ctl, now)
        testing = now < ctl._test_until
        quakes = ctl._quakes
        if quakes is None:
            if testing:
                show(ctl._nodes['newq'], test_quake(ctl._test_until - 300), now, 'TEST: ')
            return
        week = [q for q in quakes if now - q['time'] <= WEEK]
        new = [q for q in week if now - q['first'] < NEW_FOR]
        top = max(new, key=lambda q: (q['mag'], -q['dist'])) if new else None
        if testing:
            show(ctl._nodes['newq'], test_quake(ctl._test_until - 300), now, 'TEST: ')
        else:
            show(ctl._nodes['newq'], top, now)
        latest = ctl._nodes['latest']
        show(latest, max(week, key=lambda q: q['time']) if week else None, now)
        latest.setDriver('GV7', sum(1 for q in week if now - q['time'] <= 86400))
        latest.setDriver('GV8', len(week))
        show(ctl._nodes['big'], max(week, key=lambda q: (q['mag'], -q['dist'])) if week else None, now)


def test_quake(started):
    return {'mag': 5.5, 'dist': 12, 'dir': 1, 'time': started, 'depth': 5, 'place': 'test quake, not real'}


def notice(ctl, text):
    if text == getattr(ctl, '_note', ''):
        return
    ctl._note = text
    try:
        if text:
            ctl.poly.Notices['eq'] = text
        else:
            ctl.poly.Notices.clear()
    except Exception as ex:
        LOGGER.warning('Earthquake Watch: notice failed: %s', ex)


def refresh_switch(ctl):
    """Developer-only node reload: 0 = delete now, 2 = add fresh, 1 or no file = nothing."""
    path = os.path.join(ctl.persist_dir, 'dev_node_refresh.json')
    try:
        with open(path) as f:
            state = json.load(f).get('node_refresh', 1)
    except (OSError, ValueError):
        state = None
    skip = False
    new = state
    if state == 0:
        for addr in ('newq', 'latest', 'big', 'world', 'near'):
            ctl.poly.delNode(addr)
        new, skip = 2, True
    elif state == 2 or state is None:
        new = 1
    if new != state:
        try:
            with open(path, 'w') as f:
                json.dump({'node_refresh': new}, f)
        except OSError as ex:
            LOGGER.warning('Earthquake Watch: %s', ex)
    return skip


def setup(ctl):
    ctl._note = None
    ctl._last = 0
    ctl._fails = 0
    ctl._test_until = 0
    ctl._quakes = None
    ctl._world = None
    ctl._nodes = {}
    notice(ctl, '')
    if refresh_switch(ctl):
        return
    ctl._nodes['newq'] = Quake(ctl.poly, ctl.address, 'newq', 'New Quake')
    ctl._nodes['latest'] = Latest(ctl.poly, ctl.address, 'latest', 'Latest Quake')
    ctl._nodes['big'] = Quake(ctl.poly, ctl.address, 'big', 'Biggest This Week')
    ctl._nodes['world'] = Quake(ctl.poly, ctl.address, 'world', 'Biggest In World')
    ctl._nodes['near'] = Quake(ctl.poly, ctl.address, 'near', 'Closest To You')
    for node in ctl._nodes.values():
        ctl.poly.addNode(node)
    time.sleep(3)
    ctl._ready = True
    # values sent while the eisy was still adding the nodes can be lost, so send them all once more
    threading.Timer(60.0, resend, args=(ctl,)).start()


def resend(ctl):
    with LOCK:
        for node in ctl._nodes.values():
            node.reportDrivers()


def interval(ctl):
    return 120 if ctl._fails else 300


def location(ctl, params):
    lat, lon = str(params.get('latitude') or '').strip(), str(params.get('longitude') or '').strip()
    if lat or lon:
        try:
            pos = (float(lat), float(lon))
        except ValueError:
            raise ValueError('latitude and longitude must both be numbers')
        if not (-90 <= pos[0] <= 90 and -180 <= pos[1] <= 180):
            raise ValueError('latitude or longitude is out of range')
        return pos
    zip_code = str(params.get('zip_code') or '').strip()[:5]
    if not re.fullmatch(r'\d{5}', zip_code):
        raise ValueError('enter your 5 digit zip_code in the settings')
    path = os.path.join(ctl.persist_dir, 'location.json')
    try:
        with open(path) as f:
            saved = json.load(f)
        if saved.get('zip') == zip_code:
            return (saved['lat'], saved['lon'])
    except (OSError, ValueError, KeyError):
        pass
    place = json.loads(fetch(ZIP_URL % zip_code))['places'][0]
    pos = (float(place['latitude']), float(place['longitude']))
    with open(path, 'w') as f:
        json.dump({'zip': zip_code, 'lat': pos[0], 'lon': pos[1]}, f)
    return pos


def number(value, default, low, high):
    try:
        return min(high, max(low, float(value)))
    except (TypeError, ValueError):
        return default


def refresh_now(ctl):
    if not getattr(ctl, '_ready', False):
        return
    with LOCK:
        ctl._last = time.time()
        params = getattr(ctl, '_params', {}) or {}
        try:
            here, lost = location(ctl, params), None
        except Exception as ex:
            here, lost = None, ex
        try:
            ctl._world = parse(fetch(WORLD_URL), here)
        except Exception as ex:
            LOGGER.warning('Earthquake Watch: cannot read the world list: %s', ex)
        if lost:
            ex = lost
            ctl._fails += 1
            ctl.setDriver('ST', 0)
            notice(ctl, 'Earthquake Watch cannot find your location: %s.' % ex)
            draw(ctl)
            return
        radius = number(params.get('radius_miles'), 200, 5, 3000)
        smallest = number(params.get('min_magnitude'), 2.5, 0, 9)
        now = time.time()
        url = QUERY + urllib.parse.urlencode({
            'format': 'geojson', 'latitude': '%.4f' % here[0], 'longitude': '%.4f' % here[1],
            'maxradiuskm': int(radius * 1.60934), 'minmagnitude': smallest, 'eventtype': 'earthquake',
            'starttime': time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(now - WEEK)),
            'orderby': 'time', 'limit': 1000})
        try:
            quakes = parse(fetch(url), here)
        except Exception as ex:
            ctl._fails += 1
            LOGGER.warning('Earthquake Watch: cannot read USGS: %s', ex)
            if ctl._fails >= 3:
                ctl.setDriver('ST', 0)
                notice(ctl, 'Earthquake Watch cannot read the U.S. Geological Survey. Values may be old.')
            draw(ctl)
            return
        path = os.path.join(ctl.persist_dir, 'seen.json')
        try:
            with open(path) as f:
                seen, first_run = json.load(f), False
        except (OSError, ValueError):
            seen, first_run = {}, True
        mark_seen(seen, quakes, now, first_run)
        try:
            with open(path, 'w') as f:
                json.dump(seen, f)
        except OSError as ex:
            LOGGER.warning('Earthquake Watch: %s', ex)
        ctl._quakes = quakes
        ctl._fails = 0
        ctl.setDriver('ST', 1)
        notice(ctl, '')
        draw(ctl)

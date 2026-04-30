import curses
import random
import time
from Player import Creature, Item, Player

# Board setup and game state
GAME_WIDTH = 10
GAME_HEIGHT = 10

ENEMY_TEMPLATES = [
    {'name': 'Goblin', 'species': 'Goblin', 'attack': 3, 'health': 12, 'speed': 2},
    {'name': 'Wolf', 'species': 'Wolf', 'attack': 4, 'health': 14, 'speed': 3},
    {'name': 'Orc', 'species': 'Orc', 'attack': 5, 'health': 18, 'speed': 2},
    {'name': 'Ogre', 'species': 'Ogre', 'attack': 6, 'health': 22, 'speed': 1},
]

initial_game_data = {
    'width': GAME_WIDTH,
    'height': GAME_HEIGHT,
    'player': {'x': 0, 'y': 0, 'score': 0},
    'player_icon': '👮',
    'creature_icon': '👹',
    'obstacle_icon': '▓▓',
    'potion_icon': '🍹',
    'chest_icon': '🎁',
    'empty': '  ',
}

game_data = {}


def create_enemy(level):
    template = random.choice(ENEMY_TEMPLATES)
    health = template['health'] + level * 4
    attack = template['attack'] + level
    speed = max(1, template['speed'] + level // 2)
    return Creature(template['name'], template['species'], attack, health, speed)


def create_potion():
    return Item('Health Potion', 'heal', 0, 10, 0)


def create_treasure(level):
    roll = random.random()
    if roll < 0.5:
        return Item(f'Battle Axe +{level}', 'weapon', 2 + level, 0, 0)
    return Item(f'Sturdy Armor +{level}', 'armor', 0, 5 + level, 0)


def reset_game_data():
    game_data.clear()
    game_data.update({
        'width': initial_game_data['width'],
        'height': initial_game_data['height'],
        'player': initial_game_data['player'].copy(),
        'player_icon': initial_game_data['player_icon'],
        'creature_icon': initial_game_data['creature_icon'],
        'obstacle_icon': initial_game_data['obstacle_icon'],
        'potion_icon': initial_game_data['potion_icon'],
        'chest_icon': initial_game_data['chest_icon'],
        'empty': initial_game_data['empty'],
        'player_obj': Player(),
        'level': 1,
        'score': 0,
        'message': '',
    })
    new_level()


def generate_dungeon():
    width = game_data['width']
    height = game_data['height']
    positions = {(game_data['player']['x'], game_data['player']['y'])}

    obstacles = []
    while len(obstacles) < 5:
        x = random.randrange(width)
        y = random.randrange(height)
        if (x, y) in positions:
            continue
        obstacles.append({'x': x, 'y': y})
        positions.add((x, y))

    collectibles = []
    potion_count = 0

    # Always place exactly one chest on every level.
    while True:
        x = random.randrange(width)
        y = random.randrange(height)
        if (x, y) in positions:
            continue
        item = create_treasure(game_data['level'])
        collectibles.append({
            'x': x, 'y': y, 'collected': False, 'item': item, 'is_chest': True
        })
        positions.add((x, y))
        break

    for _ in range(random.randint(1, 2)):
        while True:
            x = random.randrange(width)
            y = random.randrange(height)
            if (x, y) in positions:
                continue

            item = create_potion()
            potion_count += 1
            is_chest = False

            collectibles.append({
                'x': x, 'y': y, 'collected': False, 'item': item, 'is_chest': is_chest
            })
            positions.add((x, y))
            break

    while True:
        x = random.randrange(width)
        y = random.randrange(height)
        if (x, y) in positions:
            continue
        break

    game_data['obstacles'] = obstacles
    game_data['collectibles'] = collectibles
    game_data['creature_pos'] = {'x': x, 'y': y}


def display_welcome_screen():
    print()
    print('Welcome to The Dungeon!')
    print()
    print('Use W/A/S/D for movement')
    print('Collect potions and treasures to grow stronger!')


def draw_board(stdscr):
    stdscr.clear()
    max_y, max_x = stdscr.getmaxyx()
    for y in range(game_data['height']):
        if y >= max_y:
            break
        row = ''
        for x in range(game_data['width']):
            if game_data['player']['x'] == x and game_data['player']['y'] == y:
                row += game_data['player_icon']
            elif game_data['creature_pos']['x'] == x and game_data['creature_pos']['y'] == y:
                row += game_data['creature_icon']
            elif any(o['x'] == x and o['y'] == y for o in game_data['obstacles']):
                row += game_data['obstacle_icon']
            elif any(c['x'] == x and c['y'] == y and not c['collected'] for c in game_data['collectibles']):
                collectible = next((c for c in game_data['collectibles'] if c['x'] == x and c['y'] == y and not c['collected']), None)
                if collectible and collectible.get('is_chest'):
                    row += game_data['chest_icon']
                else:
                    row += game_data['potion_icon']
            else:
                row += game_data['empty']
        try:
            stdscr.addnstr(y, 0, row, max_x, curses.color_pair(1))
        except curses.error:
            pass

    status_lines = [
        f"Level: {game_data['level']}",
        game_data['player_obj'].status_text(),
        f"Score: {game_data['player']['score']}",
        game_data.get('message', ''),
        'Move with W/A/S/D, Q to quit',
    ]
    
    for i, line in enumerate(status_lines):
        row = game_data['height'] + 1 + i
        if row < max_y:
            try:
                stdscr.addstr(row, 0, line[:max_x])
            except curses.error:
                pass
    
    stdscr.refresh()


def check_collectibles():
    for collectible in game_data['collectibles']:
        if not collectible['collected'] and game_data['player']['x'] == collectible['x'] and game_data['player']['y'] == collectible['y']:
            collectible['collected'] = True
            item = collectible['item']

            pickup_text = game_data['player_obj'].add_item(item)
            if item.type == 'heal':
                game_data['player_obj'].heal(5)
                pickup_text = f"{pickup_text} It restores 5 HP immediately."

            game_data['player']['score'] += 5
            return pickup_text
    return None


def move_player(key):
    key = key.lower()
    px = game_data['player']['x']
    py = game_data['player']['y']
    new_x, new_y = px, py

    if key == 'w' and py > 0:
        new_y -= 1
    elif key == 's' and py < game_data['height'] - 1:
        new_y += 1
    elif key == 'a' and px > 0:
        new_x -= 1
    elif key == 'd' and px < game_data['width'] - 1:
        new_x += 1
    else:
        return False

    if any(o['x'] == new_x and o['y'] == new_y for o in game_data['obstacles']):
        return False

    game_data['player']['x'] = new_x
    game_data['player']['y'] = new_y
    game_data['player']['score'] += 1
    return True


def move_creature():
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    random.shuffle(directions)
    ex = game_data['creature_pos']['x']
    ey = game_data['creature_pos']['y']

    valid_moves = []
    for dx, dy in directions:
        new_x = ex + dx
        new_y = ey + dy
        if not (0 <= new_x < game_data['width'] and 0 <= new_y < game_data['height']):
            continue
        if any(o['x'] == new_x and o['y'] == new_y for o in game_data['obstacles']):
            continue
        valid_moves.append((new_x, new_y))

    if valid_moves:
        new_x, new_y = random.choice(valid_moves)
        game_data['creature_pos']['x'] = new_x
        game_data['creature_pos']['y'] = new_y


def battle_creature(stdscr):
    player = game_data['player_obj']
    enemy = game_data['creature']

    stdscr.nodelay(False)
    max_y, max_x = stdscr.getmaxyx()
    
    while player.is_alive() and enemy.is_alive():
        stdscr.clear()
        try:
            stdscr.addstr(1, 0, 'Encounter!')
            if 3 < max_y:
                stdscr.addstr(3, 0, player.status_text()[:max_x])
            if 4 < max_y:
                stdscr.addstr(4, 0, f"{enemy.species}: {enemy.health}/{enemy.max_health} HP"[:max_x])
            if 6 < max_y:
                stdscr.addstr(6, 0, 'Press A to attack, H to heal, Q to surrender.'[:max_x])
        except curses.error:
            pass
        
        stdscr.refresh()

        key = stdscr.getkey().lower()
        if key == 'q':
            player.receive_damage(player.health)
            break

        action_message = ''
        if key == 'h':
            heal_text = player.use_healing_item()
            action_message = heal_text or 'No healing item available.'
            if enemy.is_alive():
                player.receive_damage(enemy.attack)
        elif key == 'a':
            action_message = player.attack_creature(enemy)
            if enemy.is_alive():
                action_message += ' ' + enemy.attack_text()
                player.receive_damage(enemy.attack)
        else:
            continue

        stdscr.clear()
        try:
            stdscr.addstr(1, 0, 'Encounter!')
            if 3 < max_y:
                stdscr.addstr(3, 0, player.status_text()[:max_x])
            if 4 < max_y:
                stdscr.addstr(4, 0, f"{enemy.species}: {enemy.health}/{enemy.max_health} HP"[:max_x])
            if 6 < max_y:
                stdscr.addstr(6, 0, action_message[:max_x])
        except curses.error:
            pass
        
        stdscr.refresh()
        time.sleep(0.8)

    stdscr.nodelay(True)
    return player.is_alive()


def spawn_collectible():
    # Potions do not respawn once a level has been generated.
    return


def new_level():
    game_data['level'] += 1
    game_data['creature'] = create_enemy(game_data['level'])
    game_data['player']['x'] = 0
    game_data['player']['y'] = 0
    game_data['message'] = ''
    generate_dungeon()


def play_game(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_WHITE, -1)

    stdscr.nodelay(True)
    draw_board(stdscr)

    while True:
        try:
            key = stdscr.getkey()
        except curses.error:
            key = None

        if key:
            if key.lower() == 'q':
                break
            moved = move_player(key)
            if moved:
                if game_data['player']['x'] == game_data['creature_pos']['x'] and game_data['player']['y'] == game_data['creature_pos']['y']:
                    alive = battle_creature(stdscr)
                    if not alive:
                        break
                    if not game_data['creature'].is_alive():
                        game_data['player']['score'] += 10
                        new_level()
                        draw_board(stdscr)
                        continue
                else:
                    pickup_text = check_collectibles()
                    game_data['message'] = pickup_text or ''

                move_creature()
                if game_data['player']['x'] == game_data['creature_pos']['x'] and game_data['player']['y'] == game_data['creature_pos']['y']:
                    alive = battle_creature(stdscr)
                    if not alive:
                        break
                    if not game_data['creature'].is_alive():
                        game_data['player']['score'] += 10
                        new_level()
                        draw_board(stdscr)
                        continue

                # Potions should only spawn once per level during dungeon generation.
                if not game_data['player_obj'].is_alive():
                    break
                draw_board(stdscr)

        time.sleep(0.1)

    stdscr.clear()
    max_y, max_x = stdscr.getmaxyx()
    try:
        if 2 < max_y:
            stdscr.addstr(2, 2, 'GAME OVER')
        if 4 < max_y:
            stdscr.addstr(4, 2, f'Final Score: {game_data["player"]["score"]}'[:max_x-2])
        if 5 < max_y:
            stdscr.addstr(5, 2, f'Level reached: {game_data["level"]}'[:max_x-2])
        if 7 < max_y:
            stdscr.addstr(7, 2, 'Press any key to exit.')
    except curses.error:
        pass
    stdscr.refresh()
    stdscr.nodelay(False)
    try:
        stdscr.getkey()
    except curses.error:
        pass


def main():
    display_welcome_screen()
    input('Press Enter to start...')
    reset_game_data()
    curses.wrapper(play_game)


if __name__ == '__main__':
    main()

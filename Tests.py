from Player import Creature, Item, Player
from Curses import display_welcome_screen, move_player, check_collectibles, game_data, reset_game_data, generate_dungeon, spawn_collectible


def test_item_info():
    item = Item('Example Item', 'Weapon', 2, 3, 1)
    assert item.item_info() == 'This item is a Example Item with the stats: 2 attack boost, 3 health boost, and 1 speed boost.'


def test_item_pickup_text():
    item = Item('Example Item', 'Weapon', 2, 3, 1)
    assert item.pickup_text() == 'You got a new item! It is a Example Item with the stats: 2 attack boost, 3 health boost, and 1 speed boost.'


def test_creature_info():
    creature = Creature('Example Creature', 'Beast', 5, 10, 3)
    assert creature.creature_info() == 'This creature is a Beast with the stats: 5 attack, 10 health, and 3 speed.'


def test_creature_appear_text():
    creature = Creature('Example Creature', 'Beast', 5, 10, 3)
    assert creature.appear_text() == 'A new creature has appeared! It is a Beast with the stats: 5 attack, 10 health, and 3 speed.'


def test_player_attack_reduces_creature_health():
    player = Player('Hero', attack=4, health=20, speed=3)
    creature = Creature('Goblin', 'Goblin', 3, 10, 2)
    player.attack_creature(creature)
    assert creature.health == 6


def test_player_receive_damage():
    player = Player('Hero', attack=4, health=20, speed=3)
    player.receive_damage(5)
    assert player.health == 15


def test_player_adds_healing_item_to_inventory():
    player = Player('Hero', attack=4, health=20, speed=3)
    potion = Item('Health Potion', 'heal', 0, 10, 0)
    player.add_item(potion)
    assert player.healing_item_count() == 1
    assert player.attack == 4


def test_player_uses_healing_item():
    player = Player('Hero', attack=4, health=20, speed=3)
    player.receive_damage(10)
    player.add_item(Item('Health Potion', 'heal', 0, 10, 0))
    result = player.use_healing_item()
    assert 'uses Health Potion' in result
    assert player.health == 20
    assert player.healing_item_count() == 0


def test_move_player_updates_state():
    reset_game_data()
    game_data['player']['x'] = 1
    game_data['player']['y'] = 1
    game_data['obstacles'] = []
    previous_score = game_data['player']['score']
    moved = move_player('w')
    assert moved is True
    assert game_data['player']['y'] == 0
    assert game_data['player']['score'] == previous_score + 1


def test_check_collectibles_picks_up_potion():
    reset_game_data()
    game_data['player']['x'] = 2
    game_data['player']['y'] = 1
    game_data['player_obj'].health = 10
    game_data['collectibles'] = [
        {'x': 2, 'y': 1, 'collected': False, 'item': Item('Health Potion', 'heal', 0, 10, 0), 'is_chest': False}
    ]
    collected = check_collectibles()
    assert collected is not None
    assert game_data['player_obj'].healing_item_count() == 1
    assert game_data['collectibles'][0]['collected'] is True


def test_check_collectibles_picks_up_chest():
    reset_game_data()
    game_data['player']['x'] = 2
    game_data['player']['y'] = 1
    game_data['player_obj'].health = 10
    old_attack = game_data['player_obj'].attack
    game_data['collectibles'] = [
        {'x': 2, 'y': 1, 'collected': False, 'item': Item('Battle Axe +1', 'weapon', 3, 0, 0), 'is_chest': True}
    ]
    collected = check_collectibles()
    assert collected is not None
    assert game_data['player_obj'].attack == old_attack + 3
    assert game_data['collectibles'][0]['collected'] is True


def test_item_apply_to_player_buffs_attack():
    player = Player('Hero', attack=4, health=20, speed=3)
    item = Item('Battle Axe +2', 'weapon', 2, 0, 0)
    result = item.apply_to_player(player)
    assert player.attack == 6
    assert item in player.items
    assert 'gains 2 attack' in result


def test_generate_dungeon_has_exactly_one_chest():
    reset_game_data()
    generate_dungeon()
    chest_count = sum(1 for c in game_data['collectibles'] if c['is_chest'])
    assert chest_count == 1


def test_generate_dungeon_has_at_most_two_potions():
    reset_game_data()
    generate_dungeon()
    potion_count = sum(1 for c in game_data['collectibles'] if c['item'].type == 'heal')
    assert potion_count <= 2


def test_spawn_collectible_does_not_add_potions():
    reset_game_data()
    game_data['collectibles'] = []
    spawn_count = len(game_data['collectibles'])
    spawn_collectible()
    assert len(game_data['collectibles']) == spawn_count

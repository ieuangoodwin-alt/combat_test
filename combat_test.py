"""
Author: Ieuan
Version:       1.0
Description:  TODO: ADD DESCRIPTION HERE 

"""
"""
-------------------
NOTE: The following instructional comment was added by the project maintainer
 (not the file's author) to help team get started. You are free to remove it 
 once you understand it 

This file is set up so you can add your own room movement logic without worrying about the rest 
of the game.

Inside any CombatManagement method, you can use:
    self.command_line  # to access menu, message, etc.
    self.game_data     # to access and modify game data

For example, to show a menu:
    self.command_line.menu("Room Menu", {"Option 1": self.some_method})

NOTE: Make sure for each function you pass in the keyword self and every time you want to call a 
function use self.THE_FUCTION_NAME() You do not need to understand what self is or what a class is

NOTE: Run this script in the root folder spaceship-evacuation and 
type python3 roles/combat_managment.py to exucute this file. Make sure at the bottom inside of
if __name__ == "__main__" you right game.THE_FUNCTION_YOU_WANT_TO_TEST() it will not work otherwise 
"""
import random

class CombatManagement:
    def __init__(self, game_data):
        """
        Initialize combat management system
        
        Arguments: 
            game_data - Game data object with .get() and .set() methods
        """
        self.game_data = game_data
        
        # Initialize player stats from game data
        self.player_hp = game_data.get(['health']) or 30
        self.player_max_hp = 30
        
        # Check inventory for items
        inventory = game_data.get(['player_inventory']) or []
        self.has_knife = 'knife' in inventory
        self.has_medkit = 'medkit' in inventory
        self.medkit_uses = 1 if self.has_medkit else 0
        
        # Combat state
        self.is_blocking = False
        self.current_alien = None
        self.alien_hp = 0
        self.alien_max_hp = 0
        self.alien_name = ""
        self.alien_damage_min = 0
        self.alien_damage_max = 0
    
    def initialise_enemies(self):
        """
        Adds all the NPC data and enemies to gameInfo.json when new game is launched.
        This can store enemy definitions for both Scout and Invader.
        """
        enemies = {
            "alien_scout": {
                "name": "Alien Scout",
                "hp": 30,
                "damage_min": 5,
                "damage_max": 9,
                "description": "A fast, agile alien scout with deadly precision"
            },
            "alien_invader": {
                "name": "Alien Invader", 
                "hp": 50,
                "damage_min": 7,
                "damage_max": 12,
                "description": "A massive, heavily armored alien warrior"
            }
        }
        
        # Update game data with enemy definitions
        self.game_data.set(['enemies'], enemies)
        return enemies
    
    def check_if_enemy_alive(self, enemy_type):
        """
        Checks if the enemy is alive by checking gameInfo.json
        
        Arguments:
            enemy_type - String: "alien_scout" or "alien_invader"
        
        Returns:
            Boolean - True if enemy is alive, False if defeated
        """
        defeated_enemies = self.game_data.get(['defeated_enemies']) or []
        return enemy_type not in defeated_enemies
    
    def attack_enemy(self, weapon):
        """
        Player attacks the enemy with chosen weapon
        
        Arguments:
            weapon - String: "FISTS" or "KNIFE"
        
        Returns:
            Dictionary with attack results
        """
        if weapon.upper() == "FISTS":
            damage = random.randint(1, 6)
            message = f"You punch the alien with your fists! Dealt {damage} damage."
        elif weapon.upper() == "KNIFE":
            # Check inventory for knife
            inventory = self.game_data.get(['player_inventory']) or []
            if 'knife' not in inventory:
                return {
                    'success': False,
                    'message': "You don't have a knife!",
                    'damage': 0
                }
            damage = random.randint(9, 18)
            message = f"You slash the alien with the knife! Dealt {damage} damage."
        else:
            return {
                'success': False,
                'message': "Invalid weapon!",
                'damage': 0
            }
        
        self.alien_hp -= damage
        
        return {
            'success': True,
            'message': message,
            'damage': damage,
            'alien_hp': max(0, self.alien_hp),
            'alien_max_hp': self.alien_max_hp
        }
    
    def player_block(self):
        """
        Player blocks, reducing next attack damage by 50%
        
        Returns:
            Dictionary with block status
        """
        self.is_blocking = True
        return {
            'success': True,
            'message': "You brace yourself and prepare to block the next attack!"
        }
    
    def use_medkit(self):
        """
        Player uses medkit to restore 10 HP
        
        Returns:
            Dictionary with heal results
        """
        # Check inventory for medkit
        inventory = self.game_data.get(['player_inventory']) or []
        
        if self.medkit_uses <= 0 or 'medkit' not in inventory:
            return {
                'success': False,
                'message': "You don't have any medkits left!"
            }
        
        if self.player_hp >= self.player_max_hp:
            return {
                'success': False,
                'message': "You're already at full health!"
            }
        
        heal_amount = min(30, self.player_max_hp - self.player_hp)
        self.player_hp += heal_amount
        self.medkit_uses -= 1
        
        # Update game data
        self.game_data.set(['health'], self.player_hp)
        
        # Remove medkit from inventory after use
        if self.medkit_uses <= 0:
            inventory.remove('medkit')
            self.game_data.set(['player_inventory'], inventory)
        
        return {
            'success': True,
            'message': f"You used a medkit and restored {heal_amount} HP!",
            'heal_amount': heal_amount,
            'player_hp': self.player_hp,
            'medkits_remaining': self.medkit_uses
        }
    
    def alien_attack(self):
        """
        Alien attacks the player
        
        Returns:
            Dictionary with attack results
        """
        if self.alien_hp <= 0:
            return {'success': False, 'message': 'Alien is already defeated'}
        
        damage = random.randint(self.alien_damage_min, self.alien_damage_max)
        
        if self.current_alien == "alien_invader":
            message = "The massive alien lunges at you with razor-sharp claws!"
        else:
            message = "The alien scout strikes with surprising speed!"
        
        if self.is_blocking:
            damage = damage // 2
            message += f"\nYou blocked! Damage reduced to {damage}!"
            self.is_blocking = False
        else:
            message += f"\nThe alien dealt {damage} damage!"
        
        self.player_hp -= damage
        
        # Update game data
        self.game_data.set(['health'], self.player_hp)
        
        return {
            'success': True,
            'message': message,
            'damage': damage,
            'player_hp': max(0, self.player_hp),
            'player_max_hp': self.player_max_hp
        }
    
    def check_combat_over(self):
        """
        Check if combat has ended (win or loss)
        
        Returns:
            Dictionary with combat status
        """
        if self.player_hp <= 0:
            return {
                'combat_over': True,
                'player_won': False,
                'message': f"You have been defeated by the {self.alien_name.lower()}..."
            }
        
        if self.alien_hp <= 0:
            # Mark enemy as defeated
            defeated_enemies = self.game_data.get(['defeated_enemies']) or []
            defeated_enemies.append(self.current_alien)
            self.game_data.set(['defeated_enemies'], defeated_enemies)
            
            return {
                'combat_over': True,
                'player_won': True,
                'message': f"The {self.alien_name.lower()} collapses to the floor! You survived!"
            }
        
        return {
            'combat_over': False,
            'player_won': None,
            'message': 'Combat continues...'
        }
    
    def start_combat(self, enemy_type):
        """
        Initialize combat with specified enemy type
        
        Arguments:
            enemy_type - String: "alien_scout" or "alien_invader"
        
        Returns:
            Dictionary with combat initialization info
        """
        # Check if enemy was already defeated
        if not self.check_if_enemy_alive(enemy_type):
            return {
                'success': False,
                'message': f"The {enemy_type} has already been defeated!"
            }
        
        # Get enemies data
        enemies = self.game_data.get(['enemies'])
        
        # Initialize enemies if not done
        if not enemies:
            enemies = self.initialise_enemies()
        
        enemy_data = enemies.get(enemy_type)
        
        if not enemy_data:
            return {
                'success': False,
                'message': f"Unknown enemy type: {enemy_type}"
            }
        
        # Refresh player stats from game data
        self.player_hp = self.game_data.get(['health']) or 30
        inventory = self.game_data.get(['player_inventory']) or []
        self.has_knife = 'knife' in inventory
        self.has_medkit = 'medkit' in inventory
        self.medkit_uses = 1 if self.has_medkit else 0
        
        # Set up combat
        self.current_alien = enemy_type
        self.alien_name = enemy_data['name']
        self.alien_hp = enemy_data['hp']
        self.alien_max_hp = enemy_data['hp']
        self.alien_damage_min = enemy_data['damage_min']
        self.alien_damage_max = enemy_data['damage_max']
        self.is_blocking = False
        
        return {
            'success': True,
            'message': f"A {self.alien_name.upper()} BLOCKS YOUR PATH!",
            'alien_name': self.alien_name,
            'alien_hp': self.alien_hp,
            'description': enemy_data['description']
        }
    
    def output_combat_status(self):
        """
        Output current combat status to the user
        
        Returns:
            Dictionary with current status
        """
        inventory = self.game_data.get(['player_inventory']) or []
        
        return {
            'player_hp': self.player_hp,
            'player_max_hp': self.player_max_hp,
            'alien_name': self.alien_name,
            'alien_hp': self.alien_hp,
            'alien_max_hp': self.alien_max_hp,
            'medkits': self.medkit_uses,
            'has_knife': 'knife' in inventory
        }
    
    def get_combat_menu(self):
        """
        Get available combat options for the player
        
        Returns:
            List of available actions
        """
        actions = [
            {'id': 1, 'name': 'FIGHT', 'description': 'Attack the enemy'},
            {'id': 2, 'name': 'BLOCK', 'description': 'Reduce incoming damage by 50%'},
            {'id': 3, 'name': 'ITEMS', 'description': 'Use items from inventory'}
        ]
        return actions
    
    def get_weapon_menu(self):
        """
        Get available weapons for the player
        
        Returns:
            List of available weapons
        """
        inventory = self.game_data.get(['player_inventory']) or []
        
        weapons = [
            {'id': 1, 'name': 'FISTS', 'damage': '1-6', 'available': True}
        ]
        
        if 'knife' in inventory:
            weapons.append({
                'id': 2, 'name': 'KNIFE', 'damage': '9-18', 'available': True
            })
        
        return weapons
class MockGameData:
    def __init__(self):
        self.data = {
            'health': 30,
            'player_inventory': ['knife', 'medkit'],
            'defeated_enemies': [],
            'enemies': None
        }
    
    def get(self, keys):
        """Get value using key path like ['health']"""
        result = self.data
        for key in keys:
            result = result.get(key) if isinstance(result, dict) else None
        return result
    
    def set(self, keys, value):
        """Set value using key path like ['health']"""
        if len(keys) == 1:
            self.data[keys[0]] = value
        # Add more complex nested setting if needed

# Example of how to integrate this into your main game
if __name__ == "__main__":
    # Simulate game data with the object
    game_data = MockGameData()
    
    # Create combat manager
    combat = CombatManagement(game_data)
    
    # Example: Start combat with invader
    print("=== STARTING COMBAT ===")
    start = combat.start_combat("alien_invader")  # Changed to alien_invader
    print(start['message'])
    print()
    
    # Game loop
    while True:
        # Show status
        status = combat.output_combat_status()
        print("\n" + "="*50)
        print(f"PLAYER: {status['player_hp']}/{status['player_max_hp']} HP")
        print(f"{status['alien_name']}: {status['alien_hp']}/{status['alien_max_hp']} HP")
        print(f"Medkits: {status['medkits']}")
        print("="*50)
        
        # Player menu
        print("\nWhat will you do?")
        print("1. FIGHT")
        print("2. BLOCK")
        print("3. ITEMS")
        
        choice = input("Enter choice (1-3): ").strip()
        
        # Handle player action
        if choice == "1":
            weapons = combat.get_weapon_menu()
            print("\nChoose weapon:")
            for w in weapons:
                print(f"{w['id']}. {w['name']} ({w['damage']} damage)")
            
            weapon_choice = input("Enter weapon: ").strip()
            weapon_name = "FISTS" if weapon_choice == "1" else "KNIFE"
            
            result = combat.attack_enemy(weapon_name)
            print(result['message'])
            
        elif choice == "2":
            result = combat.player_block()
            print(result['message'])
            
        elif choice == "3":
            result = combat.use_medkit()
            print(result['message'])
            if not result['success']:
                continue  # Don't use a turn if medkit failed
        else:
            print("Invalid choice!")
            continue
        
        # Check if alien dead
        check = combat.check_combat_over()
        if check['combat_over']:
            print("\n" + "="*50)
            print(check['message'])
            print("="*50)
            break
        
        # Alien attacks
        alien_result = combat.alien_attack()
        print("\n" + alien_result['message'])
        
        # Check if player dead
        check = combat.check_combat_over()
        if check['combat_over']:
            print("\n" + "="*50)
            print(check['message'])
            print("="*50)
            break

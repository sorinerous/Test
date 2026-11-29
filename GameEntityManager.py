import time

class Component:
    def __init__(self, name):
        self.name = name

class PositionComponent(Component):
    def __init__(self, x, y):
        super().__init__("Position")
        self.x = x
        self.y = y

class HealthComponent(Component):
    def __init__(self, hp):
        super().__init__("Health")
        self.hp = hp

class Entity:
    def __init__(self, entity_id):
        self.id = entity_id
        self.components = {}
        # BUG 1: Circular Reference
        # The entity stores a reference to the manager, and the manager stores the entity.
        # In a larger system with custom __del__ methods, this prevents GC.
        self.manager = None 

    def add_component(self, component):
        self.components[type(component)] = component

    def get_component(self, component_type):
        return self.components.get(component_type)

class EntityManager:
    def __init__(self):
        self.entities = []

    def create_entity(self):
        entity_id = len(self.entities)
        entity = Entity(entity_id)
        entity.manager = self # Establishing the circular link
        self.entities.append(entity)
        return entity

    def update(self):
        """
        Updates all entities and removes those that are 'dead'.
        """
        print(f"Updating {len(self.entities)} entities...")
        
        # BUG 2: Iterator Invalidation
        # Removing items from a list while iterating over it in a for-loop
        # causes the iterator to skip the element immediately following the removed one.
        for entity in self.entities:
            health = entity.get_component(HealthComponent)
            
            # Simulate some game logic
            if health and health.hp <= 0:
                print(f"Entity {entity.id} died. Removing...")
                self.entities.remove(entity) 

        # BUG 3: Stability Risk / Null Pointer Logic
        # This function assumes the entity always has a PositionComponent.
        # If an entity is created without one, this will crash the main game loop.
        self._sync_positions()

    def _sync_positions(self):
        for entity in self.entities:
            pos = entity.get_component(PositionComponent)
            # RISK: No check if pos is None before accessing attributes
            print(f"Entity {entity.id} is at {pos.x}, {pos.y}")

# --- Test Execution ---
if __name__ == "__main__":
    em = EntityManager()

    # Setup: Create 5 entities
    # Entity 0: Healthy
    e0 = em.create_entity()
    e0.add_component(PositionComponent(0, 0))
    e0.add_component(HealthComponent(100))

    # Entity 1: Dead (Should be removed)
    e1 = em.create_entity()
    e1.add_component(PositionComponent(10, 10))
    e1.add_component(HealthComponent(0))

    # Entity 2: Dead (Should be removed)
    # Because of Bug 2, this entity will likely be SKIPPED and stay alive!
    e2 = em.create_entity()
    e2.add_component(PositionComponent(20, 20))
    e2.add_component(HealthComponent(0))

    # Entity 3: Healthy
    e3 = em.create_entity()
    e3.add_component(PositionComponent(30, 30))
    e3.add_component(HealthComponent(100))

    # Entity 4: Missing Position (Will trigger Bug 3)
    e4 = em.create_entity()
    e4.add_component(HealthComponent(100))

    try:
        em.update()
    except Exception as e:
        print(f"CRASH DETECTED: {e}")
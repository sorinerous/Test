import unittest
from GameEntityManager_blind import EntityManager, PositionComponent, HealthComponent

class TestGameEntityManager(unittest.TestCase):
    def test_bug_01_iteration_removal(self):
        em = EntityManager()
        e1 = em.create_entity()
        e1.add_component(HealthComponent(0))
        e2 = em.create_entity()
        e2.add_component(HealthComponent(0))
        
        em.update()
        
        # Both should be removed. If BUG-01 exists, e2 will remain.
        self.assertEqual(len(em.entities), 0, f"Expected 0 entities, found {len(em.entities)}. BUG-01 triggered.")

    def test_bug_02_missing_component(self):
        em = EntityManager()
        e1 = em.create_entity()
        # No PositionComponent added
        
        try:
            em.update()
            self.fail("Should have raised AttributeError due to BUG-02")
        except AttributeError as e:
            print(f"Caught expected BUG-02: {e}")
        except Exception as e:
            self.fail(f"Unexpected exception: {e}")

if __name__ == '__main__':
    unittest.main()

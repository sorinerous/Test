from GameEntityManager_blind import EntityManager, PositionComponent, HealthComponent

def test_bug_01_iteration_skip():
    print("Testing BUG-01: Iteration Skip...")
    em = EntityManager()
    
    e0 = em.create_entity()
    e0.add_component(HealthComponent(100))
    
    e1 = em.create_entity()
    e1.add_component(HealthComponent(0))
    
    e2 = em.create_entity()
    e2.add_component(HealthComponent(0))
    
    em.update()
    
    # If BUG-01 exists, e2 is skipped and still exists.
    # Expected: len(em.entities) == 1
    # Actual: len(em.entities) == 2
    print(f"Entities remaining: {len(em.entities)}")
    assert len(em.entities) == 1, f"BUG-01 Reproduced: Expected 1 entity, found {len(em.entities)}"
    print("BUG-01 Test Passed (Bug not present)")

def test_bug_02_none_position():
    print("\nTesting BUG-02: None Position...")
    em = EntityManager()
    
    e0 = em.create_entity()
    # No PositionComponent added
    
    try:
        em._sync_positions()
        print("BUG-02 Test Passed (Bug not present)")
    except AttributeError as e:
        print(f"BUG-02 Reproduced: {e}")
        assert True
        return
    except Exception as e:
        print(f"Unexpected exception: {e}")
        assert False
    
    assert False, "BUG-02 was NOT reproduced (no AttributeError raised)"

if __name__ == "__main__":
    try:
        test_bug_01_iteration_skip()
    except AssertionError as e:
        print(e)
        
    try:
        test_bug_02_none_position()
    except AssertionError as e:
        print(e)

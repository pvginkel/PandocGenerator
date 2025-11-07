"""Tests for shutdown coordinator."""


from app.utils.shutdown_coordinator import (
    LifetimeEvent,
    ShutdownCoordinator,
)


class TestShutdownCoordinator:
    """Tests for ShutdownCoordinator."""

    def test_initialization(self):
        """Test coordinator initializes with correct state."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)

        assert coordinator.is_shutting_down() is False

    def test_register_lifetime_notification(self):
        """Test registering lifetime notification callbacks."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        events_received = []

        def callback(event: LifetimeEvent):
            events_received.append(event)

        coordinator.register_lifetime_notification(callback)
        coordinator.shutdown()

        # Should receive PREPARE_SHUTDOWN, SHUTDOWN, AFTER_SHUTDOWN
        assert LifetimeEvent.PREPARE_SHUTDOWN in events_received
        assert LifetimeEvent.SHUTDOWN in events_received
        assert LifetimeEvent.AFTER_SHUTDOWN in events_received

    def test_register_shutdown_waiter(self):
        """Test registering shutdown waiters."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        waiter_called = []

        def waiter(timeout: float) -> bool:
            waiter_called.append(timeout)
            return True

        coordinator.register_shutdown_waiter("test_waiter", waiter)
        coordinator.shutdown()

        # Waiter should have been called
        assert len(waiter_called) == 1
        assert waiter_called[0] > 0

    def test_is_shutting_down_after_shutdown(self):
        """Test is_shutting_down returns True after shutdown initiated."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)

        assert coordinator.is_shutting_down() is False

        coordinator.shutdown()

        assert coordinator.is_shutting_down() is True

    def test_shutdown_idempotent(self):
        """Test shutdown can be called multiple times safely."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        callback_count = []

        def callback(event: LifetimeEvent):
            callback_count.append(event)

        coordinator.register_lifetime_notification(callback)

        # Call shutdown twice
        coordinator.shutdown()
        coordinator.shutdown()

        # Callbacks should only be invoked once
        assert callback_count.count(LifetimeEvent.PREPARE_SHUTDOWN) == 1

    def test_shutdown_waiter_timeout(self):
        """Test shutdown waiter respects timeout."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=1)
        waiter_called = []

        def slow_waiter(timeout: float) -> bool:
            waiter_called.append(timeout)
            import time
            time.sleep(2)  # Sleep longer than timeout
            return False

        coordinator.register_shutdown_waiter("slow_waiter", slow_waiter)
        coordinator.shutdown()

        # Waiter should have been called
        assert len(waiter_called) == 1

    def test_multiple_waiters(self):
        """Test multiple shutdown waiters are called sequentially."""
        coordinator = ShutdownCoordinator(graceful_shutdown_timeout=10)
        waiter1_called = []
        waiter2_called = []

        def waiter1(timeout: float) -> bool:
            waiter1_called.append(True)
            return True

        def waiter2(timeout: float) -> bool:
            waiter2_called.append(True)
            return True

        coordinator.register_shutdown_waiter("waiter1", waiter1)
        coordinator.register_shutdown_waiter("waiter2", waiter2)

        coordinator.shutdown()

        assert len(waiter1_called) == 1
        assert len(waiter2_called) == 1

"""Test the Telegram gateway without actually connecting."""
import asyncio, os, sys

# Mock the telegram module
class MockBot:
    def __init__(self, *args, **kwargs): pass
    async def send_message(self, *args, **kwargs):
        print(f"[BOT SEND] {kwargs.get('text', '')[:100]}")

class MockUpdate:
    class effective_user:
        id = 12345
        first_name = "Test"
    message = None
    
    class Message:
        text = "Hello TRISMEGISTUS"
        reply_text = None
        
        async def reply_text(self, text, **kwargs):
            print(f"[BOT REPLY] {text[:100]}")
    
    message = Message()

async def test_gateway():
    """Test the gateway with mock objects."""
    from trismegistus.telegram.gateway import TelegramGateway
    
    # Create gateway with fake token
    gateway = TelegramGateway("fake_token_for_testing")
    
    # Start subsystems
    await gateway.kernel.initialize_subsystems()
    
    print("✅ Gateway initialized")
    
    # Test commands
    mock_update = MockUpdate()
    mock_update.message.text = "Hello TRISMEGISTUS"
    
    # Simulate /start
    print("\n--- /start ---")
    await gateway.cmd_start(mock_update, None)
    
    # Simulate /status
    print("\n--- /status ---")
    await gateway.cmd_status(mock_update, None)
    
    # Simulate /demo
    print("\n--- /demo ---")
    await gateway.cmd_demo(mock_update, None)
    
    # Simulate /agents
    print("\n--- /agents ---")
    await gateway.cmd_agents(mock_update, None)
    
    # Simulate plain message
    print("\n--- Plain message ---")
    mock_update.message.text = "What's the status?"
    await gateway.handle_message(mock_update, None)
    
    print(f"\n✅ All commands executed successfully!")
    print(f"Kernel status: {gateway.kernel.status()}")

if __name__ == "__main__":
    asyncio.run(test_gateway())

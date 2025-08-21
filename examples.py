from main import EPaper
import utime

def draw_text_example():
    """Simple text drawing example"""
    epd = EPaper()
    epd.init()
    
    # Clear display
    epd.clear_frame_memory(0xFF)
    
    # Display frame
    epd.display_frame()
    
    epd.sleep()
    epd.module_exit()

def draw_pattern_example():
    """Draw a simple pattern on the display"""
    epd = EPaper()
    epd.init()
    
    # Create a checkerboard pattern
    epd.set_memory_area(0, 0, epd.width-1, epd.height-1)
    epd.set_memory_pointer(0, 0)
    epd.send_command(0x24)  # WRITE_RAM
    
    for y in range(epd.height):
        for x in range(0, epd.width, 8):
            if (x // 8 + y) % 2 == 0:
                epd.send_data(0x00)  # Black
            else:
                epd.send_data(0xFF)  # White
    
    epd.display_frame()
    epd.sleep()
    epd.module_exit()

def blink_display():
    """Blink the display between black and white"""
    epd = EPaper()
    epd.init()
    
    for i in range(3):
        # Black
        epd.clear_frame_memory(0x00)
        epd.display_frame()
        utime.sleep(1)
        
        # White
        epd.clear_frame_memory(0xFF)
        epd.display_frame()
        utime.sleep(1)
    
    epd.sleep()
    epd.module_exit()

def test_display():
    """Test basic display functionality"""
    print("Testing E-Paper Display...")
    
    try:
        draw_text_example()
        print("✓ Text example completed")
        
        utime.sleep(2)
        
        draw_pattern_example()
        print("✓ Pattern example completed")
        
        utime.sleep(2)
        
        blink_display()
        print("✓ Blink test completed")
        
        print("All tests passed!")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_display()
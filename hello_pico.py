from main import EPaper
import utime

def hello_pico_sample():
    """Display 'Hello Pico' text at top-left of the e-paper display"""
    print("Starting Hello Pico sample...")
    
    # Initialize e-paper display
    epd = EPaper()
    epd.init()
    
    # Clear display to white
    print("Clearing display...")
    epd.clear_frame_memory(0xFF)
    epd.display_frame()
    
    # Wait a moment
    utime.sleep(2)
    
    # Draw "Hello Pico" text at position (0, 0) - top left
    print("Drawing 'Hello Pico' text...")
    epd.draw_text(0, 0, "Hello Pico", size=2)
    
    # Update display
    epd.display_frame()
    
    print("Text displayed successfully!")
    print("Display will remain active. Run sleep mode when done.")
    
    # Note: Not calling sleep() here so text remains visible
    # User can call epd.sleep() and epd.module_exit() manually when done

def hello_pico_with_sleep():
    """Display 'Hello Pico' and then enter sleep mode after 5 seconds"""
    print("Starting Hello Pico sample with auto-sleep...")
    
    # Initialize e-paper display
    epd = EPaper()
    epd.init()
    
    # Clear display to white
    print("Clearing display...")
    epd.clear_frame_memory(0xFF)
    epd.display_frame()
    
    # Wait a moment
    utime.sleep(1)
    
    # Draw "Hello Pico" text at position (5, 5) - slightly offset from top-left
    print("Drawing 'Hello Pico' text...")
    epd.draw_text(5, 5, "Hello Pico", size=2)
    
    # Update display
    epd.display_frame()
    
    print("Text displayed! Waiting 5 seconds before sleep mode...")
    utime.sleep(5)
    
    # Enter sleep mode
    print("Entering sleep mode...")
    epd.sleep()
    epd.module_exit()
    
    print("Sample completed!")

if __name__ == "__main__":
    # Run the basic sample (text stays visible)
    hello_pico_sample()
    
    # Uncomment the line below to run the auto-sleep version instead
    # hello_pico_with_sleep()
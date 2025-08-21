import network
import ntptime
import utime
from machine import RTC
from main import EPaper

class StylishClock:
    def __init__(self, ssid, password, timezone_offset=9):
        self.ssid = ssid
        self.password = password
        self.timezone_offset = timezone_offset  # JST = UTC+9
        self.epd = EPaper()
        self.rtc = RTC()
        self.wifi_connected = False
        
    def connect_wifi(self):
        """Connect to WiFi network"""
        print("Connecting to WiFi...")
        wlan = network.WLAN(network.STA_IF)
        wlan.active(True)
        
        if not wlan.isconnected():
            wlan.connect(self.ssid, self.password)
            timeout = 10
            while not wlan.isconnected() and timeout > 0:
                print(".", end="")
                utime.sleep(1)
                timeout -= 1
            
        if wlan.isconnected():
            print(f"\nWiFi connected: {wlan.ifconfig()[0]}")
            self.wifi_connected = True
            return True
        else:
            print("\nWiFi connection failed!")
            self.wifi_connected = False
            return False
    
    def sync_time(self):
        """Synchronize time with NTP server"""
        if not self.wifi_connected:
            print("WiFi not connected. Cannot sync time.")
            return False
            
        try:
            print("Synchronizing time with NTP server...")
            ntptime.settime()
            
            # Adjust for timezone
            current_time = utime.localtime()
            adjusted_time = utime.mktime(current_time) + (self.timezone_offset * 3600)
            adjusted_localtime = utime.localtime(adjusted_time)
            
            # Set RTC
            self.rtc.datetime((
                adjusted_localtime[0],  # year
                adjusted_localtime[1],  # month
                adjusted_localtime[2],  # day
                adjusted_localtime[6],  # weekday
                adjusted_localtime[3],  # hour
                adjusted_localtime[4],  # minute
                adjusted_localtime[5],  # second
                0  # subsecond
            ))
            
            print("Time synchronized successfully!")
            return True
            
        except Exception as e:
            print(f"NTP sync failed: {e}")
            return False
    
    def draw_large_digit(self, x, y, digit, size=3):
        """Draw large digit with custom 7-segment style"""
        # 7-segment patterns for digits 0-9
        patterns = {
            '0': [0x3E, 0x51, 0x49, 0x45, 0x3E],
            '1': [0x00, 0x42, 0x7F, 0x40, 0x00],
            '2': [0x42, 0x61, 0x51, 0x49, 0x46],
            '3': [0x21, 0x41, 0x45, 0x4B, 0x31],
            '4': [0x18, 0x14, 0x12, 0x7F, 0x10],
            '5': [0x27, 0x45, 0x45, 0x45, 0x39],
            '6': [0x3C, 0x4A, 0x49, 0x49, 0x30],
            '7': [0x01, 0x71, 0x09, 0x05, 0x03],
            '8': [0x36, 0x49, 0x49, 0x49, 0x36],
            '9': [0x06, 0x49, 0x49, 0x29, 0x1E],
            ':': [0x00, 0x36, 0x36, 0x00, 0x00]
        }
        
        if digit not in patterns:
            return x + 8 * size
            
        pattern = patterns[digit]
        
        for col in range(5):
            col_data = pattern[col]
            for row in range(8):
                if col_data & (1 << row):
                    # Draw enlarged pixel block
                    for px in range(size):
                        for py in range(size):
                            self.epd.draw_pixel(x + col * size + px, y + row * size + py, 0)
        
        return x + 8 * size
    
    def draw_box(self, x, y, width, height, thickness=1):
        """Draw a rectangular box"""
        # Top and bottom lines
        for i in range(width):
            for t in range(thickness):
                self.epd.draw_pixel(x + i, y + t, 0)
                self.epd.draw_pixel(x + i, y + height - 1 - t, 0)
        
        # Left and right lines
        for i in range(height):
            for t in range(thickness):
                self.epd.draw_pixel(x + t, y + i, 0)
                self.epd.draw_pixel(x + width - 1 - t, y + i, 0)
    
    def draw_line(self, x1, y1, x2, y2):
        """Draw a simple line"""
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        x, y = x1, y1
        x_inc = 1 if x1 < x2 else -1
        y_inc = 1 if y1 < y2 else -1
        error = dx - dy
        
        self.epd.draw_pixel(x, y, 0)
        
        while x != x2 or y != y2:
            if error > 0:
                x += x_inc
                error -= dy
            else:
                y += y_inc
                error += dx
            self.epd.draw_pixel(x, y, 0)
    
    def get_weekday_name(self, weekday):
        """Get weekday name from number"""
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        return days[weekday]
    
    def display_stylish_clock(self):
        """Display a stylish clock on e-paper"""
        # Get current time
        current_time = self.rtc.datetime()
        year, month, day, weekday, hour, minute, second, _ = current_time
        
        # Clear display
        self.epd.clear_frame_memory(0xFF)
        
        # Format time string
        time_str = f"{hour:02d}:{minute:02d}:{second:02d}"
        date_str = f"{year}/{month:02d}/{day:02d}"
        weekday_str = self.get_weekday_name(weekday)
        
        # Draw main time (large)
        x_start = 20
        y_time = 30
        current_x = x_start
        
        for char in time_str:
            current_x = self.draw_large_digit(current_x, y_time, char, size=3)
            current_x += 5  # spacing between digits
        
        # Draw decorative box around time
        self.draw_box(15, 25, 220, 35, thickness=2)
        
        # Draw date (smaller)
        self.epd.draw_text(30, 75, date_str, size=2)
        
        # Draw weekday
        self.epd.draw_text(30, 95, weekday_str, size=1)
        
        # Draw decorative elements
        # Corner decorations
        self.draw_line(5, 5, 15, 5)
        self.draw_line(5, 5, 5, 15)
        self.draw_line(235, 5, 245, 5)
        self.draw_line(245, 5, 245, 15)
        self.draw_line(5, 107, 15, 107)
        self.draw_line(5, 107, 5, 117)
        self.draw_line(235, 107, 245, 107)
        self.draw_line(245, 107, 245, 117)
        
        # Status indicator
        status_text = "NTP" if self.wifi_connected else "RTC"
        self.epd.draw_text(200, 95, status_text, size=1)
        
        # Update display
        self.epd.display_frame()
        
        print(f"Clock updated: {time_str} {date_str} ({weekday_str})")
    
    def run_clock(self, update_interval=60):
        """Run the clock with periodic updates"""
        print("Initializing Stylish E-Paper Clock...")
        
        # Initialize display
        self.epd.init()
        
        # Connect to WiFi and sync time
        if self.connect_wifi():
            self.sync_time()
        
        print("Starting clock display...")
        
        try:
            while True:
                self.display_stylish_clock()
                
                # Wait for next update
                utime.sleep(update_interval)
                
                # Re-sync time every hour
                if self.rtc.datetime()[4] == 0 and self.rtc.datetime()[5] == 0:  # top of hour
                    if self.wifi_connected:
                        self.sync_time()
                        
        except KeyboardInterrupt:
            print("\nClock stopped by user")
            self.epd.sleep()
            self.epd.module_exit()

# Example usage
def demo_clock():
    """Demo function - replace with your WiFi credentials"""
    WIFI_SSID = "YOUR_WIFI_SSID"
    WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
    
    clock = StylishClock(WIFI_SSID, WIFI_PASSWORD, timezone_offset=9)  # JST
    clock.run_clock(update_interval=30)  # Update every 30 seconds

if __name__ == "__main__":
    print("Stylish NTP Clock")
    print("Edit WIFI_SSID and WIFI_PASSWORD before running!")
    # demo_clock()  # Uncomment after setting WiFi credentials
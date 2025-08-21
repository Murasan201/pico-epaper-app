import machine
import utime
from machine import Pin, SPI

class EPaper:
    def __init__(self, spi_id=0, cs_pin=17, dc_pin=20, rst_pin=21, busy_pin=16):
        self.cs = Pin(cs_pin, Pin.OUT)
        self.dc = Pin(dc_pin, Pin.OUT)
        self.rst = Pin(rst_pin, Pin.OUT)
        self.busy = Pin(busy_pin, Pin.IN)
        
        self.spi = SPI(spi_id, baudrate=4000000, polarity=0, phase=0,
                      sck=Pin(18), mosi=Pin(19), miso=Pin(16))
        
        self.width = 250
        self.height = 122
        
    def digital_write(self, pin, value):
        pin.value(value)
        
    def digital_read(self, pin):
        return pin.value()
        
    def delay_ms(self, ms):
        utime.sleep_ms(ms)
        
    def spi_writebyte(self, data):
        self.spi.write(bytearray([data]))
        
    def module_exit(self):
        self.digital_write(self.rst, 0)

    def reset(self):
        self.digital_write(self.rst, 1)
        self.delay_ms(200)
        self.digital_write(self.rst, 0)
        self.delay_ms(2)
        self.digital_write(self.rst, 1)
        self.delay_ms(200)
        
    def send_command(self, command):
        self.digital_write(self.dc, 0)
        self.digital_write(self.cs, 0)
        self.spi_writebyte(command)
        self.digital_write(self.cs, 1)
        
    def send_data(self, data):
        self.digital_write(self.dc, 1)
        self.digital_write(self.cs, 0)
        self.spi_writebyte(data)
        self.digital_write(self.cs, 1)
        
    def wait_until_idle(self):
        while self.digital_read(self.busy) == 1:
            self.delay_ms(100)
            
    def init(self):
        self.reset()
        
        self.send_command(0x12)  # SWRESET
        self.wait_until_idle()
        
        self.send_command(0x01)  # Driver output control
        self.send_data(0x79)
        self.send_data(0x00)
        self.send_data(0x00)
        
        self.send_command(0x0C)  # Booster Soft Start Control
        self.send_data(0xD7)
        self.send_data(0xD6)
        self.send_data(0x9D)
        
        self.send_command(0x2C)  # Write VCOM register
        self.send_data(0xA8)
        
        self.send_command(0x3A)  # Set dummy line period
        self.send_data(0x1A)
        
        self.send_command(0x3B)  # Set gate time
        self.send_data(0x08)
        
        self.send_command(0x11)  # Data entry mode
        self.send_data(0x03)
        
        self.set_memory_area(0, 0, self.width-1, self.height-1)
        self.set_memory_pointer(0, 0)
        self.wait_until_idle()
        
    def set_memory_area(self, x_start, y_start, x_end, y_end):
        self.send_command(0x44)  # SET_RAM_X_ADDRESS_START_END_POSITION
        self.send_data((x_start >> 3) & 0xFF)
        self.send_data((x_end >> 3) & 0xFF)
        
        self.send_command(0x45)  # SET_RAM_Y_ADDRESS_START_END_POSITION
        self.send_data(y_start & 0xFF)
        self.send_data((y_start >> 8) & 0xFF)
        self.send_data(y_end & 0xFF)
        self.send_data((y_end >> 8) & 0xFF)
        
    def set_memory_pointer(self, x, y):
        self.send_command(0x4E)  # SET_RAM_X_ADDRESS_COUNTER
        self.send_data((x >> 3) & 0xFF)
        
        self.send_command(0x4F)  # SET_RAM_Y_ADDRESS_COUNTER
        self.send_data(y & 0xFF)
        self.send_data((y >> 8) & 0xFF)
        self.wait_until_idle()
        
    def clear_frame_memory(self, color):
        self.set_memory_area(0, 0, self.width-1, self.height-1)
        self.set_memory_pointer(0, 0)
        self.send_command(0x24)  # WRITE_RAM
        
        for i in range(0, self.width * self.height // 8):
            self.send_data(color)
            
    def display_frame(self):
        self.send_command(0x22)  # DISPLAY_UPDATE_CONTROL_2
        self.send_data(0xC4)
        self.send_command(0x20)  # MASTER_ACTIVATION
        self.wait_until_idle()
        
    def sleep(self):
        self.send_command(0x10)  # DEEP_SLEEP_MODE
        self.send_data(0x01)
        
    def draw_pixel(self, x, y, color):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return
        
        byte_index = (x + y * self.width) // 8
        bit_index = x % 8
        
        self.set_memory_pointer(x, y)
        self.send_command(0x24)  # WRITE_RAM
        
        if color == 0:  # Black
            self.send_data(0x00)
        else:  # White
            self.send_data(0xFF)
    
    def draw_char(self, x, y, char, size=1):
        # Simple 5x8 font for basic characters
        font_data = {
            'H': [0x7F, 0x08, 0x08, 0x08, 0x7F],
            'e': [0x38, 0x54, 0x54, 0x54, 0x18],
            'l': [0x00, 0x41, 0x7F, 0x40, 0x00],
            'o': [0x38, 0x44, 0x44, 0x44, 0x38],
            ' ': [0x00, 0x00, 0x00, 0x00, 0x00],
            'P': [0x7F, 0x09, 0x09, 0x09, 0x06],
            'i': [0x00, 0x44, 0x7D, 0x40, 0x00],
            'c': [0x38, 0x44, 0x44, 0x44, 0x20]
        }
        
        if char not in font_data:
            return x + 6 * size
            
        char_pattern = font_data[char]
        
        for col in range(5):
            pattern = char_pattern[col]
            for row in range(8):
                if pattern & (1 << row):
                    for px in range(size):
                        for py in range(size):
                            self.draw_pixel(x + col * size + px, y + row * size + py, 0)
        
        return x + 6 * size
    
    def draw_text(self, x, y, text, size=1):
        current_x = x
        for char in text:
            current_x = self.draw_char(current_x, y, char, size)
        return current_x

def main():
    epd = EPaper()
    
    print("E-Paper Display Initializing...")
    epd.init()
    
    print("Clearing display...")
    epd.clear_frame_memory(0xFF)  # Clear to white
    epd.display_frame()
    
    print("Display cleared. Entering sleep mode...")
    epd.sleep()
    epd.module_exit()
    
    print("Done!")

if __name__ == "__main__":
    main()
# Raspberry Pi Pico E-Paper Display

A MicroPython library for controlling e-paper displays with the Raspberry Pi Pico.

## Hardware Setup

### Connections
Connect your e-paper display to the Raspberry Pi Pico:

- VCC → 3.3V
- GND → GND
- DIN → GPIO 19 (SPI MOSI)
- CLK → GPIO 18 (SPI SCK)
- CS → GPIO 17
- DC → GPIO 20
- RST → GPIO 21
- BUSY → GPIO 16

## Usage

### Basic Usage
```python
from main import EPaper

# Initialize display
epd = EPaper()
epd.init()

# Clear display to white
epd.clear_frame_memory(0xFF)
epd.display_frame()

# Clean up
epd.sleep()
epd.module_exit()
```

### Run Examples
```python
# Run all test examples
exec(open('examples.py').read())
```

## Files

- `main.py` - Core EPaper class with display control functions
- `examples.py` - Example usage patterns and test functions

## Display Specifications

- Resolution: 200x200 pixels
- Colors: Black and White
- Interface: SPI
- Refresh time: ~2 seconds

## Notes

- Always call `sleep()` and `module_exit()` when done to preserve display
- E-paper displays have slow refresh rates - avoid frequent updates
- Display retains image even when powered off
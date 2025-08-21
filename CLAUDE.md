# CLAUDE.md - Project Rules and Guidelines

## Project Overview
Raspberry Pi Pico E-Paper Display Project - MicroPython library for controlling e-paper displays

## Development Environment

### Programming Language
- MicroPython

### Development Tools
- Thonny IDE

## Hardware Specifications

### CPU Boards
- Raspberry Pi Pico W
- Raspberry Pi Pico2 W

### Display
- WaveShare Raspberry Pi Pico用 2.13インチ e-Paper ディスプレイ（白黒）
- Resolution: 250×122 pixels
- Colors: Black and White
- Official Documentation: https://www.waveshare.com/wiki/Pico-ePaper-2.13

## Development Rules

### Code Style
- Use MicroPython compatible syntax
- Follow PEP 8 naming conventions
- Keep functions focused and well-documented
- Use clear variable names

### Hardware Configuration
- Default SPI pins: SCK=18, MOSI=19, MISO=16
- Default control pins: CS=17, DC=20, RST=21, BUSY=16
- Display resolution: 250×122 pixels (WaveShare 2.13 inch)

### File Structure
- `main.py` - Core EPaper class
- `examples.py` - Example usage and tests
- `README.md` - User documentation
- `CLAUDE.md` - Development rules (this file)

### Testing
- Always test on actual hardware when possible
- Include basic functionality tests in examples.py
- Verify SPI communication works before display operations

### Best Practices
- Always call `sleep()` and `module_exit()` after display operations
- Handle display refresh timing properly (2+ second delays)
- Include error handling for hardware communication
- Document pin configurations clearly

## Commands to Run
- No specific build commands (MicroPython project)
- Transfer files to Pico using Thonny IDE
- Run examples: `exec(open('examples.py').read())`
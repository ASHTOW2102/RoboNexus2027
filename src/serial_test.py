import serial

esp32 = serial.Serial("COM8",  baudrate = 115200, timeout = 0)
if esp32:
  print("esp32 connected")
buffer = b""  #sequence of bytes

while True:
  buffer+= esp32.read(esp32.in_waiting) #Read waiting bytes

  while b"\n" in buffer: #Read until buffer is empty
    line, buffer = buffer.split(b"\n", 1)
    try:
      lf, rf, bl, br = map(float, line.decode().strip().split(","))  
      print(lf, rf, bl, br)
    except (ValueError, UnicodeError) as e:
          print("Error ", e)
          pass
    



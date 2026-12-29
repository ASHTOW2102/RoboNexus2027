// Program that outputs controller commands via PS4 controller over bluetooth to serial monitor
#include <Bluepad32.h>
int speed = 0;
int strafe = 0;
int turn = 0;
// const float MAX_MOTOR_COMMAND = 1536.0; // 512*3

ControllerPtr myControllers[BP32_MAX_GAMEPADS];

// Controller connected
void onConnectedController(ControllerPtr ctl) {
    for (int i = 0; i < BP32_MAX_GAMEPADS; i++) {
        if (myControllers[i] == nullptr) {
            myControllers[i] = ctl;
            Serial.println("Controller connected");
            break;
        }
    }
}

// Controller disconnected
void onDisconnectedController(ControllerPtr ctl) {
    for (int i = 0; i < BP32_MAX_GAMEPADS; i++) {
        if (myControllers[i] == ctl) {
            myControllers[i] = nullptr;
            Serial.println("Controller disconnected");
            break;
        }
    }
}

// Process controller inputs
void processGamepad(ControllerPtr ctl) {
    // Left joystick
    strafe =  abs(ctl->axisX()) > 50 ? ctl->axisX() : 0; 
    // Serial.print("Strafe is: ");
    // Serial.println(strafe);
    

    speed = abs(ctl->axisY()) > 50 ? -ctl->axisY() : 0;
    // Serial.print("Speed is: ");
    // Serial.println(speed);

    // Right joystick
    turn = abs(ctl->axisRX()) > 50 ? ctl->axisRX() : 0; 
    // Serial.print("Turn is: ");
    // Serial.println(turn);
}

// Process connected controllers
void processControllers() {
    for (auto ctl : myControllers) {
        if (ctl && ctl->isConnected() && ctl->hasData()) {
            if (ctl->isGamepad()) {
                processGamepad(ctl);
            }
        }
    }
}

void calculate_motor_commands(){
    // float left_front = speed - strafe - turn;
    // float right_front = speed + strafe + turn;
    // float left_back = speed - strafe + turn;
    // float right_back = speed + strafe - turn;

    float left_front = speed + strafe + turn;
    float right_front = speed - strafe - turn;
    float left_back = speed - strafe + turn;
    float right_back = speed + strafe - turn;

    float max_command = max(max(abs(left_front), abs(right_front)), max(abs(left_back), abs(right_back)));

    // Normalise
    left_front/= max_command;
    right_front/= max_command;
    left_back/= max_command;
    right_back/= max_command;

    // Serial.println("######### Motor commands are############");
    printf("%f, %f, %f, %f \n", left_front, right_front, left_back, right_back);
}

void setup() {
    Serial.begin(115200);

    BP32.setup(&onConnectedController,
               &onDisconnectedController);
    BP32.enableVirtualDevice(false);

    Serial.println("Waiting for PS4 controller...");
}

void loop() {
    if (BP32.update()) {
        processControllers();
    }
    calculate_motor_commands();


    delay(200);  // Change delay to increase or decrease read rate
}
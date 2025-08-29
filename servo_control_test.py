import can
from can_utils import init_can, shutdown_can, unpack_can_upload
import time
import math
import struct
import numpy as np

# User settings
CHANNEL = "can0"
MOTOR_ID = []
EXT_ID = []
BAUD_RATE = 1000000
CMD_RATE = 500          # Command send rate (Hz)
DURATION = 3            # Duration of command send (s), match with data sampling rate
V_DES = []              # Desired velocities (rad/s)
P_DES = []              # Desired positions (rad)
A_DES = []              # Desired accelerations (rad/s^2) - MAX ACCEL
KD = 0.5
KP = 0

# Motor constant ranges for AK60-6
P_MIN, P_MAX = -12.56, 12.56
V_MIN, V_MAX = -60.0, 60.0
T_MIN, T_MAX = -12.0, 12.0
KP_MIN, KP_MAX = 0.0, 500.0
KD_MIN, KD_MAX = 0.0, 5.0

def _erpm_from_rad_s(rad_s: float, pole_pairs: int, gear_ratio: float = 1.0) -> float: # CHECK GEAR RATIO
    mech_rpm = (rad_s * 60.0) / (2.0 * math.pi)
    motor_rpm = mech_rpm * gear_ratio
    return motor_rpm * float(pole_pairs) # ERPM

def _erpmps2_from_rads2(rads2: float, pole_pairs:int, gear_ratio: float = 1.0) -> float:
    mech_rpmps2 = (rads2 * 60.0) / (2.0 * math.pi)
    motor_rpmps2 = mech_rpmps2 * gear_ratio
    return motor_rpmps2 * float(pole_pairs) # ERPM/s^2

def pack_servo_payload(pos_rad: float, vel_rad_s: float, acc_rad_s2: float, pole_pairs: int, gear_ratio: float = 1.0) -> bytes:
    """
    Servo Payload (8 Bytes) pg. 37
    [0] P_25:32
    [1] P_17:24
    [2] P_9:16
    [3] P_1:8
    [4] V_hi8
    [5] V_lo8
    [6] A_hi8
    [7] A_lo8
    """
    # Position: rad -> deg -> int32 (deg * 1e4), clamp to +/- 360000000
    pos_deg = pos_rad * (180.0 / math.pi)
    pos_i32 = int(round(pos_deg * 10000.0))
    pos_i32 = max(min(pos_i32, 360000000), -360000000)

    # Velocity: rad/s -> ERPM -> int16 (ERPM/10), clamp to +/- 32768
    erpm = _erpm_from_rad_s(vel_rad_s, pole_pairs, gear_ratio)
    vel_i16 = int(round(erpm / 10.0))
    vel_i16 = max(min(vel_i16, 32767), 32768)

    # Acceleration: rad/s^2 -> ERPM/s^2 -> int16 (ERPM/s^2 / 10), clamp to 0..32767
    erpmps2 = _erpmps2_from_rads2(acc_rad_s2, pole_pairs, gear_ratio)
    acc_i16 = int(round(erpmps2 / 10.0))
    acc_i16 = max(min(acc_i16, 32767), 0)

    data = bytearray(8)
    data[0] = (pos_i32 >> 24) & 0xFF
    data[1] = (pos_i32 >> 16) & 0xFF
    data[2] = (pos_i32 >> 8) & 0xFF
    data[3] = pos_i32 & 0xFF
    data[4] = (vel_i16 >> 8) & 0xFF
    data[5] = vel_i16 & 0xFF
    data[6] = (acc_i16 >> 8) & 0xFF
    data[7] = acc_i16 & 0xFF
    return bytes(data)

def main():
    # EXTENDED FRAME ID FOR CAN LINE
    init_can(CHANNEL, BAUD_RATE)

    # Open SocketCAN bus
    bus = can.interface.Bus(bustype="socketcan", channel=CHANNEL)

    for motor in MOTOR_ID:
        ext_id = (8 << 8) | (motor & 0xFF)
        EXT_ID.append(ext_id)

    for idx in range(EXT_ID):

    try:
    except:
        shutdown_can(CHANNEL)
    
if __name__ == "__main__":
    print(pack_servo_payload())
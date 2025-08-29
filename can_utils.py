import os
import struct
import math

def init_can(channel, baud_rate):
    # sudo ip link set can0 down
    # sudo ip link set can0 type can bitrate 1000000 sample-point 0.875 restart-ms 100 SAMPLE POINT AND RESTART-MS??
    # sudo ip link set can0 up
    return

def shutdown_can(channel):
    # sudo ip link set can0 down
    return

def unpack_can_upload(payload: bytes, pole_pairs: int, gear_ratio: float = 1.0):
    """
    CAN Upload Protocol pg. 42
    [0] P_hi8
    [1] P_lo8
    [2] V_hi8
    [3] V_lo8
    [4] C_hi8       Current
    [5] C_lo8       
    [6] T_8         Temperature
    [7] E_8         Error Code
    """

    if len(payload) != 8:
        return None
    
    pos_i16 = struct.unpack(">h", payload[0:2])[0]
    vel_i16 = struct.unpack(">h", payload[2:4])[0]
    cur_i16 = struct.unpack(">h", payload[4:6])[0]
    temp = struct.unpack("b", payload[6:7])[0]
    err = payload[7]

    pos_deg = pos_i16 * 0.1
    pos_rad = pos_deg * (math.pi / 180.0)

    vel_erpm = float(vel_i16) * 10.0
    # ERPM -> mech rad/s; divide by pole_pairs, then by gear ratio to get output shaft speed if desired
    mech_rpm = vel_erpm / float(pole_pairs)
    vel_rad_s = (mech_rpm * 2.0 * math.pi / 60.0) / gear_ratio

    current_A = cur_i16 * 0.01

    return {
        "pos_deg": pos_deg,
        "pos_rad": pos_rad,
        "vel_erpm": vel_erpm,
        "vel_rad_s": vel_rad_s,
        "current_A": current_A,
        "temp_C": temp,
        "error": err
    }

# ip -details -statistics link show can0
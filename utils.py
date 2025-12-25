import json
import math
import os
import subprocess


def get_disk_info(disk):
    """
        Get disk information like vendor or partition table
        :param str disk: disk name
        :return: dict with disk information
        :rtype: dict
    """
    path = f"/dev/{disk}"
    try:
        output = subprocess.check_output(
            ["udevadm", "info", "--query=all", "--name", path],
            text=True
        )
    except subprocess.CalledProcessError:
        return {}

    info = {}
    for line in output.splitlines():
        line = line.strip()
        if line.startswith("E: "):
            key_value = line[3:].split("=", 1)
            if len(key_value) == 2:
                key, value = key_value
                info[key] = value
    return info

def get_disks():
    """
        Get disks information and partitions
        :return: list with disks
        :rtype: list
    """
    disks = []
    for entry in os.listdir("/sys/block"):
        path = f"/sys/block/{entry}"
        if os.path.exists(path):
            disk_info = get_disk_info(entry)
            if 'virtual' not in disk_info.get('DEVPATH'):
                partitions = get_all_partitions(entry)
                print('partitions', partitions)
                children = partitions["blockdevices"][0].get("children", [])
                # додаємо info до кожного розділу
                for part in children:
                    # part['info'] = get_disk_info(part['name'])
                    part['used_data'] = get_used(part['mountpoint'])
                disks.append({
                    'name': entry,
                    'info': disk_info,
                    'type': get_drive_type(entry),
                    'size': partitions["blockdevices"][0].get("size"),
                    'partitions': partitions["blockdevices"][0].get("children", [])
                })
    return disks

def get_all_partitions(disk_name):
    """
        Get partisions by disk name
        :param str disk_name: disk name
        :return: dict with disk information
        :rtype: dict
    """
    out = subprocess.check_output(["lsblk", "-J", "-b", "-o", "NAME,TYPE,SIZE,MOUNTPOINT,FSTYPE", f"/dev/{disk_name}"])
    return json.loads(out)

def get_used(mountpoint):
    """
        Get used partition space
        :param str mountpoint:
        :return: dict with used space
        :rtype: dict
    """
    if not mountpoint:
        return {
            "total": 0,
            "used": 0,
            "free": 0,
            "used_ratio": 0
        }
    try:
        stat = os.statvfs(mountpoint)
    except FileNotFoundError:
        return {
            "total": 0,
            "used": 0,
            "free": 0,
            "used_ratio": 0
        }
    total = stat.f_blocks * stat.f_frsize
    free = stat.f_bavail * stat.f_frsize
    used = total - free
    return {
        "total": total,
        "used": used,
        "free": free,
        "used_ratio": used / total
    }

def get_drive_type(disk_name):
    """
        Get disk type by disk name
        :param str disk_name: disk name
        :return: disk type name
        :rtype: str
    """
    base_path = f"/sys/block/{disk_name}"
    rotational_path = f"{base_path}/queue/rotational"
    device_path = os.path.realpath(f"{base_path}/device")

    drive_type = None

    # SSD чи HDD
    if os.path.exists(rotational_path):
        with open(rotational_path) as f:
            rotational = f.read().strip()
            if rotational == "0":
                drive_type = "SSD"
            elif rotational == "1":
                drive_type = "HDD"

    # USB чи ні
    if "usb" in device_path.lower():
        # if drive_type is None:
        drive_type = "USB"
        # else:
        #     drive_type = f"USB {drive_type}"

    return drive_type or "Unknown"


def human_size(size_bytes):
    """
        From bytes to human
        :param float size_bytes: bytes
        :return: human size
        :rtype: str
    """
    if size_bytes == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    size = float(size_bytes)

    while size >= 1000 and i < len(units) - 1:
        size /= 1000
        i += 1

    return f"{size:.2f} {units[i]}"

def hex_to_rgb_coeff(hex_color):
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return (r/255, g/255, b/255)

def rounded_rect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi/2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi/2)
    ctx.arc(x + r, y + h - r, r, math.pi/2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3*math.pi/2)
    ctx.close_path()
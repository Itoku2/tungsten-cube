import os
import sys
import time
import math
import subprocess

MUSIC_SOURCE = "/home/itoku/Downloads/music.mod" 

def rotate_x(x, y, z, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x, y * cos_a - z * sin_a, y * sin_a + z * cos_a

def rotate_y(x, y, z, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x * cos_a + z * sin_a, y, -x * sin_a + z * cos_a

def rotate_z(x, y, z, angle):
    rad = math.radians(angle)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    return x * cos_a - y * sin_a, x * sin_a + y * cos_a, z

def calculate_surface(cube_x, cube_y, cube_z, nx, ny, nz, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer, is_edge=False):
    x, y, z = rotate_x(cube_x, cube_y, cube_z, angle_x)
    x, y, z = rotate_y(x, y, z, angle_y)
    x, y, z = rotate_z(x, y, z, angle_z)

    nx_r, ny_r, nz_r = rotate_x(nx, ny, nz, angle_x)
    nx_r, ny_r, nz_r = rotate_y(nx_r, ny_r, nz_r, angle_y)
    nx_r, ny_r, nz_r = rotate_z(nx_r, ny_r, nz_r, angle_z)

    distance = 3.6
    oo_z = 1.0 / (z + distance)

    scale_x = min(columns, rows * 2) * 0.62
    scale_y = scale_x * 0.5
    screen_x = int(columns / 2 + x * scale_x * oo_z)
    screen_y = int(rows / 2 + y * scale_y * oo_z)

    luminance = (nx_r * 0.4 + ny_r * 0.4 - nz_r * 0.8)

    if 0 <= screen_x < columns and 0 <= screen_y < rows:
        if oo_z > z_buffer[screen_y][screen_x]:
            z_buffer[screen_y][screen_x] = oo_z
            
            if is_edge:
                buffer[screen_y][screen_x] = "\033[38;5;231m#\033[0m"
                return

            ansi_shades = [234, 236, 238, 240, 242, 244, 246, 248, 250, 252, 254]
            ascii_chars = ".,-~:;=!*$@"
            
            if luminance > 0:
                idx = int(luminance * (len(ascii_chars) - 1))
                idx = max(0, min(idx, len(ascii_chars) - 1))
                char = ascii_chars[idx]
                color = ansi_shades[min(idx, len(ansi_shades)-1)]
                buffer[screen_y][screen_x] = f"\033[38;5;{color}m{char}\033[0m"
            else:
                buffer[screen_y][screen_x] = "\033[38;5;233m.\033[0m"

def main():
    angle_x = angle_y = angle_z = 0
    spacing = 0.05
    cube_width = 1.0
    music_process = None

    try:
        music_process = subprocess.Popen(
            ["mpv", "--no-video", "--loop", MUSIC_SOURCE],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

    sys.stdout.write("\033[?25l\033[2J")
    sys.stdout.flush()

    try:
        while True:
            try:
                columns, rows = os.get_terminal_size()
            except OSError:
                columns, rows = 80, 24

            if columns < 10 or rows < 10:
                time.sleep(0.1)
                continue

            buffer = [[" " for _ in range(columns)] for _ in range(rows)]
            z_buffer = [[0.0 for _ in range(columns)] for _ in range(rows)]

            v = -cube_width
            while v <= cube_width:
                w = -cube_width
                while w <= cube_width:
                    calculate_surface(v, w, cube_width, 0, 0, 1, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer)
                    calculate_surface(v, w, -cube_width, 0, 0, -1, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer)
                    calculate_surface(v, cube_width, w, 0, 1, 0, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer)
                    calculate_surface(v, -cube_width, w, 0, -1, 0, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer)
                    calculate_surface(cube_width, v, w, 1, 0, 0, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer)
                    calculate_surface(-cube_width, v, w, -1, 0, 0, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer)
                    w += spacing
                v += spacing

            e = -cube_width
            while e <= cube_width:
                for s in [-cube_width, cube_width]:
                    calculate_surface(e, s, s, 0, 0, 1, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer, is_edge=True)
                    calculate_surface(s, e, s, 0, 1, 0, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer, is_edge=True)
                    calculate_surface(s, s, e, 1, 0, 0, angle_x, angle_y, angle_z, columns, rows, buffer, z_buffer, is_edge=True)
                e += 0.03

            info_text = f" [TUNGSTEN CUBE v1.0] "
            
            if rows > 2 and columns > len(info_text):
                for idx, char in enumerate(info_text):
                    buffer[rows - 2][columns - len(info_text) - 2 + idx] = f"\033[1;30;47m{char}\033[0m"

            output = "\033[H" + "\n".join("".join(row) for row in buffer)
            sys.stdout.write(output)
            sys.stdout.flush()

            angle_x += 1.2
            angle_y += 1.8
            angle_z += 0.5
            
            time.sleep(0.03)

    except KeyboardInterrupt:
        if music_process:
            music_process.terminate()
            music_process.wait()

        sys.stdout.write("\033[?25h\033[2J\033[H")
        print("\033[1;33mTungsten Cube closed\033[0m\n")
        sys.stdout.flush()

if __name__ == "__main__":
    main()

from collections import deque
import json
import math
def check_overlap(
    x,
    y,
    width,
    height,
    hex_x,
    hex_y,
    radius,
    half_height,
    sqrt3,
    corner_x,
    corner_y,
    stage_error=0.0,  
):
    # Expand the rectangle by stage_error 
    x = x - stage_error
    y = y - stage_error
    width = width + (2 * stage_error)
    height = height + (2 * stage_error)
    right = x + width
    top = y + height
    # Outer bound check
    if (
        hex_x + radius < x
        or hex_x - radius > right
        or hex_y + half_height < y
        or hex_y - half_height > top
    ):
        return False
    # Hexagon center inside expanded rectangle
    if x <= hex_x <= right and y <= hex_y <= top:
        return True
    # Expanded rectangle corners and edge midpoints inside hexagon
    points = (
        (x, y),
        (right, y),
        (x, top),
        (right, top),
        (x + width * 0.5, y),
        (x + width * 0.5, top),
        (x, y + height * 0.5),
        (right, y + height * 0.5),
    )
    limit = sqrt3 * radius
    for px, py in points:
        dx = abs(px - hex_x)
        dy = abs(py - hex_y)
        if dx <= radius and dy <= half_height and (sqrt3 * dx + dy) <= limit:
            return True
    # Hexagon corners inside expanded rectangle
    for i in range(6):
        vx = hex_x + corner_x[i]
        vy = hex_y + corner_y[i]
        if x <= vx <= right and y <= vy <= top:
            return True
    return False
def get_neighbors(col, row):
    if col % 2 == 1:  # Odd column
        return (
            (col + 1, row),
            (col + 1, row + 1),
            (col, row - 1),
            (col, row + 1),
            (col - 1, row),
            (col - 1, row + 1),
        )
    else:  # Even column
        return (
            (col + 1, row - 1),
            (col + 1, row),
            (col, row - 1),
            (col, row + 1),
            (col - 1, row - 1),
            (col - 1, row),
        )
def grid_to_xy(col, row, shift_x, shift_y, step_x, step_y):
    hex_x = shift_x + col * step_x
    odd_shift = (step_y * 0.5) if (col % 2 == 1) else 0.0
    hex_y = shift_y + odd_shift + row * step_y
    return hex_x, hex_y
def solve_bfs(problem, steps=12):
    side = float(problem["side"])
    error = float(problem.get("stage_error", 0.0))
    areas = problem["care_areas"]
    if not areas:
        return []
    sqrt3 = math.sqrt(3.0)
    radius = side - (2.0 / sqrt3) * error
    if radius <= 0:
        radius = side - error
    half_height = (sqrt3 / 2.0) * radius
    step_x = 1.5 * radius #std val for horizontal spacing
    step_y = sqrt3 * radius #std val for vertical spacing
    corner_x = tuple(radius * math.cos(math.pi / 3.0 * i) for i in range(6))
    corner_y = tuple(radius * math.sin(math.pi / 3.0 * i) for i in range(6))
    best_cells = None
    best_shift = (0.0, 0.0)
    for i in range(steps):
        shift_x = (i / steps) * step_x
        for j in range(steps):
            shift_y = (j / steps) * step_y
            used_cells = set()
            for x, y, width, height in areas:
                mid_x = x + width * 0.5
                mid_y = y + height * 0.5
                start_col = int(round((mid_x - shift_x) / step_x))
                odd_shift = (step_y * 0.5) if (start_col % 2 == 1) else 0.0
                start_row = int(
                    round((mid_y - shift_y - odd_shift) / step_y)
                )
                queue = deque([(start_col, start_row)])
                visited = {(start_col, start_row)}
                while queue:
                    col, row = queue.popleft()
                    hex_x, hex_y = grid_to_xy(
                        col, row, shift_x, shift_y, step_x, step_y
                    )
                    if check_overlap(
                        x,
                        y,
                        width,
                        height,
                        hex_x,
                        hex_y,
                        radius,
                        half_height,
                        sqrt3,
                        corner_x,
                        corner_y,
                        stage_error=0.0,
                    ):
                        used_cells.add((col, row))
                        for next_col, next_row in get_neighbors(col, row):
                            if (next_col, next_row) not in visited:
                                visited.add((next_col, next_row))
                                queue.append((next_col, next_row))
            if best_cells is None or len(used_cells) < len(best_cells):
                best_cells = used_cells
                best_shift = (shift_x, shift_y)
    best_x, best_y = best_shift
    result = []
    for col, row in sorted(best_cells):
        hex_x, hex_y = grid_to_xy(col, row, best_x, best_y, step_x, step_y)
        result.append([round(hex_x, 6), round(hex_y, 6)])
    return result
def save_output(results, filename):
    with open(filename, "w") as f:
        f.write("[\n")
        for index, centers in enumerate(results):
            line = ", ".join(f"[{x:.6f}, {y:.6f}]" for x, y in centers)
            comma = "," if index < len(results) - 1 else ""
            f.write(f"[{line}]{comma}\n")
        f.write("]\n")
def main():
    with open("/home/cslinux/Desktop/Milestone2_input.json", "r") as f:
        data = json.load(f)
    problems = data if isinstance(data, list) else [data]
    results = [solve_bfs(p, steps=12) for p in problems]
    save_output(results, "output.json")
    print(f"Done! Written {len(results)} result(s) to output.json.")
if __name__ == "__main__":
    main()

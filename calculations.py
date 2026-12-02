"""Lattice-Boltzmann simulation of the SVG geometry in docs/lattice-boltzmann1.svg.

The numerical calculations are intentionally kept in this script.  Results are
written to an NPZ file for loading by a visualization notebook.
"""

from __future__ import annotations

import argparse
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from tqdm.cli import tqdm

import numpy as np


@dataclass(frozen=True)
class Geometry:
    """SVG geometry mapped to the simulation grid."""

    fluid: np.ndarray
    obstacle: np.ndarray
    inlet: np.ndarray
    outlet: np.ndarray
    x_svg: np.ndarray
    y_svg: np.ndarray
    domain_bounds: tuple[float, float, float, float]


def parse_svg_geometry(
    svg_path: str | Path,
    nx: int = 400,
    ny: int = 220,
    ellipse_y_offset: float = 0.0,
) -> Geometry:
    """Map colored SVG regions to a rectangular D2Q9 grid.

    This implementation reads rectangles and ellipses from the SVG.  The
    largest white rectangle defines the fluid domain; red and blue rectangles
    define the inlet and outlet, respectively; black ellipses or rectangles
    define obstacles.

    Reference: Equations (Eq. 1)--(Eq. 4) in docs/report.md.
    """
    tree = ET.parse(svg_path)
    root = tree.getroot()

    def svg_float(element: ET.Element, name: str) -> float:
        value = element.get(name)
        if value is None:
            raise ValueError(f"SVG element is missing the '{name}' attribute")
        return float(value)

    def fill(element: ET.Element) -> str:
        style = element.get("style", "")
        fill_value = element.get("fill")
        if fill_value:
            return fill_value.lower()
        for item in style.split(";"):
            if item.strip().startswith("fill:"):
                return item.strip().split(":", 1)[1].lower()
        return ""

    elements = [
        element
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] in {"rect", "ellipse", "circle"}
    ]

    rects: list[tuple[float, float, float, float, str]] = []
    for element in elements:
        tag = element.tag.rsplit("}", 1)[-1]
        if tag == "rect":
            rects.append(
                (
                    svg_float(element, "x"),
                    svg_float(element, "y"),
                    svg_float(element, "width"),
                    svg_float(element, "height"),
                    fill(element),
                )
            )

    if not rects:
        raise ValueError("The SVG does not contain a rectangular domain")

    domain_x, domain_y, domain_w, domain_h, _ = max(
        rects,
        key=lambda rect: rect[2] * rect[3],
    )
    domain_bounds = (
        domain_x,
        domain_y,
        domain_x + domain_w,
        domain_y + domain_h,
    )

    x_svg = np.linspace(domain_x, domain_x + domain_w, nx)
    y_svg = np.linspace(domain_y, domain_y + domain_h, ny)
    xx, yy = np.meshgrid(x_svg, y_svg, indexing="xy")

    fluid = np.ones((ny, nx), dtype=bool)
    obstacle = np.zeros((ny, nx), dtype=bool)
    inlet = np.zeros((ny, nx), dtype=bool)
    outlet = np.zeros((ny, nx), dtype=bool)

    for element in elements:
        tag = element.tag.rsplit("}", 1)[-1]
        element_fill = fill(element)

        if tag in {"rect"}:
            rx = svg_float(element, "x")
            ry = svg_float(element, "y")
            rw = svg_float(element, "width")
            rh = svg_float(element, "height")
            inside = (
                (xx >= rx)
                & (xx <= rx + rw)
                & (yy >= ry)
                & (yy <= ry + rh)
            )
            if element_fill in {"#ff0000", "red"}:
                inlet[:, 0] |= inside[:, 0].reshape(ny)
                # The inlet may overlap the first fluid column.
                inlet[:, 0] |= (yy[:, 0] >= ry) & (yy[:, 0] <= ry + rh)
            elif element_fill in {"#0000ff", "blue"}:
                outlet[:, -1] |= (yy[:, -1] >= ry) & (yy[:, -1] <= ry + rh)
            elif element_fill in {"#000000", "black"}:
                obstacle |= inside

        elif tag == "ellipse":
            cx = svg_float(element, "cx")
            cy = svg_float(element, "cy") + ellipse_y_offset
            rx = svg_float(element, "rx")
            ry = svg_float(element, "ry")
            obstacle |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        elif tag == "circle":
            cx = svg_float(element, "cx")
            cy = svg_float(element, "cy")
            radius = svg_float(element, "r")
            obstacle |= (xx - cx) ** 2 + (yy - cy) ** 2 <= radius**2

    fluid[inlet] = True
    fluid[outlet] = True
    fluid[obstacle] = False
    fluid[0, :] = False
    fluid[-1, :] = False

    return Geometry(
        fluid=fluid,
        obstacle=obstacle,
        inlet=inlet,
        outlet=outlet,
        x_svg=x_svg,
        y_svg=y_svg,
        domain_bounds=domain_bounds,
    )


def equilibrium(
    density: np.ndarray,
    velocity_x: np.ndarray,
    velocity_y: np.ndarray,
) -> np.ndarray:
    """Calculate D2Q9 equilibrium populations.

    Reference: Equations (Eq. 5)--(Eq. 7) in docs/report.md.
    """
    weights = np.array(
        [4.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0, 1.0 / 9.0,
         1.0 / 36.0, 1.0 / 36.0, 1.0 / 36.0, 1.0 / 36.0],
        dtype=np.float64,
    )
    velocities = np.array(
        [[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1],
         [1, 1], [-1, 1], [-1, -1], [1, -1]],
        dtype=np.int64,
    )

    speed_squared = velocity_x**2 + velocity_y**2
    populations = np.empty((9, *density.shape), dtype=np.float64)
    for index, (cx, cy) in enumerate(velocities):
        dot = cx * velocity_x + cy * velocity_y
        populations[index] = weights[index] * density * (
            1.0
            + 3.0 * dot
            + 4.5 * dot**2
            - 1.5 * speed_squared
        )
    return populations


def run_simulation(
    geometry: Geometry,
    steps: int = 5_000,
    tau: float = 0.55,
    inlet_velocity: float = 0.05,
    snapshot_interval: int = 100,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Run the D2Q9 BGK simulation and collect periodic snapshots.

    Reference: Equations (Eq. 5)--(Eq. 11) in docs/report.md.
    """
    ny, nx = geometry.fluid.shape
    velocities = np.array(
        [[0, 0], [1, 0], [0, 1], [-1, 0], [0, -1],
         [1, 1], [-1, 1], [-1, -1], [1, -1]],
        dtype=np.int64,
    )
    opposite = np.array([0, 3, 4, 1, 2, 7, 8, 5, 6])

    density = np.ones((ny, nx), dtype=np.float64)
    velocity_x = np.zeros((ny, nx), dtype=np.float64)
    velocity_y = np.zeros((ny, nx), dtype=np.float64)
    populations = equilibrium(density, velocity_x, velocity_y)

    snapshot_count = steps // snapshot_interval + 1
    density_snapshots = np.empty((snapshot_count, ny, nx), dtype=np.float32)
    velocity_x_snapshots = np.empty((snapshot_count, ny, nx), dtype=np.float32)
    velocity_y_snapshots = np.empty((snapshot_count, ny, nx), dtype=np.float32)
    snapshot_index = 0

    moving = geometry.fluid & ~geometry.inlet & ~geometry.outlet

    for step in tqdm(range(steps + 1)):
        if step % snapshot_interval == 0:
            density_snapshots[snapshot_index] = density
            velocity_x_snapshots[snapshot_index] = velocity_x
            velocity_y_snapshots[snapshot_index] = velocity_y
            snapshot_index += 1

        if step == steps:
            break

        density = populations.sum(axis=0)
        velocity_x = np.sum(
            populations * velocities[:, 0].reshape(9, 1, 1),
            axis=0,
        ) / density
        velocity_y = np.sum(
            populations * velocities[:, 1].reshape(9, 1, 1),
            axis=0,
        ) / density

        populations_equilibrium = equilibrium(density, velocity_x, velocity_y)
        populations[:, moving] = populations[:, moving] - (
            populations[:, moving] - populations_equilibrium[:, moving]
        ) / tau

        streamed = np.empty_like(populations)
        for index, (cx, cy) in enumerate(velocities):
            streamed[index] = np.roll(
                populations[index],
                shift=(cy, cx),
                axis=(0, 1),
            )

        # Full-way bounce-back for obstacle and wall nodes.
        no_slip = ~geometry.fluid
        streamed[:, no_slip] = populations[opposite][:, no_slip]

        streamed[:, geometry.inlet] = equilibrium(
            np.ones_like(density),
            np.full_like(velocity_x, inlet_velocity),
            np.zeros_like(velocity_y),
        )[:, geometry.inlet]

        # A Neumann-like outlet extrapolates density and velocity from the
        # adjacent column while preserving a stable outflow.
        outlet_density = density[:, -2:-1].copy()
        outlet_vx = velocity_x[:, -2:-1].copy()
        outlet_equilibrium = equilibrium(
            np.broadcast_to(outlet_density, (ny, nx)),
            np.broadcast_to(outlet_vx, (ny, nx)),
            np.zeros((ny, nx)),
        )
        streamed[:, geometry.outlet] = outlet_equilibrium[:, geometry.outlet]

        populations = streamed

    density = populations.sum(axis=0)
    velocity_x = np.sum(
        populations * velocities[:, 0].reshape(9, 1, 1),
        axis=0,
    ) / density
    velocity_y = np.sum(
        populations * velocities[:, 1].reshape(9, 1, 1),
        axis=0,
    ) / density

    return (
        density,
        velocity_x,
        velocity_y,
        density_snapshots,
        velocity_x_snapshots,
        velocity_y_snapshots,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the 2D LBM simulation")
    parser.add_argument(
        "--svg",
        type=Path,
        default=Path("docs/lattice-boltzmann1.svg"),
    )
    parser.add_argument("--nx", type=int, default=400)
    parser.add_argument("--ny", type=int, default=220)
    parser.add_argument("--steps", type=int, default=5_000)
    parser.add_argument("--tau", type=float, default=0.55)
    parser.add_argument("--inlet-velocity", type=float, default=0.05)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument(
        "--ellipse-y-offset",
        type=float,
        default=0.0,
        help="Displacement applied to elliptical obstacles in SVG units",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/lattice-boltzmann-turbulence-test.npz"),
    )
    args = parser.parse_args()

    geometry = parse_svg_geometry(
        args.svg,
        args.nx,
        args.ny,
        ellipse_y_offset=args.ellipse_y_offset,
    )
    density, velocity_x, velocity_y, density_history, vx_history, vy_history = (
        run_simulation(
            geometry,
            steps=args.steps,
            tau=args.tau,
            inlet_velocity=args.inlet_velocity,
            snapshot_interval=args.snapshot_interval,
        )
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        args.output,
        density=density,
        velocity_x=velocity_x,
        velocity_y=velocity_y,
        density_history=density_history,
        vx_history=vx_history,
        vy_history=vy_history,
        x=geometry.x_svg,
        y=geometry.y_svg,
        obstacle=geometry.obstacle,
        inlet=geometry.inlet,
        outlet=geometry.outlet,
        fluid=geometry.fluid,
        nx=args.nx,
        ny=args.ny,
        tau=args.tau,
        inlet_velocity=args.inlet_velocity,
        steps=args.steps,
        snapshot_interval=args.snapshot_interval,
        ellipse_y_offset=args.ellipse_y_offset,
    )
    print(f"Saved simulation data to {args.output}")


if __name__ == "__main__":
    main()
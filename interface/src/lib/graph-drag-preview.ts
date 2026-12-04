export type Point = { x: number; y: number };
export function canonicalDragPosition(origin: Point, delta: Point, zoom: number, horizontal: boolean): Point {
  const dx = delta.x / zoom, dy = delta.y / zoom;
  return { x: Math.min(16000, Math.max(0, origin.x + (horizontal ? dx : dy / .72))), y: Math.min(16000, Math.max(0, origin.y + (horizontal ? dy : dx / 1.25))) };
}
export function displayDragPosition(origin: Point, displayed: Point, current: Point, horizontal: boolean): Point {
  return { x: displayed.x + (horizontal ? current.x - origin.x : (current.y - origin.y) * 1.25), y: displayed.y + (horizontal ? current.y - origin.y : (current.x - origin.x) * .72) };
}
export function bezierGeometry(start: Point, end: Point, horizontal: boolean) {
  const [from, acrossFrom] = horizontal ? [start.x, start.y] : [start.y, start.x];
  const [to, acrossTo] = horizontal ? [end.x, end.y] : [end.y, end.x];
  const gap = to - from;
  const offset = acrossTo - acrossFrom;
  const middle = (from + to) / 2;
  const acrossMiddle = (acrossFrom + acrossTo) / 2;
  const point = (along: number, across: number) => horizontal ? `${along} ${across}` : `${across} ${along}`;
  const origin = `M ${point(from, acrossFrom)}`;
  const finish = point(to, acrossTo);
  const labelX = horizontal ? middle : acrossMiddle;
  const labelY = (horizontal ? acrossMiddle : middle) - 7;

  if (gap >= 0) {
    if (offset === 0) return { path: `${origin} L ${finish}`, labelX, labelY };
    const lead = Math.min(120, Math.max(gap * 0.45, Math.min(24, Math.abs(offset) / 3)));
    return {
      path: `${origin} C ${point(from + lead, acrossFrom)} ${point(to - lead, acrossTo)} ${finish}`,
      labelX, labelY,
    };
  }

  // A backward edge can cross the empty space between separated blocks.
  const blockClearance = horizontal ? 124 : 206;
  if (Math.abs(offset) >= blockClearance) {
    const lead = Math.min(48, Math.abs(offset) / 4);
    return {
      path: `${origin} C ${point(from + lead, acrossFrom)} ${point(from + lead, acrossFrom + offset / 4)} ${point(middle, acrossMiddle)} S ${point(to - lead, acrossTo)} ${finish}`,
      labelX, labelY,
    };
  }

  // When the blocks overlap across the layout axis, route around them with
  // tangent quarter-turns. The arrows still approach the input port head-on.
  const lane = Math.max(acrossFrom, acrossTo) + blockClearance;
  const departure = from + 30;
  const arrival = to - 30;
  const radius = 14;
  return {
    path: `${origin} L ${point(departure - radius, acrossFrom)}
      Q ${point(departure, acrossFrom)} ${point(departure, acrossFrom + radius)}
      L ${point(departure, lane - radius)}
      Q ${point(departure, lane)} ${point(departure - radius, lane)}
      L ${point(arrival + radius, lane)}
      Q ${point(arrival, lane)} ${point(arrival, lane - radius)}
      L ${point(arrival, acrossTo + radius)}
      Q ${point(arrival, acrossTo)} ${point(arrival + radius, acrossTo)}
      L ${finish}`,
    labelX: horizontal ? middle : lane + 7,
    labelY: horizontal ? lane - 7 : middle,
  };
}

type Wire = { path: SVGPathElement; label: SVGTextElement | null; geometry: (position: Point) => ReturnType<typeof bezierGeometry> };
export function createNodeDragPreview(element: HTMLElement, origin: Point, wires: Wire[]) {
  const originalTransform = element.style.transform;
  const previous = wires.map((wire) => ({ path: wire.path.getAttribute("d"), x: wire.label?.getAttribute("x"), y: wire.label?.getAttribute("y") }));
  const canvas = element.closest?.(".canvas");
  canvas?.classList.add("node-drag-active");
  element.classList.add("is-dragging");
  return {
    move(position: Point) {
      element.style.transform = `translate3d(${position.x - origin.x}px, ${position.y - origin.y}px, 0)`;
      for (const wire of wires) {
        const geometry = wire.geometry(position);
        wire.path.setAttribute("d", geometry.path);
        wire.label?.setAttribute("x", String(geometry.labelX));
        wire.label?.setAttribute("y", String(geometry.labelY));
      }
    },
    finish(cancelled = false) {
      element.style.transform = originalTransform;
      element.classList.remove("is-dragging");
      canvas?.classList.remove("node-drag-active");
      if (cancelled) wires.forEach((wire, index) => {
        const old = previous[index];
        if (old.path != null) wire.path.setAttribute("d", old.path);
        if (old.x != null) wire.label?.setAttribute("x", old.x);
        if (old.y != null) wire.label?.setAttribute("y", old.y);
      });
    },
  };
}

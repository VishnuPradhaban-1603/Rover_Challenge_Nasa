"""Matplotlib drawing of the roads, the search and the final route."""
import matplotlib.pyplot as plt


class SearchPlot:
    def __init__(self, roads, start, goal, draw_every=10):
        """draw_every: redraw after this many search steps (higher is faster)."""
        self.draw_every = draw_every
        self.steps = 0
        self.fwd_points, self.bwd_points = [], []

        self.fig, self.ax = plt.subplots(figsize=(12, 12))
        for geom in roads.geometry:
            if geom is not None and geom.geom_type == "LineString":
                self.ax.plot(*geom.xy, color="lightgray", linewidth=0.5)
        self.ax.plot(*start, "go", label="Start", markersize=8)
        self.ax.plot(*goal, "bo", label="Goal", markersize=8)
        self.fwd_marker, = self.ax.plot([], [], "ro", label="Forward search", markersize=3)
        self.bwd_marker, = self.ax.plot([], [], "co", label="Backward search", markersize=3)
        self.text = self.ax.text(0.01, 0.2, "", transform=self.ax.transAxes, fontsize=9,
                                 bbox=dict(facecolor="white", alpha=0.8))
        self.ax.set_title("Bidirectional A* search")
        self.ax.axis("equal")
        self.ax.legend()

    def on_step(self, step):
        """Pass this to bidirectional_a_star to animate the search."""
        self.fwd_points.append(step.forward_node)
        self.bwd_points.append(step.backward_node)
        self.steps += 1
        if self.steps % self.draw_every:
            return
        self.fwd_marker.set_data(*zip(*self.fwd_points))
        self.bwd_marker.set_data(*zip(*self.bwd_points))
        self.text.set_text(
            f"FWD: G={step.forward_g:.1f}, H={step.forward_h:.1f}, "
            f"F={step.forward_g + step.forward_h:.1f}\n"
            f"BWD: G={step.backward_g:.1f}, H={step.backward_h:.1f}, "
            f"F={step.backward_g + step.backward_h:.1f}")
        plt.pause(0.0005)

    def show_path(self, path):
        if path:
            self.ax.plot(*zip(*path), "k-", linewidth=2, label="Final path")
            self.ax.legend()
        plt.show()

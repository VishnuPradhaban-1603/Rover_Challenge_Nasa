# Rover Path Planning

> 🏆 **Winner, 2025 Data & AI Hackathon, Colorado State University**
>
> Our four-person team solved a challenge from USDA and NASA using machine
> learning and LiDAR data. USDA's Deputy Chief Data & AI Officer and NASA's
> Senior Advisor for AI gave the team their "highest recommendation" in a joint
> letter, citing "exceptional technical prowess and creative problem-solving
> abilities".

**Team:** Vishnu Pradhaban Jawahar, Oshin Tiwari, Samuel Chamberlain and Luke Burrough.
Built on March 29, 2025. The code was reorganized and tested after the hackathon.

- **Prompt 1:** find roads in LiDAR hillshade images with a U-Net (`notebooks/`).
- **Prompt 2:** plan the shortest route along a real road network with bidirectional A* (`src/rover/`).

## Setup

Needs Python 3.10 or newer. Run these from the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python -m rover.main                  # animated search
python -m rover.main --no-plot        # print the result only
python -m rover.main --start 433722 4385888 --goal 437565 4392515
python -m rover.pygame_sim.main       # watch a robot drive the route
pytest                                # run the tests
```

Start and goal snap to the nearest point on a road.

The notebook is separate: it needs PyTorch, rasterio, boto3, scikit-learn and
tqdm, plus the LiDAR images, which are not in this repo. Replace
`your-s3-bucket` with your own S3 bucket.

## Layout

| Path | Contents |
|---|---|
| `src/rover/graph.py` | Loads roads, builds the graph, connects crossings |
| `src/rover/pathfinding.py` | Bidirectional A* |
| `src/rover/visualize.py` | Matplotlib animation |
| `src/rover/main.py` | Command line program |
| `src/rover/config.py` | Default data file, start and goal |
| `src/rover/pygame_sim/` | Robot simulation |
| `data/roads/` | South Clear Creek road shapefile |
| `docs/` | Hackathon brief and slides |
| `tests/` | Tests |

## How it works

1. Each road point becomes a node and each road segment an edge.
2. Where two roads cross, both are split at the crossing so a route can turn
   there. The data doesn't mark bridges, so those are connected too.
3. A* searches from the start and the goal at the same time. It stops once
   no shorter route is possible.

For each explored node, the animation shows G (distance so far), H
(straight-line distance left) and F (G + H).

## Branches

- `main`: stable code
- `development`: finished work is merged and tested here first

Create a branch from `development` for each change, merge it back, then merge
`development` into `main` when the tests pass.

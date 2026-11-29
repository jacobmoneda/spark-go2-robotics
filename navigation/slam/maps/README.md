# Occupancy map fixture

`synthetic_room.yaml` and `synthetic_room.pgm` are a generated 80 × 64 grid with outer walls and an internal partition. Use this pair to test map loading on an isolated ROS graph. The raster represents a fictional room. Use a map of the matching environment and sensor recording for AMCL and planning validation.

Store approved working maps and corresponding pose graphs under `navigation/local/maps/`. Each occupancy map needs the YAML and the image referenced by its `image` field. Use a filename relative to the YAML for a portable pair. A serialized SLAM Toolbox graph additionally needs its matching `.posegraph` and `.data` files. See [Source inventory](../../../docs/source_inventory.md) for the original map collections.

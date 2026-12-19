# Check the health of the cluster

Run the health check from any node:

```bash
clusterctl health
```

## What a healthy cluster shows

A healthy cluster prints one line for each node and a summary:

```text
node-1  ready   load 0.42
node-2  ready   load 0.38
node-3  ready   load 0.51
3 of 3 nodes ready
```

## What a problem looks like

A node that has stopped answering is marked as lost:

```text
node-1  ready   load 0.40
node-2  lost    last seen 4 minutes ago
node-3  ready   load 0.47
2 of 3 nodes ready
```

Restart the lost node, then run the check again. If the node is still
lost after ten minutes, call the person on call.
